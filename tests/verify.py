#!/usr/bin/env python3
"""Check imported files, mappings and Make selection without an Android checkout."""
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[1]
os.chdir(root)
assets = {}
for line in Path("SHA256SUMS").read_text().splitlines():
    digest, name = line.split()
    path = Path(name)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, name
    if path.suffix == ".xml":
        assert ET.parse(path).getroot().tag == "vibration-effect"
    else:
        assert path.read_bytes().startswith(b"OggS")
    assets[name] = path
assert len(assets) == 66
for path in Path(".").rglob("*.xml"):
    ET.parse(path)
mapped = ET.parse("overlay/res/values/config.xml").findall(".//item")
assert len(mapped) == len({item.text.split(",")[1] for item in mapped}) == 21
assert {i.text.split(",")[0] for i in mapped} == {
    "RR_" + p.name for p in assets.values() if p.suffix == ".xml"
}

devices = """sailfish marlin walleye taimen
blueline crosshatch sargo bonito
flame coral sunfish bramble redfin
oriole raven bluejay panther cheetah lynx felix tangorpro
shiba husky akita tokay caiman komodo comet tegu
frankel blazer mustang rango stallion
cubs grizzly kodiak yogi""".split()
assert len(set(devices)) == 38
with tempfile.TemporaryDirectory() as td:
    temp = Path(td)
    (temp/"clear.mk").write_text("LOCAL_REQUIRED_MODULES :=\nLOCAL_SRC_FILES :=\n")
    (temp/"module.mk").write_text(
        "source.$(LOCAL_MODULE) := $(LOCAL_SRC_FILES)\n"
        "dest.$(LOCAL_MODULE) := $(LOCAL_MODULE_PATH)/$(LOCAL_MODULE_STEM)\n")
    (temp/"group.mk").write_text("requires.$(LOCAL_MODULE) := $(LOCAL_REQUIRED_MODULES)\n")
    harness = """
my-dir := .
CLEAR_VARS := TEMP/clear.mk
BUILD_PREBUILT := TEMP/module.mk
BUILD_PHONY_PACKAGE := TEMP/group.mk
TARGET_OUT_PRODUCT := product
include product.mk
include Android.mk
all:
	@echo $(foreach g,$(PRODUCT_PACKAGES),$(foreach m,$(requires.$(g)),$(if $(source.$(m)),$(source.$(m))=$(dest.$(m)),$(m))))
""".replace("TEMP", td)
    def check(device, manufacturer="Google", product=None, audio=True, haptic=True, allowed=True):
        command = ["make", "--no-print-directory", "-sf", "-", "TARGET_DEVICE="+device,
                   "PRODUCT_MANUFACTURER="+manufacturer, "TARGET_PRODUCT="+(product or "rr_"+device)]
        if not audio:
            command.append("TARGET_ENABLE_RR_PIXEL_AUDIO=false")
        if not haptic:
            command.append("TARGET_ENABLE_RR_PIXEL_HAPTICS=false")
        actual = subprocess.check_output(command, input=harness, text=True).split()
        wanted = []
        if allowed:
            for name, path in assets.items():
                vib = path.suffix == ".xml"
                if (haptic if vib else audio):
                    directory = str(path.parent) + ("s" if vib else "")
                    wanted.append(f"{name}=product/media/{directory}/RR_{path.name}")
            if haptic:
                wanted.append("RRPixelEssentialsVibrationOverlay")
        assert sorted(actual) == sorted(wanted), (device, manufacturer, product, actual)
    for device in devices:
        check(device)
        check(device, "OnePlus", allowed=False)
        check(device, "samsung", allowed=False)
        check(device, product="aosp_"+device, allowed=False)
    for d in ("", "cheeseburger", "beyond1lte", "mustang_extra", "muzel", "ranzel", "generic"):
        check(d, allowed=False)
    check("mustang", audio=False)
    check("frankel", haptic=False)
    check("blazer", audio=False, haptic=False)
print("Verified 66 files, 21 mappings, 38 Pixel targets and 162 product cases.")
