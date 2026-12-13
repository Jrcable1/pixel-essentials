[![Pixel Essentials for Resurrected Remix](art/heartbeat.gif)](art/heartbeat.gif)

# Pixel Essentials

**[VoLTE, VoWiFi and LTE+ indicators](indicators/README.md)** are included by default on eligible RR Pixel phones with the [matching test branches](integration/pixel-essentials.xml). No device-tree flag is required. Each switch starts off under **Settings → Network & internet**. See [device-tree setup](indicators/README.md#device-tree-setup) for the optional opt-out and build checks.

**[Live Translate](translate/README.md)** tests Google chat and caption translation on Mustang, Blazer and Frankel. On-device verification is pending.

**[Adaptive Sound](adaptive/ADAPTIVE_SOUND.md)** opens Google's speaker calibration settings on supported Muzel builds. See the Mustang test results and release verification procedure for maintainers.

**[Adaptive Touch](adaptive/README.md)** uses the Google touch service on mustang, blazer and frankel. It works independently of the optional vibration archive.

**[Adaptive Vibration](haptics/README.md)** is available for mustang, blazer and frankel after staging the matching Google firmware archive before the build.

**Pixel Essentials adds 45 sounds and 21 vibration patterns to Resurrected Remix on Google Pixel devices.** Your current ringtone, notification sound and alarm stay selected. You can pick a new one whenever you like.

On eligible Pixel phones, Pixel Essentials also lets Google’s [Clear Calling](#how-clear-calling-is-gated) appear under **Settings → Sound & vibration**.

On compatible Pixel phones, [Smart 5G](#smart-5g) is available per SIM and starts off.

On [supported Pixels](#battery-share), open **Settings → Battery → Battery Share** to charge a Qi accessory from your phone.

[View static banner](art/banner.png) · [Browse sounds](audio) · [Browse patterns](vibration)

## Where to find the new choices

| Collection | Count | Where to look |
| --- | ---: | --- |
| Ringtones | 14 | Settings → Sound & vibration → Phone ringtone |
| Notifications | 17 | Settings → Sound & vibration → Default notification sound |
| Alarms | 14 | Clock → Alarm → Alarm sound |
| Call vibration patterns | 10 | The ringtone picker on supported builds |
| Notification vibration patterns | 11 | The notification picker on supported builds |

Try **Your New Adventure** for calls, **Gentle Gong** for notifications or **Bright Morning** for alarms. The filenames start with `RR_` on the device. Some pickers display the embedded title instead.

This collection ships inside the ROM. There is no APK to install or ZIP to flash. Picker support varies by build. Vibration patterns also depend on the device's vibrator capabilities. A Wi-Fi tablet may omit call settings.

## For RR maintainers

The shared RR build includes both collections automatically for the 38 [listed Pixel codenames](pixel-gate.mk). The target must be `rr_<codename>`, the final device must match that codename and the product manufacturer must be Google. These checks control what gets packaged at build time. They do not authenticate hardware after boot.

### Pixel-only policy

Every feature must pass [the shared Pixel gate](pixel-gate.mk) before it can install payloads or enable a Settings entry. Use the guarded section in Android.mk for new packages. For features selected by other repositories, include the same gate after product resolution and keep the feature disabled when Pixel Essentials is absent. A feature may narrow eligibility to a device subset. A build flag must never expand eligibility. Test a supported phone, a mismatched RR product, an unknown device and a non-Google manufacturer with the feature forced on.

### Combined test build

Push new Pixel Essentials work to `test-branch` in each affected repository. Keep `rr-17.0` for stable releases.

Use the [test manifest](integration/pixel-essentials.xml) for Pixel Essentials, Settings and frameworks/base together. All three use `test-branch`. Keep vendor/rr on `rr-17.0`.

| Feature | Pixel 8 Pro (husky) | mustang, blazer and frankel |
| --- | --- | --- |
| Battery Share | Requires a working PowerShare service | Excluded |
| VoLTE, VoWiFi and LTE+ indicators | Included, switches default off | Included, switches default off |
| Smart 5G | Available on eligible SIMs | Available on eligible SIMs |
| Live Translate | Opt in with `TARGET_ENABLE_RR_PIXEL_LIVE_TRANSLATE := true` and verify Google providers | Included by default, verify Google providers |
| Adaptive Sound and Touch | Outside the current integration | Included with the existing Google dependencies |
| Adaptive Vibration | Outside the current integration | Requires the [matching local firmware archive](haptics/README.md) |

The status bar switches affect display only. They leave SIM calling controls and carrier aggregation unchanged. Product selection tests do not confirm physical charging, translation or network registration.

### Battery Share

Supported models are Pixel 5, 6 and 6 Pro, 7 and 7 Pro, 8 and 8 Pro, and 9, 9 Pro and 9 Pro XL. A-series phones, Folds and Pixel 10 models are excluded. The new controls appear for the system user only when SystemUI can read the PowerShare hardware service. The existing Quick Settings tile remains independent of this extension on other devices.

The cutoff defaults to 20%. Adjust it from 10% to 50% under **Settings → Battery**. Sharing stops at or below the cutoff, at a higher hardware minimum, or when Battery Saver turns on. Charging above the limit does not turn sharing back on. The switch reports the state of the transmitter, not confirmation that an accessory is drawing power.

Build Settings and frameworks/base with the matching Pixel Essentials changes. The device tree must supply the PowerShare service and its permissions. Eligible builds opt in automatically. Set `TARGET_SUPPORTS_PIXEL_BATTERY_SHARE := false` in BoardConfig to omit the extension. A true flag cannot expand the [allowlist](Android.mk).

After flashing, check both commands on a supported phone.

```sh
adb shell pm has-feature org.resurrectedremix.feature.PIXEL_BATTERY_SHARE
adb shell service check vendor.lineage.powershare.IPowerShare/default
```

Expect `true` and a service reported as found. Verify that a Qi accessory charges, and toggle from both Battery and the PowerShare tile. With battery between 10% and 50%, raise the cutoff to the current charge and verify sharing stops. Lower it, enable sharing again, remove the tile, close Settings and turn on Battery Saver. Check that charging stops and stays off after leaving Battery Saver. Confirm that the cutoff survives reboot and that the controls are absent on Pixel 8a.

### Smart 5G

Open **Settings → Network & internet → SIMs → your SIM → Smart 5G**. When enabled, it temporarily limits 5G on validated Wi-Fi, while the screen is off, when this SIM is inactive for data, during Battery Saver or below 10% charge. It leaves the preferred network selection alone.

The [shared Pixel gate](pixel-gate.mk) and [5G phone list](Android.mk) control installation of `/product/etc/permissions/rr-pixel-smart-5g.xml`. Both Settings and SystemServer require the feature declared by this file. Without Pixel Essentials, the switch stays hidden and the service does not start. The switch also requires a valid subscription, LTE and NR support, compatible network controls and an unrestricted admin user.

Set `TARGET_SUPPORTS_PIXEL_SMART_5G := false` in BoardConfig to omit the feature. Setting it to true cannot bypass the Pixel checks. This flag is independent of Clear Calling. Before changing from an earlier Smart 5G build to a build without the service, turn Smart 5G off on each SIM and allow the power restriction to clear.

After flashing, check `adb shell pm has-feature org.resurrectedremix.feature.PIXEL_SMART_5G`. Expect true on eligible builds. Test switching Wi-Fi on and off with the screen awake and Battery Saver off, and verify your preferred network selection stays unchanged.

### How Clear Calling is gated

This branch also lets Google's Device Connectivity Service show **Clear Calling** in **Settings → Sound & vibration** on eligible Pixel 7 and newer phones. It does not install Google's service or implement the audio processing. The menu depends on the installed Google packages and their own eligibility checks. Pixel 6 and older, tablets, other manufacturers and unknown targets retain RR's block.

The [RR vendor build](https://github.com/austineyoung2000/vendor_rr/blob/rr-17.0/config/permissions/Android.mk) installs exactly one policy at `/product/etc/sysconfig/rr-clear-calling.xml`. The shared Pixel check runs first, followed by the [phone allowlist and feature flag](clear-calling.mk).

| Build result | Policy installed | What Settings does |
| --- | --- | --- |
| Both checks pass and the flag is enabled (default) | [Enabled XML](https://github.com/austineyoung2000/vendor_rr/blob/rr-17.0/config/permissions/clear-calling-enabled.xml) declares `org.resurrectedremix.feature.PIXEL_CLEAR_CALLING` | Allows Google’s Clear Calling entry when the service publishes it |
| Either check fails, the flag is off, or Pixel Essentials is absent | [Disabled XML](https://github.com/austineyoung2000/vendor_rr/blob/rr-17.0/config/permissions/clear-calling-disabled.xml) disables `CcaSettingsActivity` | Keeps RR’s suppression in place |

[RR Settings](https://github.com/austineyoung2000/packages_apps_Settings/blob/rr-17.0/src/com/android/settings/dashboard/DashboardFragment.java#L373-L394) checks the package, activity and feature declaration before allowing the exception. The Google service (`com.google.android.apps.pixel.dcservice`) may still be installed on other devices for features such as Pixel Buds. Its presence alone does not enable Clear Calling.

### Test Smart 5G and Clear Calling

The [local manifest](integration/pixel-essentials.xml) selects the shared test branches and stable vendor/rr. Check for local edits and existing overrides for these paths before syncing. These branches retain the color preset APIs and Clear Calling changes. Keep your device, kernel and GMS projects. For Mustang, Blazer and Frankel, use [Muzel rr-17.0](https://github.com/austineyoung2000/android_device_google_muzel/tree/rr-17.0) to pick up the device flags. If using custom overrides, match the four revisions there instead.

```sh
mkdir -p .repo/local_manifests
curl -fL https://raw.githubusercontent.com/austineyoung2000/pixel-essentials/test-branch/integration/pixel-essentials.xml \
  -o .repo/local_manifests/pixel-essentials.xml
repo sync vendor/rr vendor/pixel-essentials packages/apps/Settings frameworks/base
python3 vendor/pixel-essentials/tests/clear_calling.py
python3 vendor/pixel-essentials/tests/verify.py
```

The [Clear Calling allowlist](clear-calling.mk) is enabled by default on matching Google RR products. To opt out, set `TARGET_SUPPORTS_PIXEL_CLEAR_CALLING := false` in your device BoardConfig. Setting it to true cannot bypass the allowlist. The audio and vibration options are independent.

After flashing, check the policy and Google package from your computer.

```sh
adb shell pm has-feature org.resurrectedremix.feature.PIXEL_CLEAR_CALLING
adb shell pm path com.google.android.apps.pixel.dcservice
adb shell dumpsys package com.google.android.apps.pixel.dcservice | grep -i CcaSettingsActivity
```

Expect the feature to report true on eligible builds. If the Google package is missing, this branch cannot supply the menu. Check the toggle after reboot. Compare the same phone call with the remote caller near steady background noise, first with the setting off and then on. Check whether the listener on the Pixel hears less noise while speech stays clear. Report the device, build, call type and result separately from menu visibility.

No per-device edits are needed. To omit a collection, set its flag before inheriting the RR common configuration. Both default to enabled for eligible Pixels.

```makefile
TARGET_ENABLE_RR_PIXEL_AUDIO := false
TARGET_ENABLE_RR_PIXEL_HAPTICS := false
```

### What the build installs

- Audio goes to `/product/media/audio/{alarms,notifications,ringtones}`.
- Haptics go to `/product/media/vibration/{notifications,ringtones}`. A product overlay supplies two filename-to-metric-ID arrays. If your tree already defines these arrays, check overlay precedence before shipping. Arrays are replaced as a unit.
- The project leaves UI effects, GMS, setup, charging animation, display presets and vibrator drivers alone. It does not supply a new picker.

### Verification

Run `python3 tests/verify.py` at the root of this repository with Python 3 and GNU Make. It verifies the asset checksums, XML, mappings, build selection and opt-outs using a small Make harness. After building, check the actual output on the device.

```sh
adb shell 'find /product/media/audio -type f -name "RR_*.ogg" | wc -l'
adb shell 'find /product/media/vibration -type f -name "RR_*.xml" | wc -l'
adb shell 'cmd overlay list android | grep com.resurrectedremix.pixel.essentials.vibration'
```

A fully enabled Pixel build should report 45 and 21, with the overlay enabled. Preview a sound and a pattern in the picker before release. When reporting issues, include the device codename, RR build, picker name and the affected file.

## Clear Calling integration credits

- Author — [Austin Young (EliteDarkKaiser)](https://github.com/austineyoung2000)
- Co-author — [James (Jrcable1)](https://github.com/Jrcable1)

[Asset credits and provenance](NOTICE.md) · [SHA-256 checksums](SHA256SUMS)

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
