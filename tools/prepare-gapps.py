#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0

import argparse
import hashlib
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET
from zipfile import ZipFile


ARCHIVE = "MindTheGapps-11.0.0-arm-ATV-20261128_212421.zip"
HASHES = {
    ARCHIVE: "22406581ebcc6d4edad6a103c0aec4ee023fa8d0d77a898e2d817cd18cc466b9",
    "TVLauncherXPrebuilt.apk": "654ede6df74d102e042045f4420fa4a921bf0d4fc8b615477af23c6de1c1578a",
    "privapp-permissions-atv-amati-product.xml": "b0a1cee2f8066c8f93c0f68ecbb5a77d8a03da9dcda887d4faaec943ee9a1566",
}
APPS = {
    "product": {
        "PrebuiltGmsCorePano": "com.google.android.gms",
        "SssAuthbridgePrebuilt": "com.google.android.sss.authbridge",
        "Tubesky": "com.android.vending",
        "TVLauncherXPrebuilt": "com.google.android.apps.tv.launcherx",
        "SetupWraithPrebuilt": "com.google.android.tungsten.setupwraith",
    },
    "system_ext": {
        "GoogleOneTimeInitializer": "com.google.android.onetimeinitializer",
        "GoogleServicesFramework": "com.google.android.gsf",
    },
}
CONFIGS = (
    "product/etc/permissions/privapp-permissions-atv-amati-product.xml",
    "product/etc/permissions/privapp-permissions-atv-product.xml",
    "product/etc/permissions/privapp-permissions-google-p.xml",
    "product/etc/sysconfig/google-hiddenapi-package-whitelist.xml",
    "product/etc/sysconfig/google.xml",
    "system_ext/etc/permissions/privapp-permissions-google-se.xml",
)


def checked(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != HASHES[path.name]:
        raise SystemExit(f"SHA-256 mismatch: {path}")
    return data


def prepare(source, dest):
    packages = {pkg for apps in APPS.values() for pkg in apps.values()}
    modules = []
    with ZipFile(io.BytesIO(checked(source / ARCHIVE))) as archive:
        for partition, apps in APPS.items():
            modules.append(f"fg95_{partition}_apps := {' '.join(apps)}")
            for app in apps:
                name = f"{app}.apk"
                path = f"{partition}/priv-app/{app}"
                data = (checked(source / name) if name in HASHES else
                        archive.read(f"system/{path}/{name}"))
                folder = dest / path
                folder.mkdir(parents=True)
                (folder / name).write_bytes(data)
                # Android does not extract compressed JNI libraries for bundled apps.
                libs = []
                with ZipFile(io.BytesIO(data)) as apk:
                    for file in apk.namelist():
                        if file.startswith("lib/armeabi-v7a/") and file.endswith(".so"):
                            (folder / Path(file).name).write_bytes(apk.read(file))
                            libs.append(Path(file).name)
                if libs:
                    modules.append(f"fg95_jni_{app} := {' '.join(sorted(libs))}")

        for path in CONFIGS:
            name = Path(path).name
            root = ET.fromstring(checked(source / name) if name in HASHES else
                                 archive.read(f"system/{path}"))
            for entry in list(root):
                package = entry.get("package") or entry.get("service", "").split("/")[0]
                if package not in packages and entry.tag != "allow-implicit-broadcast":
                    root.remove(entry)
            target = dest / path
            target.parent.mkdir(parents=True, exist_ok=True)
            ET.ElementTree(root).write(target, encoding="utf-8", xml_declaration=True)
    (dest / "modules.mk").write_text("\n".join(modules) + "\n")


def inventory(root):
    return {f.relative_to(root): hashlib.sha256(f.read_bytes()).digest()
            for f in root.rglob("*") if f.is_file()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path, help="Directory with the pinned ZIP, LauncherX APK and permissions XML")
    args = parser.parse_args()
    blobs = Path(__file__).resolve().parents[1] / "blobs"
    blobs.mkdir(exist_ok=True)
    target = blobs / "gapps-gtv"
    with TemporaryDirectory(dir=blobs) as temp:
        staged = Path(temp) / "gapps"
        prepare(args.source, staged)
        if target.exists():
            if inventory(staged) != inventory(target):
                raise SystemExit(f"Existing GApps differ: {target}")
        else:
            staged.rename(target)
    print(f"Prepared {target}")


if __name__ == "__main__":
    main()
