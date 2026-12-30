#!/usr/bin/env python3
"""Build an FG95 USB update (super then boot, optionally resetting cache and userdata)."""

import argparse
from contextlib import ExitStack
import filecmp
import hashlib
import os
from pathlib import Path
import struct
import subprocess
import tempfile
import zlib


HEADER_SIZE = 0x4000
BLOCK = 4096
SUPER_BLOCKS = 0x84A00000 // BLOCK
BOOT_SIZE = 0x2800000
LOGICAL_IMAGES = ("system.img", "vendor.img")
MAX_PART = 100 * 1024 * 1024
SPARSE = struct.Struct("<I4H4I")
CHUNK = struct.Struct("<HHII")
MAGIC = 0xED26FF3A
RAW, FILL, SKIP = 0xCAC1, 0xCAC2, 0xCAC3
FORMAT = (MAGIC, 1, 0, SPARSE.size, CHUNK.size, BLOCK)
CLEAN_PARTS = (
    ("cache", 104857600 // BLOCK),
    ("userdata", 8691712 * 512 // BLOCK),
)


def extents(image, name, total_blocks):
    """Yield (start block, block count, type, data offset) for non-hole chunks."""
    size = os.fstat(image.fileno()).st_size
    header = SPARSE.unpack(image.read(SPARSE.size))
    if name == "super" and header[0] != MAGIC:
        if size != SUPER_BLOCKS * BLOCK:
            raise ValueError("wrong FG95 raw super size")
        yield 0, SUPER_BLOCKS, RAW, 0
        return
    if header[:7] != (*FORMAT, total_blocks):
        raise ValueError(f"expected Android sparse v1 {name}, {total_blocks} x {BLOCK} bytes")
    start = 0
    for _ in range(header[7]):
        kind, _, blocks, length = CHUNK.unpack(image.read(CHUNK.size))
        data = {RAW: blocks * BLOCK, FILL: 4, SKIP: 0}.get(kind)
        if data is None or length != CHUNK.size + data or not blocks:
            raise ValueError("unsupported or malformed sparse chunk")
        if start + blocks > total_blocks or image.tell() + data > size:
            raise ValueError(f"sparse chunk exceeds {name} image")
        if kind != SKIP:
            yield start, blocks, kind, image.tell()
        image.seek(data, os.SEEK_CUR)
        start += blocks
    if start != total_blocks or image.tell() != size:
        raise ValueError(f"inconsistent sparse {name} length")


def split_super(image):
    """Each sparse load addresses the whole partition via leading/trailing skips."""
    chunks = []
    end = 0
    size = SPARSE.size

    def skip(blocks):
        nonlocal size
        if blocks:
            chunks.append((SKIP, blocks, 0, 0))
            size += CHUNK.size

    for start, blocks, kind, offset in extents(image, "super", SUPER_BLOCKS):
        while blocks:
            # Reserve space for a gap, the data header, and the final skip.
            room = MAX_PART - size - CHUNK.size * (2 + (start != end))
            if room < (BLOCK if kind == RAW else 4):
                skip(SUPER_BLOCKS - end)
                yield size, chunks
                chunks, end, size = [], 0, SPARSE.size
                continue
            skip(start - end)
            count = min(blocks, room // BLOCK) if kind == RAW else blocks
            length = count * BLOCK if kind == RAW else 4
            chunks.append((kind, count, offset, length))
            size += CHUNK.size + length
            blocks -= count
            start += count
            offset += length
            end = start
    if not chunks:
        raise ValueError("empty sparse super")
    skip(SUPER_BLOCKS - end)
    yield size, chunks


def super_commands(parts, offset):
    lines = []
    for size, _ in parts:
        lines.append(f"filepartload 0x50000000 $(UpgradeImage) {offset:#x} {size:#x}")
        lines.append("sparse_write mmc 0x50000000 super $(filesize)")
        offset += size + (-size % BLOCK)
    return "\n".join(lines), offset


def update_script(parts, boot_size, clean):
    commands, offset = super_commands(parts, HEADER_SIZE)
    lines = [
        "#-------------USB Upgrade Bin Info----------------",
        "# Device : m7332",
        "",
        "# File Partition: super",
        "mmc erase.p super",
        commands,
        "",
        "# File Partition: boot",
        f"filepartload 0x50000000 $(UpgradeImage) {offset:#x} {boot_size:#x}",
        "mmc erase.p boot",
        f"mmc write.p 0x50000000 boot 0x{boot_size:X} 1",
    ]
    offset += boot_size + (-boot_size % BLOCK)
    for name, _, size in clean:
        lines.extend([
            "",
            f"# File Partition: {name}",
            f"filepartload 0x50000000 $(UpgradeImage) {offset:#x} {size:#x}",
            f"mmc erase.p {name}",
            f"sparse_write mmc 0x50000000 {name} $(filesize)",
        ])
        offset += size + (-size % BLOCK)
    lines.extend(["", "% <- this is end of script symbol", ""])
    return "\n".join(lines)


def clean_parts(images):
    for (name, blocks), image in zip(CLEAN_PARTS, images):
        size = os.fstat(image.fileno()).st_size
        if size > MAX_PART:
            raise ValueError(f"sparse {name} exceeds 100 MiB per load")
        if not sum(count for _, count, _, _ in extents(image, name, blocks)):
            raise ValueError(f"empty sparse {name}")
        yield name, image, size


def fg95_boot(boot):
    size = os.fstat(boot.fileno()).st_size
    if not 2048 <= size <= BOOT_SIZE:
        raise ValueError("expected an Android boot image fitting the 40 MiB boot partition")
    data = bytearray(boot.read(size))
    magic, kernel, ramdisk, second, page, version = struct.unpack_from("<8sI4xI4xI8xII", data)
    if magic != b"ANDROID!" or version != 0 or page != 2048 or second:
        raise ValueError("expected FG95 boot v0 with 2048-byte pages and no second stage")
    start = page + kernel + (-kernel % page)
    if not kernel or not ramdisk or start + ramdisk > len(data):
        raise ValueError("missing or truncated boot kernel or ramdisk")

    digest = hashlib.sha1()
    for offset, length in ((page, kernel), (start, ramdisk)):
        digest.update(memoryview(data)[offset:offset + length])
        digest.update(struct.pack("<I", length))
    digest.update(b"\0" * 4)
    fg95_id = digest.digest().ljust(32, b"\0")
    if data[576:608] != fg95_id:
        # Lineage mkbootimg also hashes a zero length for the absent device tree.
        digest.update(b"\0" * 4)
        if data[576:608] != digest.digest().ljust(32, b"\0"):
            raise ValueError("invalid FG95 or Lineage boot v0 image ID")
        data[576:608] = fg95_id
    return data


def raw_image(source, destination):
    with source.open("rb") as image:
        if image.read(4) != struct.pack("<I", MAGIC):
            return source
    subprocess.run(["simg2img", source, destination], check=True)
    return destination


def verify_super(source):
    source = source.absolute()
    siblings = [source.with_name(name) for name in LOGICAL_IMAGES]
    for path in siblings:
        if not path.is_file():
            raise ValueError(f"super verification requires sibling image: {path}")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        raw = raw_image(source, work / "super.raw")
        subprocess.run(["lpunpack", "-p", "system", "-p", "vendor", raw, work], check=True)
        for path in siblings:
            extracted = work / path.name
            if not extracted.is_file():
                raise ValueError(f"missing {path.name} in super image")
            expected = raw_image(path, work / (path.name + ".raw"))
            if not filecmp.cmp(extracted, expected, shallow=False):
                raise ValueError(f"super is incomplete or does not match {path}")


def package(boot, image, output, clean_images=()):
    boot_data = fg95_boot(boot)
    boot_size = len(boot_data)
    parts = list(split_super(image))
    clean = list(clean_parts(clean_images))
    verify_super(Path(image.name))
    script = update_script(parts, boot_size, clean)
    if len(script) > HEADER_SIZE:
        raise ValueError("USB script exceeds header")
    header = script.encode("ascii").ljust(HEADER_SIZE, b"\xff")
    crc = 0

    def write(data):
        nonlocal crc
        output.write(data)
        crc = zlib.crc32(data, crc)

    def copy(source, offset, length):
        source.seek(offset)
        while length:
            data = source.read(min(length, 1024 * 1024))
            if not data:
                raise ValueError("truncated input image")
            write(data)
            length -= len(data)

    write(header)
    for size, chunks in parts:
        write(SPARSE.pack(*FORMAT, SUPER_BLOCKS, len(chunks), 0))
        for kind, blocks, offset, length in chunks:
            write(CHUNK.pack(kind, 0, blocks, CHUNK.size + length))
            if length:
                copy(image, offset, length)
        write(b"\xff" * (-size % BLOCK))
    write(boot_data)
    write(b"\xff" * (-boot_size % BLOCK))
    for _, source, size in clean:
        copy(source, 0, size)
        write(b"\xff" * (-size % BLOCK))
    write(b"12345678" + struct.pack("<I", zlib.crc32(header)))
    output.write(struct.pack("<I", crc) + header[:16])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--clean", type=Path, nargs=2, default=(), metavar=("CACHE_IMG", "USERDATA_IMG"),
        help="erase cache and userdata and write the supplied sparse images "
             "(each at most 100 MiB; destroys all user data)",
    )
    parser.add_argument("boot", type=Path, metavar="boot.img")
    parser.add_argument("super", type=Path, metavar="super.img",
                        help="verified against sibling system.img and vendor.img "
                             "using simg2img and lpunpack")
    parser.add_argument("output", type=Path, metavar="output.bin")
    args = parser.parse_args()
    try:
        inputs = (args.boot, args.super, *args.clean)
        siblings = tuple(args.super.with_name(name) for name in LOGICAL_IMAGES)
        if args.output.exists() and any(args.output.samefile(p) for p in inputs + siblings):
            raise ValueError("output must differ from all inputs")
        with ExitStack() as stack:
            boot, image, *clean = [stack.enter_context(path.open("rb")) for path in inputs]
            tmp = tempfile.NamedTemporaryFile(dir=args.output.parent, delete=False)
            try:
                with tmp:
                    package(boot, image, tmp, clean)
                os.replace(tmp.name, args.output)
            finally:
                Path(tmp.name).unlink(missing_ok=True)
    except (OSError, ValueError, struct.error, subprocess.CalledProcessError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
