#!/usr/bin/env python3
"""Compare an extracted Android System Intelligence APK with the Mustang reference."""
import argparse
import hashlib
import zipfile
from pathlib import Path

REFERENCE = "5814823001f48806eb59d6ab70f1c03caa59ff72e5b115e66853f95e28d9c2a7"
BASE = "Lcom/google/android/apps/miphone/aiai/adaptiveaudio/"
SYMBOLS = (
    BASE + "settings/ui/AdaptiveAudioSettingsActivity;",
    BASE + "service/AdaptiveAudioBackgroundService;",
    "AdaptiveAudio__enable_adaptive_audio", "adaptive_audio_enabled_key",
    "Landroid/media/audiofx/DynamicsProcessing;", "Landroid/media/audiofx/Visualizer;",
    "updateAdaptiveAudioRunningState", "Starting calibration, EQ:",
    "didCalibrationConverge", "Calibrating due to accelerometer.",
)

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("apk", type=Path)
parser.add_argument("--reference", action="store_true", help="Require the exact August Mustang APK")
args = parser.parse_args()
digest = hashlib.sha256()
with args.apk.open("rb") as stream:
    for chunk in iter(lambda: stream.read(1048576), b""):
        digest.update(chunk)
print("SHA-256", digest.hexdigest())
if args.reference and digest.hexdigest() != REFERENCE:
    raise SystemExit("Reference hash mismatch")
hits = {symbol: [] for symbol in SYMBOLS}
with zipfile.ZipFile(args.apk) as apk:
    if "AndroidManifest.xml" not in apk.namelist():
        raise SystemExit("Expected a base APK with AndroidManifest.xml")
    for name in sorted(apk.namelist()):
        if name.endswith(".dex"):
            data = apk.read(name)
            for symbol in SYMBOLS:
                if symbol.encode() in data:
                    hits[symbol].append(name)
for symbol, locations in hits.items():
    print(symbol, ", ".join(locations) or "MISSING")
if not all(hits.values()):
    raise SystemExit("Review changed symbols, split APKs and the manifest before updating RR")
print("Reference symbols present. Verify runtime behavior separately.")
