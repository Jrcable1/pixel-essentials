# Adaptive Vibration for Resurrected Remix

The usual Google Pixel gate and `TARGET_ENABLE_RR_PIXEL_ADAPTIVE` apply. Mustang has demonstrated live scale changes at 0.60, 1.00 and 1.80. Physical alert strength and device behavior on blazer and frankel still need testing.

## Prepare the build

Pixel 8 (shiba), 8 Pro (husky), 8a (akita), mustang, blazer and frankel have individually pinned Google archives from CP3A.261005.005. Other RR Pixels can experimentally stage the pinned Mustang app as a reference. This loads only application code and resources. It never flashes the donor image. Compatibility on those targets is unknown. Skip staging to omit the host. The runtime checks its digest, the Google VICE nanoapp and the framework control service before startup.

Muzel supplies the haptics SELinux domain in its board tree. For other staged products the shared product includes the same narrow domain. Verify the policy compiles and the host runs under `rr_pixel_haptics_app` in enforcing mode. See [Pixel 8 tests](../tests/PIXEL_8.md).

From the Android root, stage each target once before building. Use Python 3, curl and debugfs from e2fsprogs. Allow about 530 MB of temporary space per target. The downloader reads about 215–238 MB per target from Google's CP3A.261005.005 factory archive.

```sh
(
    set -e
    for device in "$(get_build_var TARGET_DEVICE)"
    do
        python3 vendor/pixel-essentials/haptics/check-build.py "$device" --ensure
        python3 vendor/pixel-essentials/tests/haptics.py "$device"
    done
)
```

To stage offline, run `python3 vendor/pixel-essentials/haptics/prepare.py DEVICE` with `--image /path/to/system_ext.img` or `--apk /path/to/PersistentBackgroundServices.apk` from the matching release. The script verifies SHA-256 before replacing a local archive. A failed update leaves an existing staged copy in place. Keep proprietary inputs local and check distribution rights before publishing a build.

Use your normal RR build command. Without a staged file the product omits both the runtime and its host. To remove this feature, move the target's `haptics/local/<device>/google-haptics.zip` outside the project and rebuild with a clean product output.

## Verify before flashing

After a successful build, run this in the same Android shell with your RR product selected.

```sh
python3 vendor/pixel-essentials/haptics/check-build.py "$(get_build_var TARGET_DEVICE)" \
    --product-out "$(get_build_var PRODUCT_OUT)"
```

Android 17 can build the OTA directly from the unpacked target-files directory. The checker prefers that directory and also accepts a target-files ZIP. For multiple builds, use `--target-files PATH` to select a specific directory or archive. The flashable OTA has a different layout. The check verifies the device-specific runtime digest and the presence of the host and feature marker. Controller registration still requires a live device.

## What runs

The read-only file at `/system_ext/etc/rr-google-haptics.zip` contains the **complete original Google APK** as a code and resource archive. Package Manager does not install that APK or grant its manifest permissions. A separate platform-signed RR process checks the device-specific digest, framework service and VICE nanoapp. It loads Google's PixelVibratorService and its dependencies. The small JNI allocator reproduces the constructor removed by optimization in this release. The ROM supplies startup, permissions and the switch. Google code handles detection, rules and scaling.

The host skips startup if the stock package is installed. It attempts controller startup once per boot to prevent a persistent crash loop. If it dies after initialization, reboot to retry. Any firmware change requires checking the entry points, resources, controller protocol and hashes again.

## Device test

1. Boot, unlock and wait for the hub. Open **Settings → Sound & vibration → Vibration & haptics** as the owner. Enable the master vibration setting. Adaptive Vibration defaults to off when the secure key is absent.
2. Run `sh vendor/pixel-essentials/tests/adaptive-device.sh` over ADB before and after switching on. Check controller registration, the per-usage scales and recent alert history. Only on builds containing the updated StatusProvider dump handler, prefix the command with `RR_HAPTICS_DUMP=1` to check `ready=true`, `enabled=true` and `hubClient=true`. The old handler can terminate the host during a dump. A live Binder alone cannot confirm registration.
3. Use the same ringtone and call intensity in hand, in a pocket and on a table. Check the vibration parameters immediately after each call. Repeat with adaptation off and after reboot. Compare against the same stock build where possible. A visible switch or a single scale value cannot establish stock behavior.
4. If the row is absent, check the host state, the RRPixelHaptics log and SELinux denials. Keep enforcing mode enabled.

## Pixel Essentials build flags

See [build integration](../README.md#build-integration) for stable and development branches. Set product flags before inheriting the RR common product and board flags in `BoardConfig.mk`. Device restrictions apply to every flag.

| Flag | Location | Default and scope |
| --- | --- | --- |
| `TARGET_ENABLE_RR_PIXEL_AUDIO` | Product | On for eligible Pixels. Bundled sounds only. |
| `TARGET_ENABLE_RR_PIXEL_HAPTICS` | Product | On for eligible Pixels. Vibration pattern collection only. |
| `TARGET_ENABLE_RR_PIXEL_ADAPTIVE` | Product | All RR Pixels. Sound and Touch require compatible Google services. Vibration requires a staged archive, VICE and the vibrator service. |
| `TARGET_ENABLE_RR_PIXEL_THERMALS` | Product | Included on eligible Pixels. Set to `false` to omit. |
| `TARGET_ENABLE_RR_PIXEL_LIVE_TRANSLATE` | Product | On for shiba, husky, akita, mustang, blazer and frankel. Other listed Pixel 6+ phones require explicit `true` and compatible Google providers. Chat and caption translation only. |
| `TARGET_ENABLE_RR_PIXEL_AUTO_HBM` | Product | Included on eligible Pixels. Custom sunlight policy starts off and requires RR-managed HBM. |
| `TARGET_ENABLE_RR_PIXEL_NETWORK` | Product | On for Pixel phones. Temporary carrier policy tests require a debuggable build. |
| `TARGET_ENABLE_RR_PIXEL_SATURATION` | Product | On for eligible RR Pixel products. Set to `false` to omit the Display saturation page. |
| `TARGET_ENABLE_RR_PIXEL_INDICATORS` | Product | On for listed Pixel phones. The three user preferences are off by default. |
| `TARGET_SUPPORTS_PIXEL_BATTERY_SHARE` | Board | Excluded on the Pixel 10 and 11 families. Other RR Pixels require a working PowerShare service. Set to `false` to opt out. |
| `TARGET_SUPPORTS_PIXEL_SMART_5G` | Board | On for listed 5G Pixel phones. Per-SIM Smart 5G defaults off. |
| `TARGET_SUPPORTS_PIXEL_CLEAR_CALLING` | Board | On for listed Pixel 7+ phones with Google's service. |

Set a flag to `false` to omit its integration. For example, `TARGET_ENABLE_RR_PIXEL_INDICATORS := false` removes the marker and hides all three preferences. It leaves normal carrier icons intact.
