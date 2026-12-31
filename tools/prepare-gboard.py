#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0

import argparse
import hashlib
import os
from pathlib import Path
from tempfile import TemporaryDirectory


APK = "LatinIMEGoogleTvPrebuilt.apk"
SHA256 = "9546a0d651673b0b4e126eea4640895d628d14a67f23281af4ea523f8419bf1e"
SOURCE = ("https://raw.githubusercontent.com/MindTheGapps/vendor_gapps_tv/"
          "fd3aa07ca49c4a22897075b69f5689cf7795a906/"
          f"arm/proprietary/product/app/LatinIMEGoogleTvPrebuilt/{APK}")


def main():
    parser = argparse.ArgumentParser(epilog=f"Verified ARM TV APK: {SOURCE}")
    parser.add_argument("source", type=Path, help=f"Path to {APK}")
    source = parser.parse_args().source
    data = source.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise SystemExit(f"SHA-256 mismatch: {source}")

    blobs = Path(__file__).resolve().parents[1] / "blobs"
    folder = blobs / "gboard"
    if blobs.is_symlink() or folder.is_symlink():
        raise SystemExit(f"Refusing symlinked blob directory: {folder}")
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / APK
    with TemporaryDirectory(dir=folder) as temp:
        staged = Path(temp) / APK
        staged.write_bytes(data)
        try:
            os.link(staged, target)
        except FileExistsError:
            if target.is_symlink() or not target.is_file() or target.read_bytes() != data:
                raise SystemExit(f"Refusing to overwrite {target}")
    print(f"Prepared {target}")


if __name__ == "__main__":
    main()
