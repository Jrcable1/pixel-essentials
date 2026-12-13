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
    parser.add_argument("device", choices=IMAGES)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--image", type=Path, help="Unpacked factory system_ext.img")
    source.add_argument("--apk", type=Path, help="Stock PersistentBackgroundServices.apk")
    source.add_argument("--download", action="store_true", help="Read the official factory image range")
    args = parser.parse_args()
    dest = ROOT / "local" / args.device
    dest.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest) as temp:
        stage = Path(temp) / "google-haptics.zip"
        if args.apk:
            shutil.copyfile(args.apk, stage)
        else:
            image = args.image or Path(temp) / "system_ext.img"
            if args.download:
                download(args.device, image)
            verify(image, IMAGES[args.device][-2])
            debugfs = shutil.which("debugfs") or "/usr/sbin/debugfs"
            subprocess.run([debugfs, "-R",
                            "dump /app/PersistentBackgroundServices/PersistentBackgroundServices.apk google-haptics.zip",
                            str(image.resolve())], cwd=temp, check=True)
        verify(stage, IMAGES[args.device][-1])
        stage.chmod(0o644)
        stage.replace(dest / stage.name)
    print(f"Verified {args.device} CP3A.261005.005 haptics runtime for the next build")


if __name__ == "__main__":
    main()
