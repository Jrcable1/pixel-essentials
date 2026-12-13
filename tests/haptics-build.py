#!/usr/bin/env python3
"""Regression test the RR OTA input layouts without downloading firmware."""
import hashlib
import runpy
import tempfile
from pathlib import Path
from zipfile import ZipFile, Path as ZipPath

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "haptics"))
checker = runpy.run_path(str(Path(sys.path[0]) / "check-build.py"))
select = checker["select_target_files"]
check = checker["check_contents"]


def rejected(root, reason):
    try:
        check(device, root)
    except SystemExit as error:
        assert reason in str(error), error
    else:
        raise AssertionError(reason)


for device in ("mustang", "blazer", "frankel", "husky", "shiba", "akita"):
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        base = out / "obj/PACKAGING/target_files_intermediates"
        root = base / f"rr_{device}-target_files"
        runtime = root / "SYSTEM_EXT/etc/rr-google-haptics.zip"
        host = root / "SYSTEM_EXT/app/RRPixelHaptics/RRPixelHaptics.apk"
        marker = root / "PRODUCT/etc/permissions/rr-pixel-adaptive.xml"
        for path in (runtime, host, marker):
            path.parent.mkdir(parents=True, exist_ok=True)
        assert select(device, out) == root
        stamp = root.with_suffix(".zip.list")
        stamp.touch()
        assert select(device, out) == root
        checker["IMAGES"][checker["reference"](device)] = (hashlib.sha256(b"test").hexdigest(),)
        rejected(root, "Missing rr-google")
        runtime.write_bytes(b"other")
        rejected(root, "Unexpected runtime")
        runtime.write_bytes(b"test")
        rejected(root, "Missing RRPixel")
        host.touch()
        rejected(root, "Empty RRPixel")
        host.write_bytes(b"apk")
        rejected(root, "Missing Pixel adaptive")
        marker.write_bytes(b"xml")
        check(device, root)
        archive = root.with_suffix(".zip")
        with ZipFile(archive, "w") as z:
            for path in (runtime, host, marker):
                z.write(path, path.relative_to(root))
        host.unlink()
        rejected(select(device, out), "Missing RRPixel")
        root.rename(base / "removed")
        assert select(device, out) == archive
        with ZipFile(archive) as z:
            check(device, ZipPath(z))
        print(device, "directory, stamp, ZIP and missing component checks passed")
