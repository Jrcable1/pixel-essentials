#!/usr/bin/env python3
"""Cross-check the Settings XML, RR source selector and telephony keys."""
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

settings, framework = map(Path, sys.argv[1:])
pe = Path(__file__).resolve().parents[1]
android = "{http://schemas.android.com/apk/res/android}"
source = "src/com/android/settings/network/telephony/PixelNetworkSettings.java"
code = (settings / source).read_text()
bp = (settings / "Android.bp").read_text()
assert source in bp.split('soong_config_variable("rr", "pixel_sources")', 1)[1].split(
    "default: [", 1)[1].split("]", 1)[0]
marker = ET.parse(pe / "permissions/rr-pixel-network.xml").find("feature").get("name")
assert marker in code and "RrPixelDevice.isPhone()" in code
assert "carrier.overrideConfig(subId, change, false)" in code
assert "if (!Build.IS_DEBUGGABLE || !isResumed()" in code
res = settings / "res-rr-pixel"
xml = ET.parse(res / "xml/rr_pixel_network.xml")
switches = xml.findall(".//SwitchPreferenceCompat")
assert len(switches) == 13
assert all(p.get(android + "persistent") == "false" for p in switches)
cc = (framework / "telephony/java/android/telephony/CarrierConfigManager.java").read_text()
mapping = dict(re.findall(r'(KEY_\w+_BOOL)\s*=\s*"([^"]+)"', cc))
keys = re.findall(r"KEY_\w+_BOOL", code.split("String[] KEYS = {")[1].split("};")[0])
assert len(set(keys)) == len(switches)
assert set(mapping[k] for k in keys) == {p.get(android + "key") for p in switches}
inverse = code.split("boolean inverted(String key) {")[1].split("}")[0]
assert set(re.findall(r"KEY_\w+_BOOL", inverse)) == {k for k in keys if k.startswith("KEY_HIDE_")}
assert code.count("^ inverted(key)") == 2
resources = {e.get("name") for e in ET.parse(res / "values/rr_pixel_network.xml").getroot()}
refs = code + (res / "xml/rr_pixel_network.xml").read_text() + (res / "xml/mobile_network_settings.xml").read_text()
assert set(re.findall(r"(?:R.string\.|@string/)(rr_net_\w+)", refs)) == resources
assert all(e.get("revision") == "refs/heads/test-branch" for e in
           ET.parse(pe / "integration/pixel-essentials.xml").findall("project"))
print("Verified Pixel marker, Settings selection, 13 carrier keys, both inverted labels and resources.")
