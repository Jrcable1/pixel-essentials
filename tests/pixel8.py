#!/usr/bin/env python3
"""Check RR Pixel 8 series device inputs and product selection without building a ROM."""
import argparse
from pathlib import Path
import subprocess
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("google", type=Path, help="device/google containing shusky, akita and zuma")
parser.add_argument("devices", nargs="*", default=["husky", "shiba", "akita"])
args = parser.parse_args()
project = Path(__file__).resolve().parents[1]
zuma = args.google / "zuma"
common = (zuma / "common.mk").read_text()
for overlay, values in {
    "PixelConfigOverlayCommon": ["config_defaultSystemCaptionsManagerService",
                                 "com.google.android.apps.miphone.aiai.captions.SystemCaptionsManagerService"],
    "SimpleDeviceConfigOverlayZuma": ["Translate__translation_service_enabled=true",
                                      "AdaptiveAudio__enable_adaptive_audio=true"],
}.items():
    assert overlay in common, overlay
    xml = (zuma / "overlay" / overlay / "res/values/config.xml").read_text()
    for value in values:
        assert value in xml, value

for phone in args.devices:
    assert phone in {"shiba", "husky", "akita"}
    tree = args.google / ("akita" if phone == "akita" else "shusky")
    product = (tree / f"rr_{phone}.mk").read_text()
    base = (tree / f"aosp_{phone}.mk").read_text()
    assert f"PRODUCT_DEVICE := {phone}" in base and "PRODUCT_MANUFACTURER := Google" in base
    assert f"DEVICE_CODENAME := {phone}" in product and "PRODUCT_NAME := rr_$(DEVICE_CODENAME)" in product
    prefix, inherit, _ = product.partition("$(call inherit-product, vendor/rr/config/common_full_phone.mk)")
    assert inherit, phone
    vendor = (tree / phone / "proprietary-files-vendor.txt").read_text().splitlines()
    for name in ("bin/twoshay", "etc/init/twoshay.rc", f"etc/init/hw/init.{phone}.rc",
                 "lib64/com.google.input-V8-ndk.so", "etc/chre/vice.so", "etc/chre/vice.napp_header"):
        assert "vendor/" + name in vendor, (phone, name)
    apps = (tree / phone / "proprietary-files.txt").read_text().splitlines()
    for apk in ("DevicePersonalizationAiAiPrebuiltPixel2023", "DeviceIntelligenceNetworkPrebuiltAstrea"):
        assert f"product/priv-app/{apk}/{apk}.apk;PRESIGNED" in apps, (phone, apk)
    powershare = "hardware/google/pixel/powershare/device.mk" in (tree / f"device-{phone}.mk").read_text()
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        (root / "vendor").mkdir()
        (root / "vendor/pixel-essentials").symlink_to(project, target_is_directory=True)
        (root / "phony.mk").write_text("requires.$(LOCAL_MODULE) := $(LOCAL_REQUIRED_MODULES)\n")
        harness = """
my-dir := vendor/pixel-essentials
BUILD_PHONY_PACKAGE := phony.mk
CLEAR_VARS := /dev/null
BUILD_PREBUILT := /dev/null
include vendor/pixel-essentials/product.mk
include vendor/pixel-essentials/Android.mk
all:
	@echo $(foreach pkg,$(PRODUCT_PACKAGES),$(requires.$(pkg))) $(SYSTEM_EXT_PRIVATE_SEPOLICY_DIRS)
"""
        modules = subprocess.check_output(["make", "-sf", "-", "TARGET_DEVICE="+phone,
            "TARGET_PRODUCT=rr_"+phone, "PRODUCT_MANUFACTURER=Google"],
            cwd=temp, input=prefix + harness, text=True).split()
        for name in ("RRPixelAdaptiveFeature", "RRPixelTouchContext", "RRPixelLiveTranslateOverlay",
                     "RRPixelSmart5gFeature", "RRPixelIndicatorsFeature", "RRPixelBatteryShareFeature"):
            assert modules.count(name) == 1, (phone, name)
        staged = (project / "haptics/local" / phone / "google-haptics.zip").is_file()
        for name in ("RRPixelHaptics", "RRGoogleHapticsRuntime", "vendor/pixel-essentials/haptics/sepolicy"):
            assert modules.count(name) == int(staged), (phone, name)
    print(f"{phone} inputs and selection passed. Staged vibration={staged}, PowerShare include={powershare}")
