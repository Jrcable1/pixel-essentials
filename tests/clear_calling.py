#!/usr/bin/env python3
"""Exercise the actual RR policy selector in a synced Android tree."""
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[3]
policy = root / "vendor/rr/config/permissions"
settings = root / "packages/apps/Settings"
feature = "org.resurrectedremix.feature.PIXEL_CLEAR_CALLING"
package = "com.google.android.apps.pixel.dcservice"
activity = ".feature.audio.settings.CcaSettingsActivity"
assert "RRClearCallingPolicy" in (policy.parent / "common.mk").read_text()
assert "CcaSettingsActivity" not in (policy / "lineage-sysconfig.xml").read_text()
dashboard = (settings / "src/com/android/settings/dashboard/DashboardFragment.java").read_text()
assert feature in dashboard and package + activity in dashboard
assert package + activity in (settings / "res/values/config.xml").read_text()

harness = """
my-dir := vendor/rr/config/permissions
CLEAR_VARS := /dev/null
BUILD_PREBUILT := /dev/null
TARGET_OUT_PRODUCT := product
include vendor/rr/config/permissions/Android.mk
all:
	@echo $(LOCAL_MODULE) $(LOCAL_MODULE_PATH)/$(LOCAL_MODULE_STEM) $(LOCAL_SRC_FILES)
"""
def check(device, allow, brand="Google", product=None, flag=None):
    command = ["make", "--no-print-directory", "-sf", "-", "TARGET_DEVICE="+device,
               "PRODUCT_MANUFACTURER="+brand, "TARGET_PRODUCT="+(product or "rr_"+device)]
    if flag is not None:
        command.append("TARGET_SUPPORTS_PIXEL_CLEAR_CALLING="+flag)
    result = subprocess.check_output(command, input=harness, text=True, cwd=root,
                                     env={"PATH": "/usr/bin:/bin"}).split()
    module, dest, src = result
    assert module == "RRClearCallingPolicy"
    assert dest == "product/etc/sysconfig/rr-clear-calling.xml"
    config = ET.parse(policy / src)
    enabled = config.find(f"feature[@name='{feature}']") is not None
    disabled = config.find(f"component-override[@package='{package}']/component"
                           f"[@class='{activity}'][@enabled='false']") is not None
    assert (enabled, disabled) == (allow, not allow), (command, result)

phones = """panther cheetah lynx felix shiba husky akita tokay caiman komodo comet
tegu frankel blazer mustang rango stallion cubs grizzly kodiak yogi""".split()
for phone in phones:
    check(phone, True)
    check(phone, True, "google", flag="true")
    check(phone, False, flag="false")
    check(phone, False, "OnePlus", flag="true")
    check(phone, False, "Samsung", flag="true")
    check(phone, False, product="aosp_"+phone)
for other in ("", "redfin", "oriole", "raven", "bluejay", "tangorpro", "shusky", "muzel",
              "mustang_extra", "generic", "cheeseburger", "beyond1lte", "shiba husky"):
    check(other, False, flag="true")
check("mustang", False, product="rr_shiba")
check("shiba", False, brand="Google Samsung")
print(f"Clear Calling policy passed for {len(phones)} phones and negative controls.")
