#!/usr/bin/env python3
"""Check reference Google touch stacks including Husky and Muzel."""
import argparse
import hashlib
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("stock", type=Path)
args = parser.parse_args()
stock = args.stock
project = Path(__file__).resolve().parents[1]
source = (project / "adaptive/src/TouchContext.java").read_text()
props = (stock / "vendor/build.prop").read_text()
fingerprint = re.search(
    r"^ro.vendor.build.fingerprint=google/(mustang|blazer|frankel|husky)/\1:17/([^/]+)/",
    props, re.MULTILINE)
assert fingerprint, "Expected an Android 17 reference vendor image"
device, build = fingerprint.groups()
reference = (device, build) == ("mustang", "CP2A.260805.005")
assert reference or (build == "CP3A.261005.005"), (device, build)
print("Checking", device, build)
manifest = ET.parse(stock / "vendor/etc/vintf/manifest.xml")
assert any(hal.findtext("name") == "com.google.input" and hal.findtext("version") == "8"
           and any(x.text == "ITouchContextService/default" for x in hal.findall("fqname"))
           for hal in manifest.findall("hal"))
digest = re.search(r'HASH = "([0-9a-f]{40})"', source).group(1)
lib = (stock / "vendor/lib64/com.google.input-V8-ndk.so").read_bytes()
assert digest.encode() in lib and b"com.google.input.ITouchContextService" in lib
assert b"AdaptiveTouchSensitivity" in (stock / "vendor/bin/twoshay").read_bytes()
assert "start twoshay" in (stock / f"vendor/etc/init/hw/init.{device}.rc").read_text()


def apk(folder, name, sha, *symbols):
    path = stock / folder / name / (name + ".apk")
    with path.open("rb") as f:
        assert hashlib.sha256(f.read()).hexdigest() == sha, path
    with zipfile.ZipFile(path) as z:
        missing = set(symbols)
        for n in z.namelist():
            if n.endswith(".dex"):
                data = z.read(n)
                missing = {key for key in missing if key.encode() not in data}
    assert not missing, missing
    print("Verified", name)


system_ui_hashes = {
    "husky": "065e80384cf078fe6760991bc4724b70538d801410caa16afbde50f679c344cb",
    "mustang": "9c1cc644cc32e0742d09acdccf6d751e78b135b666f7e640cb6b4fc33da5496d",
    "blazer": "d626069f146882d78af2133a7f91f3fad11a428ff7be288d3f1c5eb5effe50d6",
    "frankel": "bbaa1ebe7e7a199b0d122b219fa352b8e1f14ff44d14b7210f7ec2af181ee40d",
}
apk("system_ext/priv-app", "SystemUIGoogle",
    "e42b2c4402af3122756244b9f6b73d068c976fe78e329e964882fd801e31fe29"
    if reference else system_ui_hashes[device],
    "adaptive_touch_sensitivity_enabled", "adaptiveTouchSensitivity", "Lcom/google/input/ContextPacket;")
print("Touch references match. Runtime behavior requires device testing.")
