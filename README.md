[![Pixel Essentials for Resurrected Remix](art/heartbeat.gif)](art/heartbeat.gif)

# Pixel Essentials

**Pixel Essentials adds 45 sounds and 21 vibration patterns to Resurrected Remix on Google Pixel devices.** Your current ringtone, notification sound and alarm stay selected. You can pick a new one whenever you like.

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

The shared RR build includes both collections automatically for the 38 [listed Pixel codenames](Android.mk). The target must be `rr_<codename>`, the final device must match that codename and the product manufacturer must be Google. These checks control what gets packaged at build time. They do not authenticate hardware after boot.

### Integrate on rr-17.0

If you use the standard ResurrectedRemixOS manifest, the [local manifest](integration/pixel-essentials.xml) selects the [Pixel Essentials vendor branch](https://github.com/austineyoung2000/vendor_rr/tree/rr-17.0-pixel-essentials) and this repository. Start from a clean checkout. If you already override `vendor/rr`, use the manual option below instead.

```sh
mkdir -p .repo/local_manifests
curl -fL https://raw.githubusercontent.com/austineyoung2000/pixel-essentials/rr-17.0/integration/pixel-essentials.xml \
  -o .repo/local_manifests/pixel-essentials.xml
repo sync vendor/rr vendor/pixel-essentials
python3 vendor/pixel-essentials/tests/verify.py
```

For a custom vendor tree, sync this project to `vendor/pixel-essentials` and add one line to `vendor/rr/config/common.mk` after your optional product overrides.

```makefile
$(call inherit-product-if-exists, vendor/pixel-essentials/product.mk)
```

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

[Asset credits and provenance](NOTICE.md) · [SHA-256 checksums](SHA256SUMS)
