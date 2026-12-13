# Pixel 8 family on RR 17

## What was checked

The reference trees are [Shusky d6963ff](https://github.com/Jrcable1/android_device_google_shusky/tree/d6963ffa39b58baffbf2f5cbcdcb94ba49b80e54), [Zuma fa839a7](https://github.com/Jrcable1/android_device_google_zuma/tree/fa839a76cd2a8890a8cd8a1ca3c34f4fbfecb1f5) and [Akita a44e989](https://github.com/Jrcable1/android_device_google_akita/tree/a44e9899f23dcf649dee6ca965b1ca3e48640cce). Their RR product files are on `seventeen`. Keep these device branches separate from the [RR test manifest](../integration/pixel-essentials.xml).

The source and firmware tests used Google CP3A.261005.005. Husky reports build 16271449. The test downloaded selected factory image ranges and checked the extracted partition ZIP entry CRCs. No Google binaries are in this repository.

| Test | Result |
| --- | --- |
| Pixel 8, Pro and 8a RR product inputs | All three select the translation overlay, adaptive marker, touch client, Smart 5G, indicators and Battery Share marker. With staging they also select the haptics app, runtime and shared policy. |
| Live Translate on Husky | Stock Android System Intelligence (Pixel2023), Private Compute Services, both Settings actions, service declarations and permission entries passed. Compiled Zuma and RR overlays with the extracted Google apps in a test product directory. Both service names matched stock. |
| Adaptive Sound on Husky | The stock AiAi APK contains the settings, calibration and audio effect symbols. Zuma enables adaptive audio. |
| Adaptive Touch on Husky | Verified the stock vendor fingerprint, V8 interface and hash, Twoshay startup, adaptive sensitivity symbol and SystemUI context references. |
| Adaptive Vibration | All three Pixel 8 models have separate APK pins. Verified their shared DEX hash, controller symbols and VICE ID. Husky vendor contains vice.so and its nanoapp header. |
| Battery Share | Both Shiba and Husky explicitly include the PowerShare makefile. Akita lacks that include. The switch requires a readable service. |

These are host checks. The product fixture does not include a complete RR build, local GMS or every vendor overlay. Hardware behavior remains unverified. Stock also declares AiAi content capture. This test leaves the ROM's existing content capture policy unchanged.

## Reproduce on a build host

Select the RR product in the initialized build shell. From the ROM root, stage only that device's archive before building.

```sh
pe=vendor/pixel-essentials
device="$(get_build_var TARGET_DEVICE)"
python3 "$pe/haptics/check-build.py" "$device" --ensure &&
python3 "$pe/tests/haptics.py" "$device" &&
python3 "$pe/tests/pixel8.py" device/google "$device" &&
python3 "$pe/tests/verify.py"
```

After a successful build, check the actual package.

```sh
out="$(get_build_var PRODUCT_OUT)"
python3 "$pe/haptics/check-build.py" "$device" --product-out "$out"
python3 "$pe/tests/translate-build.py" "$out/obj/PACKAGING/target_files_intermediates/$(get_build_var TARGET_PRODUCT)-target_files/PRODUCT"
```

## Device acceptance

Run `tests/translate-device.sh` and `tests/adaptive-device.sh` from Pixel Essentials over ADB. Record the fingerprint, package versions and observed results. Verify an incoming foreign-language chat and translated speech captions with subtitles disabled. Compare Adaptive Sound calibration, OFF and ON touch packets and changing alert scales in a pocket and on a table. Verify Smart 5G restores the preferred mode and that the status bar follows real service state. On Husky check actual Qi charging, cutoff and Battery Saver behavior. Keep logs free of private messages and subscriber identifiers.
