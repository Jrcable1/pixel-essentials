#!/usr/bin/env python3
"""Check the selected RR target's staged firmware and Android target-files package."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile, BadZipFile, Path as ZipPath

from prepare import IMAGES, PIXELS, ROOT, reference, verify


def check_contents(device, root):
    for prefix in ("SYSTEM_EXT", "SYSTEM/system_ext"):
        runtime = root / prefix / "etc/rr-google-haptics.zip"
        if runtime.is_file():
            break
    else:
        raise SystemExit("Missing rr-google-haptics.zip in target files")
    if hashlib.sha256(runtime.read_bytes()).hexdigest() != IMAGES[reference(device)][-1]:
        raise SystemExit(f"Unexpected runtime for {device} in target files")
    host = root / prefix / "app/RRPixelHaptics/RRPixelHaptics.apk"
    if not host.is_file():
        raise SystemExit("Missing RRPixelHaptics.apk in target files")
    with host.open("rb") as apk:
        if not apk.read(1):
            raise SystemExit("Empty RRPixelHaptics.apk in target files")
    marker = "etc/permissions/rr-pixel-adaptive.xml"
    if not any((root / folder / marker).is_file() for folder in ("PRODUCT", "SYSTEM/product")):
        raise SystemExit("Missing Pixel adaptive marker in target files")


def select_target_files(device, product_out):
    folder = product_out / "obj/PACKAGING/target_files_intermediates"
    # Android 17 builds the OTA from a directory. Its .zip.list is the build stamp.
    stems = [f"rr_{device}-target_files", f"rr_{device}_debug-target_files"]
    stamps = [folder / (stem + ".zip.list") for stem in stems]
    stamp = max((p for p in stamps if p.is_file()), key=lambda p: p.stat().st_mtime_ns,
                default=None)
    if stamp:
        root = stamp.with_suffix("").with_suffix("")
        if root.is_dir():
            return root
        archive = stamp.with_suffix("")
        if archive.is_file() and archive.stat().st_mtime_ns >= stamp.stat().st_mtime_ns:
            return archive
        raise SystemExit(f"Found {stamp} but missing {root}. Run m target-files-dir.")
    # Some build trees keep only the extracted files or only a ZIP.
    roots = [folder / stem for stem in stems if (folder / stem).is_dir()]
    if roots:
        return max(roots, key=lambda p: p.stat().st_mtime_ns)
    archive = max(folder.glob("*.zip"), key=lambda p: p.stat().st_mtime_ns, default=None)
    if archive is None:
        raise SystemExit(f"No target files in {folder}. Run m target-files-dir or supply "
                         "--target-files PATH to a target-files directory or ZIP.")
    return archive


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("device", choices=PIXELS)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--ensure", action="store_true", help="Download only if missing")
    mode.add_argument("--product-out", type=Path, help="Locate RR target files under PRODUCT_OUT")
    mode.add_argument("--target-files", type=Path, help="Check a target-files directory or ZIP")
    args = parser.parse_args()
    device = args.device
    if args.ensure:
        runtime = ROOT / "local" / device / "google-haptics.zip"
        if not runtime.exists():
            subprocess.run([sys.executable, str(ROOT / "prepare.py"), device, "--download"],
                           check=True)
        verify(runtime, IMAGES[reference(device)][-1])
        print(f"Verified staged {reference(device)} reference for {device}")
        return
    target = args.target_files or select_target_files(device, args.product_out)
    print(f"Checking {target}", flush=True)
    try:
        if target.is_dir():
            check_contents(device, target)
        else:
            with ZipFile(target) as package:
                check_contents(device, ZipPath(package))
    except (BadZipFile, OSError) as error:
        raise SystemExit(f"Cannot verify {target}: {error}") from error
    print(f"Verified {device} runtime hash, host APK presence and feature marker")


if __name__ == "__main__":
    main()
