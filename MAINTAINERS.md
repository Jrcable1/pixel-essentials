# Pixel Essentials maintainer guide

[Feature overview and build flags](README.md) · [Battery Share](#battery-share) · [Smart 5G](#smart-5g) · [Clear Calling](#clear-calling) · [Release checks](#release-checks)

## Source setup

Start in the RR 17 source root. Check for uncommitted changes and duplicate project entries first. If you already have a local manifest for these projects, update its revisions in place and skip the download. Keep your device, kernel and GMS projects. For Mustang, Blazer and Frankel, use the [Muzel device tree](https://github.com/austineyoung2000/android_device_google_muzel/tree/rr-17.0).

The [local manifest](integration/pixel-essentials.xml) selects development revisions. For a **stable build**, change all four `refs/heads/test-branch` revisions in your local copy to `refs/heads/rr-17.0` before syncing. The development version of `vendor/rr` supplies the Soong Pixel source selector.

```sh
mkdir -p .repo/local_manifests
curl -fL https://raw.githubusercontent.com/austineyoung2000/pixel-essentials/test-branch/integration/pixel-essentials.xml \
  -o .repo/local_manifests/pixel-essentials.xml
```

After selecting the revisions, sync all four paths together.

```sh
repo sync vendor/rr vendor/pixel-essentials packages/apps/Settings frameworks/base
python3 vendor/pixel-essentials/tests/clear_calling.py
python3 vendor/pixel-essentials/tests/verify.py
```

Review the [build flags](README.md#pixel-essentials-build-flags) before building. For Adaptive Vibration, [stage the matching runtime](haptics/README.md#prepare-the-build) first. Without it, the build omits the vibration host. Adaptive Touch and Sound can still be included.

## Device eligibility

Apply [pixel-gate.mk](pixel-gate.mk) after product resolution. Put new modules inside the guarded section of [Android.mk](Android.mk). Keep feature-specific requirements aligned with [RrPixelDevice](https://github.com/austineyoung2000/frameworks_base/blob/rr-17.0/core/java/com/android/internal/util/RrPixelDevice.java) in the framework.

Test an eligible phone, a mismatched RR product, an unknown codename and a non-Google manufacturer with the flag enabled. Check that builds without Pixel Essentials retain their existing RR controls. For Adaptive Sound, an existing Google tile must remain visible under the normal dashboard rules.

## Battery Share

Open **Settings → Battery → Battery Share** as the system user. The controls require a readable PowerShare service. Pixel 10 and 11 families are excluded. Other devices retain their existing PowerShare tile behavior when the extension is unavailable.

The cutoff defaults to 20% and can be set from 10% to 50%. Sharing stops at the higher of the configured cutoff and the hardware minimum, or when Battery Saver turns on. Charging above the cutoff does not restart sharing.

After flashing, check both commands on a supported phone.

```sh
adb shell pm has-feature org.resurrectedremix.feature.PIXEL_BATTERY_SHARE
adb shell service check vendor.lineage.powershare.IPowerShare/default
```

Expect `true` and a service reported as found. Verify that a Qi accessory charges, and toggle from both Battery and the PowerShare tile. With battery between 10% and 50%, raise the cutoff to the current charge and verify sharing stops. Lower it, enable sharing again, remove the tile, close Settings and turn on Battery Saver. Check that charging stops and stays off after leaving Battery Saver. Confirm that the cutoff survives reboot and that the controls are absent on Pixel 8a.

## Smart 5G

Open **Settings → Network & internet → SIMs → your SIM → Smart 5G**. When enabled, it temporarily limits 5G on validated Wi-Fi, while the screen is off, when this SIM is inactive for data, during Battery Saver or below 10% charge. It leaves the preferred network selection alone.

The [shared Pixel gate](pixel-gate.mk) and [5G phone list](Android.mk) control installation of `/product/etc/permissions/rr-pixel-smart-5g.xml`. Both Settings and SystemServer require the feature declared by this file. Without Pixel Essentials, the switch stays hidden and the service does not start. The switch also requires a valid subscription, LTE and NR support, compatible network controls and an unrestricted admin user.

Set `TARGET_SUPPORTS_PIXEL_SMART_5G := false` in BoardConfig to omit the feature. Setting it to true cannot bypass the Pixel checks. This flag is independent of Clear Calling. Before changing from an earlier Smart 5G build to a build without the service, turn Smart 5G off on each SIM and allow the power restriction to clear.

After flashing, check `adb shell pm has-feature org.resurrectedremix.feature.PIXEL_SMART_5G`. Expect true on eligible builds. Test switching Wi-Fi on and off with the screen awake and Battery Saver off, and verify your preferred network selection stays unchanged.

## Clear Calling

On eligible Pixel 7 and newer phones, Google’s Device Connectivity Service may publish **Clear Calling** under **Settings → Sound & vibration**. Google supplies the service and audio processing. The integration leaves RR’s suppression in place on Pixel 6 and older devices, tablets and unlisted targets.

The [RR vendor build](https://github.com/austineyoung2000/vendor_rr/blob/rr-17.0/config/permissions/Android.mk) installs exactly one policy at `/product/etc/sysconfig/rr-clear-calling.xml`. The shared Pixel check runs first, followed by the [phone allowlist and feature flag](clear-calling.mk).

| Build result | Policy installed | What Settings does |
| --- | --- | --- |
| Both checks pass and the flag is enabled (default) | [Enabled XML](https://github.com/austineyoung2000/vendor_rr/blob/rr-17.0/config/permissions/clear-calling-enabled.xml) declares `org.resurrectedremix.feature.PIXEL_CLEAR_CALLING` | Allows Google’s Clear Calling entry when the service publishes it |
| Either check fails, the flag is off, or Pixel Essentials is absent | [Disabled XML](https://github.com/austineyoung2000/vendor_rr/blob/rr-17.0/config/permissions/clear-calling-disabled.xml) disables `CcaSettingsActivity` | Keeps RR’s suppression in place |

[RR Settings](https://github.com/austineyoung2000/packages_apps_Settings/blob/rr-17.0/src/com/android/settings/dashboard/DashboardFragment.java) checks the device, package, activity and feature declaration before allowing the exception. The Google service (`com.google.android.apps.pixel.dcservice`) may still be installed on other devices for features such as Pixel Buds. Its presence alone does not enable Clear Calling.

After flashing, check the policy and Google package from your computer.

```sh
adb shell pm has-feature org.resurrectedremix.feature.PIXEL_CLEAR_CALLING
adb shell pm path com.google.android.apps.pixel.dcservice
adb shell dumpsys package com.google.android.apps.pixel.dcservice | grep -i CcaSettingsActivity
```

Expect the feature to report true on eligible builds. If the Google package is missing, the menu will be unavailable. Check the toggle after reboot. Compare the same phone call with the remote caller near steady background noise, first with the setting off and then on. Check whether the listener on the Pixel hears less noise while speech stays clear. Report the device, build, call type and result separately from menu visibility.

## Release checks

Run `python3 tests/verify.py` from the Pixel Essentials repository with Python 3 and GNU Make. This checks asset hashes, XML, mappings, build selection and opt-outs. Run `python3 tests/haptics-build.py` to [check OTA packaging](tests/haptics-build.py) without downloading firmware. The test covers both unpacked target files and ZIP archives, including missing or invalid components. Use the feature guides for hardware checks.

| Feature | What to verify |
| --- | --- |
| [Adaptive Sound](adaptive/ADAPTIVE_SOUND.md) | Confirm a single Settings entry, speaker calibration and changing EQ values. |
| [Adaptive Touch](adaptive/README.md#verification) | Check both switch states across rotation. Test physical sensitivity separately. |
| [Adaptive Vibration](haptics/README.md) | Check the archive, controller registration and scale changes before testing actual alerts. |
| [Live Translate](translate/README.md) | Check the packaged providers, then test chat and caption translation on the device. |
| [Indicators](indicators/README.md) | Test each switch against actual voice registration or LTE carrier aggregation. |

### Audio and vibration assets

- Audio goes to `/product/media/audio/{alarms,notifications,ringtones}`.
- Haptics go to `/product/media/vibration/{notifications,ringtones}`. A product overlay supplies two filename-to-metric-ID arrays. If your tree already defines these arrays, check overlay precedence before shipping. Arrays are replaced as a unit.

```sh
adb shell 'find /product/media/audio -type f -name "RR_*.ogg" | wc -l'
adb shell 'find /product/media/vibration -type f -name "RR_*.xml" | wc -l'
adb shell 'cmd overlay list android | grep com.resurrectedremix.pixel.essentials.vibration'
```

A fully enabled Pixel build should report 45 and 21, with the overlay enabled. Preview a sound and a pattern in the picker before release. When reporting issues, include the device codename, RR build, picker name and the affected file.

The installed filenames start with `RR_`. Some pickers display embedded titles. Check the active picker and vibrator capabilities if a pattern is missing.
