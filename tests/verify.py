#!/usr/bin/env python3
"""Check imported files, mappings and Make selection without an Android checkout."""
import hashlib
import os
import re
import sys
from pathlib import Path
import subprocess
import tempfile
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[1]
muzel = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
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
lte_or_tablet = set("sailfish marlin walleye taimen blueline crosshatch sargo bonito "
                    "flame coral sunfish tangorpro".split())
translate_defaults = {"shiba", "husky", "akita", "mustang", "blazer", "frankel"}
translate_phones = set("""oriole raven bluejay panther cheetah lynx felix shiba husky akita
tokay caiman komodo comet tegu frankel blazer mustang rango stallion cubs grizzly kodiak yogi""".split())
marker = "permissions/rr-pixel-smart-5g.xml"
assert ET.parse(marker).find("feature").get("name") == "org.resurrectedremix.feature.PIXEL_SMART_5G"
share_marker = "permissions/rr-pixel-battery-share.xml"
share_devices = set(devices) - set("frankel blazer mustang rango stallion cubs grizzly kodiak yogi".split())
assert share_devices <= set(devices)
assert ET.parse(share_marker).find("feature").get("name") == "org.resurrectedremix.feature.PIXEL_BATTERY_SHARE"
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
TARGET_OUT_SYSTEM_EXT := system_ext
include product.mk
include Android.mk
all:
	@echo $(foreach g,$(PRODUCT_PACKAGES),$(foreach m,$(requires.$(g)),$(if $(source.$(m)),$(source.$(m))=$(dest.$(m)),$(m))))
""".replace("TEMP", td)
    if muzel:
        for phone in ("mustang", "blazer", "frankel"):
            product_file = (muzel / ("rr_" + phone + ".mk")).read_text()
            vendor = (muzel / phone / "proprietary-files-vendor.txt").read_text().splitlines()
            for dependency in ("vendor/bin/twoshay", "vendor/etc/init/twoshay.rc",
                               f"vendor/etc/init/hw/init.{phone}.rc",
                               "vendor/lib64/com.google.input-V8-ndk.so"):
                assert dependency in vendor, (phone, dependency)
            for name in ("vice.so", "vice.napp_header"):
                assert "vendor/etc/chre/" + name in vendor, (phone, name)
            apps = (muzel / phone / "proprietary-files.txt").read_text().splitlines()
            aiai = "DevicePersonalizationAiAiPrebuiltPixel2025"
            assert f"product/priv-app/{aiai}/{aiai}.apk;PRESIGNED" in apps, phone
            pcs = "DeviceIntelligenceNetworkPrebuiltAstrea"
            assert f"product/priv-app/{pcs}/{pcs}.apk;PRESIGNED" in apps, phone
            prefix, sep, _ = product_file.partition("$(call inherit-product, vendor/rr/config/common_full_phone.mk)")
            assert sep and "TARGET_ENABLE_RR_PIXEL_ADAPTIVE := true" in prefix.splitlines(), phone
            for flag in ("true", "false"):
                block = prefix.replace("TARGET_ENABLE_RR_PIXEL_ADAPTIVE := true",
                                       "TARGET_ENABLE_RR_PIXEL_ADAPTIVE := " + flag)
                result = subprocess.check_output(
                    ["make", "--no-print-directory", "-sf", "-", "TARGET_DEVICE=" + phone,
                     "TARGET_PRODUCT=rr_" + phone, "PRODUCT_MANUFACTURER=Google"],
                    input=block + harness, text=True)
                assert "RRPixelLiveTranslateOverlay" in result, phone
                enabled = flag == "true" and Path(f"haptics/local/{phone}/google-haptics.zip").is_file()
                assert ("RRPixelHaptics" in result) == enabled, phone
                assert ("rr-google-haptics.zip" in result) == enabled, phone
                assert ("RRPixelTouchContext" in result) == (flag == "true"), phone
                assert ("rr-pixel-adaptive.xml" in result) == (flag == "true"), phone
        print("Verified all three Muzel product prefixes with adaptive features on and off.")

    def check(device, manufacturer="Google", product=None, audio=True, haptic=True, allowed=True, smart=None, adaptive=True, translate=None, indicators=True, share=None, network=True, hbm=True, saturation=True):
        command = ["make", "--no-print-directory", "-sf", "-", "TARGET_DEVICE="+device,
                   "PRODUCT_MANUFACTURER="+manufacturer, "TARGET_PRODUCT="+(product or "rr_"+device)]
        command.append("TARGET_ENABLE_RR_PIXEL_ADAPTIVE=" + ("true" if adaptive else "false"))
        command.append("TARGET_ENABLE_RR_PIXEL_NETWORK=" + ("true" if network else "false"))
        command.append("TARGET_ENABLE_RR_PIXEL_AUTO_HBM=" + ("true" if hbm else "false"))
        if not indicators:
            command.append("TARGET_ENABLE_RR_PIXEL_INDICATORS=false")
        if translate is not None:
            command.append("TARGET_ENABLE_RR_PIXEL_LIVE_TRANSLATE=" + translate)
        if smart is not None:
            command.append("TARGET_SUPPORTS_PIXEL_SMART_5G=" + smart)
        if share is not None:
            command.append("TARGET_SUPPORTS_PIXEL_BATTERY_SHARE=" + share)
        if not audio:
            command.append("TARGET_ENABLE_RR_PIXEL_AUDIO=false")
        if not haptic:
            command.append("TARGET_ENABLE_RR_PIXEL_HAPTICS=false")
        if not saturation:
            command.append("TARGET_ENABLE_RR_PIXEL_SATURATION=false")
        actual = subprocess.check_output(command, input=harness, text=True).split()
        wanted = []
        if allowed:
            if saturation:
                wanted.append("RRPixelSaturation")
            if device in translate_phones and (translate == "true" or
                    (translate is None and device in translate_defaults)):
                wanted.append("RRPixelLiveTranslateOverlay")
            if adaptive:
                wanted.extend(["RRPixelTouchContext",
                    "permissions/rr-pixel-adaptive.xml=product/etc/permissions/rr-pixel-adaptive.xml"])
                archive = f"haptics/local/{device}/google-haptics.zip"
                if Path(archive).is_file():
                    wanted.extend(["RRPixelHaptics", archive + "=system_ext/etc/rr-google-haptics.zip"])
            if hbm:
                wanted.append("permissions/rr-pixel-auto-hbm.xml=product/etc/permissions/rr-pixel-auto-hbm.xml")
            if network and device != "tangorpro":
                wanted.append("permissions/rr-pixel-network.xml=product/etc/permissions/rr-pixel-network.xml")
            if indicators and device != "tangorpro":
                wanted.append("permissions/rr-pixel-indicators.xml=product/etc/permissions/rr-pixel-indicators.xml")
            if share != "false" and device in share_devices:
                wanted.append(share_marker + "=product/etc/" + share_marker)
            if smart != "false" and device not in lte_or_tablet:
                wanted.append(marker + "=product/etc/" + marker)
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
        check(device, saturation=False)
        check(device, hbm=False)
        check(device, network=False)
        check(device, indicators=False)
        check(device, share="false")
        check(device, share="true")
        check(device, smart="false")
        check(device, translate="false")
        check(device, translate="true")
        check(device, "OnePlus", allowed=False, smart="true", translate="true")
        check(device, "samsung", allowed=False, smart="true", translate="true")
        check(device, product="aosp_"+device, allowed=False, translate="true")
    for d in ("", "cheeseburger", "beyond1lte", "mustang_extra", "muzel", "ranzel", "generic"):
        check(d, allowed=False, translate="true")
    for phone in devices:
        check(phone, adaptive=False)
    check("mustang", audio=False)
    check("frankel", haptic=False)
    check("blazer", audio=False, haptic=False)
print("Verified 66 assets, 21 mappings, 38 Pixel targets and 542 product cases including saturation, Battery Share, Live Translate and indicators.")

# Keep the device-tree flag reference synchronized across feature guides.
reference = "## Pixel Essentials build flags"
flags = set()
for makefile in ("Android.mk", "product.mk", "clear-calling.mk"):
    flags.update(re.findall(r"TARGET_(?:ENABLE_RR_PIXEL|SUPPORTS_PIXEL)_[A-Z0-9_]+",
                            Path(makefile).read_text()))
for guide in Path(".").rglob("README.md"):
    table = guide.read_text().split(reference, 1)[-1]
    assert set(re.findall(r"^\| `(TARGET_\w+)`", table, re.M)) == flags, guide
print(f"Verified {len(flags)} build flags in every Pixel Essentials README.")
