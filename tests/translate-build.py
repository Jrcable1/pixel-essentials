#!/usr/bin/env python3
"""Validate Google's existing providers and the RR overlay in a product partition."""
import argparse
from pathlib import Path
import os
import re
import shutil
import subprocess
from xml.etree import ElementTree as ET
from zipfile import ZipFile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("product", type=Path, help="product or extracted target-files PRODUCT directory")
parser.add_argument("--stock", action="store_true", help="Check Google's PixelConfigOverlayCommon instead")
parser.add_argument("--aapt2", default=os.environ.get("AAPT2") or shutil.which("aapt2")
                    or "out/host/linux-x86/bin/aapt2")
args = parser.parse_args()
product = args.product
if not product.is_dir():
    raise SystemExit(f"No product partition at {product}")


def dump(*flags):
    try:
        return subprocess.check_output([args.aapt2, "dump", *flags], text=True)
    except FileNotFoundError:
        raise SystemExit("Supply --aapt2 /path/to/aapt2")


partitions = [product]
for name in ("system", "system_ext", "vendor", "odm", "oem"):
    sibling = product.parent / (name.upper() if product.name == "PRODUCT" else name)
    if sibling.is_dir():
        partitions.append(sibling)
aiai = "com.google.android.as"
astrea = aiai + ".oss"
owner = ("com.google.android.overlay.pixelconfigcommon" if args.stock
         else "org.resurrectedremix.pixel.essentials.translate")
packages = {aiai: [], astrea: [], owner: []}
providers = {
    "config_defaultTranslationService": aiai + "/com.google.android.apps.miphone.aiai.app.AiAiTranslationService",
    "config_defaultSystemCaptionsManagerService": aiai + "/com.google.android.apps.miphone.aiai.captions.SystemCaptionsManagerService",
}
sources = {name: set() for name in providers}


def contains(data, names):
    return any(name.encode(enc) in data for name in names for enc in ("utf-8", "utf-16-le"))


for partition in partitions:
    for apk in partition.rglob("*.apk"):
        if not apk.is_file():
            continue
        with ZipFile(apk) as z:
            manifest = z.read("AndroidManifest.xml")
            overlay = contains(manifest, ["targetPackage"]) and "resources.arsc" in z.namelist()
            if not contains(manifest, packages) and not overlay:
                continue
            if overlay:
                overlay = contains(z.read("resources.arsc"), providers)
        tree = dump("xmltree", apk, "--file", "AndroidManifest.xml")
        if re.search(r'\bA: split=', tree):
            continue
        for package in packages:
            if f'package="{package}"' in tree:
                packages[package].append((apk, tree))
        if not overlay or not re.search(r'targetPackage[^=]*="android"', tree):
            continue
        resources = dump("resources", apk)
        for name, component in providers.items():
            if "string/" + name not in resources:
                continue
            if not re.search(r"string/" + name + r'\s+\(\) "' + re.escape(component) + '"', resources):
                raise SystemExit(f"Conflicting or indirect {name} in {apk}. Inspect with aapt2.")
            sources[name].add(apk)
            print(name, apk)

for package, matches in packages.items():
    if len(matches) != 1:
        raise SystemExit(f"Expected one base APK for {package}, found {[str(p) for p, _ in matches]}")
    apk, _ = matches[0]
    folder = "overlay" if package == owner else "priv-app"
    if product / folder not in apk.parents:
        raise SystemExit(f"Unexpected {package} location: {apk}")
    print(package, apk)
tree = packages[aiai][0][1]
if packages[owner][0][0] not in sources["config_defaultTranslationService"]:
    raise SystemExit("Expected translation overlay does not supply the Google provider")
for name, component in providers.items():
    if not sources[name]:
        raise SystemExit(f"No framework overlay supplies {name}")
    if f'="{component.split("/")[1]}"' not in tree:
        raise SystemExit(f"Missing service declaration for {component}")
for action in ("live_translate", "live_caption"):
    if f'="com.android.settings.action.{action}"' not in tree:
        raise SystemExit(f"Missing AiAi Settings action {action}")
needed = {"android.permission.MANAGE_UI_TRANSLATION", "android.permission.SET_SYSTEM_AUDIO_CAPTION"}
for xml in (product / "etc/permissions").glob("*.xml"):
    for rule in ET.parse(xml).findall(f"privapp-permissions[@package='{aiai}']/permission"):
        needed.discard(rule.get("name"))
if needed:
    raise SystemExit("Review product permission allowlists for " + ", ".join(sorted(needed)))
print("Provider resources, APK declarations and permission entries found. Test on hardware next.")
