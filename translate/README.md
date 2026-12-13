# Google Live Translate on RR 17

This branch tests translated chat text and translated Live Captions. On Mustang, Blazer and Frankel the product overlay supplies only Android's `config_defaultTranslationService`. It points to the Google service already in Android System Intelligence (ASI). Laguna's PixelConfigOverlayCommon keeps ownership of the system captions manager. No changes to GMS, carrier settings, IMS, dialer selection, content capture policy, permissions or Google APKs are included. Voice translation in calls and dubbed media audio are outside this test.

The Pixel Essentials RR product and Google device checks apply. These three phones default on. Set `TARGET_ENABLE_RR_PIXEL_LIVE_TRANSLATE := false` before RR product inheritance to opt out. Other listed Pixel 6 and newer phone trees require explicit opt-in with `true` and compatible providers. Keep the existing Google apps supplied by the device vendor.

## Reproduce the stock comparison

Reference build was Mustang CP2A.260805.005. Extract product and the system framework from the matching factory image on each refresh. Run from the ROM root with aapt2 on PATH or pass `--aapt2 PATH`.

```sh
python3 vendor/pixel-essentials/tests/translate-build.py /path/to/stock/product --stock
```

Inspect PixelConfigOverlayCommon.apk using `aapt2 dump resources`. Match both service names against `aapt2 dump xmltree ASI.apk --file AndroidManifest.xml`. Check the translation service binding permission, Settings actions live_translate and live_caption, and privapp allowlists. Review Laguna's SimpleDeviceConfigOverlayLaguna Translate flags if Settings or language downloads change.

## Check a fresh RR build

After selecting a target and building successfully, use its unpacked target files. No target-files ZIP is needed.

```sh
root="$(get_build_var PRODUCT_OUT)/obj/PACKAGING/target_files_intermediates/$(get_build_var TARGET_PRODUCT)-target_files"
python3 vendor/pixel-essentials/tests/translate-build.py "$root/PRODUCT"
```

If packaging skipped that directory, use `"$(get_build_var PRODUCT_OUT)/product"` from a clean build. The checker scans sibling partitions for duplicate ASI, Private Compute Services and RR overlay base packages, checks direct provider mappings in framework overlays and checks product permission entries. An indirect reference needs manual review. Identical provider mappings are allowed. Generated paths can hide overwritten sources, so also investigate any duplicate module or install warnings from Soong and Make. Confirm the active overlay order and permission grants on the phone.

## Test record

- Mustang stock product inspection passed. Both providers, Settings actions and product permission entries were present.
- Compiled the RR resource against the stock framework. A fixture using the compiled Laguna caption overlay, RR translation overlay, stock ASI, Private Compute Services and permission XML passed. Adding a second ASI base APK or a different translation service failed as expected.
- Product selection passed 279 cases, including the three Muzel product prefixes, opt-out and unsupported devices.
- Full RR builds with local GMS and generated vendor files, language downloads and actual translation are pending for all three devices.

## After flashing

Run `sh vendor/pixel-essentials/tests/translate-device.sh` on the build host with one adb device. Check that translation is found, both providers resolve to ASI, both actions resolve and grants are present.

1. Open Settings → System → Live Translate. Enable it and download Spanish over Wi-Fi with English as the target.
2. Open a supported chat with an incoming Spanish message. Verify the translation prompt and English text, then restore the original.
3. Enable Live Caption and choose caption translation to English. Play Spanish speech with player subtitles off. Compare translated text with the original Spanish captions.
4. Disable Live Translate and repeat. Record the build fingerprint, ASI version, language pair, observed results and any failures without private message content. A visible toggle or running service alone cannot establish success.

Google references are [Live Translate](https://support.google.com/pixelphone/answer/11209263?hl=en) and [Live Caption](https://support.google.com/accessibility/android/answer/9350862?hl=en).

## Pixel Essentials build flags

Use `test-branch` for Pixel Essentials, Settings and frameworks/base together on this test build. Keep vendor/rr and Muzel on `rr-17.0`. All switches below are optional. Set product flags before inheriting the RR common product and board flags in BoardConfig.mk. No flag bypasses the RR Google Pixel gate.

| Flag | Location | Default and scope |
| --- | --- | --- |
| `TARGET_ENABLE_RR_PIXEL_AUDIO` | Product | On for eligible Pixels. Bundled sounds only. |
| `TARGET_ENABLE_RR_PIXEL_HAPTICS` | Product | On for eligible Pixels. Vibration pattern collection only. |
| `TARGET_ENABLE_RR_PIXEL_ADAPTIVE` | Product | On for mustang, blazer and frankel. Adaptive Sound, Touch and Vibration share this flag. Vibration also needs the matching local archive. |
| `TARGET_ENABLE_RR_PIXEL_LIVE_TRANSLATE` | Product | On for mustang, blazer and frankel. Other listed Pixel 6+ phones require explicit `true` and compatible Google providers. Chat and caption translation only. |
| `TARGET_ENABLE_RR_PIXEL_INDICATORS` | Product | On for listed Pixel phones. The three user preferences are off by default. |
| `TARGET_SUPPORTS_PIXEL_BATTERY_SHARE` | Board | On for the ten listed Pixel 5–9 phones with PowerShare. Set to `false` to opt out. |
| `TARGET_SUPPORTS_PIXEL_SMART_5G` | Board | On for listed 5G Pixel phones. Per-SIM Smart 5G defaults off. |
| `TARGET_SUPPORTS_PIXEL_CLEAR_CALLING` | Board | On for listed Pixel 7+ phones with Google's service. |

Set a flag to `false` to omit its integration. For example, `TARGET_ENABLE_RR_PIXEL_INDICATORS := false` removes the marker and hides all three preferences. It leaves normal carrier icons intact.
