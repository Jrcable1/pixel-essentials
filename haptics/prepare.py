#!/usr/bin/env python3
"""Stage one hash-pinned local Google runtime for an RR test build."""
import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess
import tempfile
import zlib

ROOT = Path(__file__).resolve().parent
# Google CP3A.261005.005 factory archive, raw DEFLATE range of system_ext.img.
IMAGES = {
    "akita": ("416a76b2", 1139525829, 227531829, 504995840,
              "43059eb0793d7e1c959e3c3910f1f82428f3cc8016c6ccf89c754a13f9d04a34",
              "ff72378eea0351fd427ee7c25f0148db2a1af8f28c7cd819e32f9a9b7f52521c"),
    "shiba": ("4657297d", 1151569264, 215087323, 474767360,
              "7d7c97b89056b26987e1d621838588bc579e8bff5315377434dbd71f9294412d",
              "d5c855606e3301e7b1dab85bbfcb09fb2d9fa247f3cb6ec75fcd3b2fe84c2e09"),
    "husky": ("4b94ad0e", 3175212651, 215171150, 474923008,
              "f115860d4c6dae0fffd363e297f291359a6a4b80af7b6b9fbd7ae7b39405b9d1",
              "a6f4bfe17dd9f5254cf385045b4355e1dcb6f6a6418cd504d43cdedc0649f112"),
    "mustang": ("099acc44", 2803022971, 237184246, 529707008,
                "f62c558b40a2531e5766647ac0eda7dc05aca687299a41ffecdb070bd0d3f29f",
                "d64d6160c715bdc606fb9136167243c7ed82b99b23a65d81e8fea0888ff8e82e"),
    "blazer": ("cd7d12c2", 3460207685, 237182336, 529707008,
               "290bd5bb0b0c0f71d921d25189875a5a28a6bbf7d7dec60f02811065e1126fcf",
               "f7e9f3eb0e49d0af0e8c589fef6110b7958301e5f2bb5cbbfb3bc91f01e3312f"),
    "frankel": ("3721e6ac", 92640535, 237112857, 529539072,
                "86d02da85ae9035d5812409242e70e30d44f3ff9a84f0aece67252e2138ec05d",
                "6ed901025b5d03fbb140c5c9ce51d753cf5be317c5221bd8da847aea7ddb9b79"),
}


# Use the same Pixel list as Make. Never take an arbitrary path from the CLI.
PIXELS = (ROOT.parent / "pixel-gate.mk").read_text().split("rr_pe_devices :=", 1)[1].split(
    "rr_pe_eligible :=", 1)[0].replace(chr(92), " ").split()


def reference(device):
    if device not in PIXELS:
        raise ValueError(f"Unknown Pixel target: {device}")
    return device if device in IMAGES else "mustang"


def verify(path, digest):
    h = hashlib.sha256()
    with path.open("rb") as src:
        for chunk in iter(lambda: src.read(1024 * 1024), b""):
            h.update(chunk)
    if h.hexdigest() != digest:
        raise SystemExit(f"Unexpected SHA-256 for {path.name}, refusing to stage")


def download(device, image):
    suffix, start, length, size, _, _ = IMAGES[device]
    url = (f"https://dl.google.com/dl/android/aosp/{device}-cp3a.261005.005"
           f"-factory-{suffix}.zip")
    decoder = zlib.decompressobj(-15)
    with image.open("wb") as out:
        for offset in range(0, length, 16 << 20):
            count = min(16 << 20, length - offset)
            first = start + offset
            data = subprocess.check_output([
                "curl", "-fsSL", "--proto", "=https", "--retry", "3", "--max-time", "180",
                "--max-filesize", str(count), "--range", f"{first}-{first+count-1}", url])
            if len(data) != count:
                raise SystemExit("Google server did not return the requested byte range")
            for i in range(0, count, 65536):
                out.write(decoder.decompress(data[i:i+65536], size + 1 - out.tell()))
                if out.tell() > size:
                    raise SystemExit("Wrong image length")
        if not decoder.eof or decoder.unused_data or out.tell() != size:
            raise SystemExit("Incomplete image")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("device", choices=PIXELS)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--image", type=Path, help="Unpacked factory system_ext.img")
    source.add_argument("--apk", type=Path, help="Stock PersistentBackgroundServices.apk")
    source.add_argument("--download", action="store_true", help="Read the official factory image range")
    args = parser.parse_args()
    source_device = reference(args.device)
    if source_device != args.device:
        print(f"Experimental: testing the pinned {source_device} Google app on {args.device}. "
              "No device firmware is flashed.")
    dest = ROOT / "local" / args.device
    dest.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest) as temp:
        stage = Path(temp) / "google-haptics.zip"
        if args.apk:
            shutil.copyfile(args.apk, stage)
        else:
            image = args.image or Path(temp) / "system_ext.img"
            if args.download:
                download(source_device, image)
            verify(image, IMAGES[source_device][-2])
            debugfs = shutil.which("debugfs") or "/usr/sbin/debugfs"
            subprocess.run([debugfs, "-R",
                            "dump /app/PersistentBackgroundServices/PersistentBackgroundServices.apk google-haptics.zip",
                            str(image.resolve())], cwd=temp, check=True)
        verify(stage, IMAGES[source_device][-1])
        stage.chmod(0o644)
        stage.replace(dest / stage.name)
    print(f"Verified {source_device} CP3A.261005.005 haptics runtime for {args.device}")


if __name__ == "__main__":
    main()
