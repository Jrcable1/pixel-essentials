#!/usr/bin/env python3
"""Validate the stock firmware contract for a prepared test build."""
import argparse
import hashlib
from pathlib import Path
import runpy
import zipfile

root = Path(__file__).resolve().parents[1] / "haptics"
prepare = runpy.run_path(str(root / "prepare.py"))
images = prepare["IMAGES"]
source = (root / "src/PixelHaptics.java").read_text()
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("device", choices=prepare["PIXELS"])
device = parser.parse_args().device
path = root / "local" / device / "google-haptics.zip"
digest = hashlib.sha256(path.read_bytes()).hexdigest()
reference = prepare["reference"](device)
assert digest == images[reference][-1]
label = "default" if reference == "mustang" else f'case "{reference}"'
assert f'{label} -> "{digest}"' in source
with zipfile.ZipFile(path) as apk:
    assert apk.testzip() is None
    assert "resources.arsc" in apk.namelist()
    dex = apk.read("classes.dex")
    assert hashlib.sha256(dex).hexdigest() == (
        "f401beceb637092f66182e8ac70e94733f7e0c93784196b6c5d5358084de9757" if reference in {"husky", "shiba", "akita"} else
        "99be5dba90e044f3dc88155d67ea2da5a88d8dcca0f19e02dc1089115b071d05")
    for symbol in ("PixelVibratorService", "ManagedExecutionEnvironment", "MainDispatcherLoader",
                   "PixelVibratorController", "adaptiveHapticsService", "mController", "mDetector",
                   "mObserver", "mVibratorControlService", "sClient", "mEnabled", "NanoAppUtils",
                   "adaptive_haptics_v2_enable", "vibrate_on",
                   "android.frameworks.vibrator.IVibratorControlService/default"):
        assert symbol.encode() in dex, symbol
    assert (0x476f6f676c001041).to_bytes(8, "little") in dex
print(device, "verified stock archive, DEX, VICE ID and controller symbols")
