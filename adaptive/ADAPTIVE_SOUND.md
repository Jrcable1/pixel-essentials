# Adaptive Sound on Resurrected Remix 17

**Mustang passed the live calibration test.** Google Android System Intelligence (AiAi) enabled the audio effect, sampled microphone and playback levels, and updated equalizer gains while music played through the built-in speakers. The same integration targets blazer and frankel. Both still need hardware tests.

## Evidence from Mustang

The test ran on a Pixel 10 Pro XL (mustang) using the RR Android 17 adaptive test build. The captured device log shows December 12, 22:16 local time. The run did not record the exact ROM fingerprint or the installed AiAi version. The factory APK identified below is a separate reference.

The tester started with Adaptive Sound off, played music on the built-in speakers, enabled the feature, and raised media volume twice. The same background service record appeared before and after the switch. Its presence alone cannot distinguish the two states.

| Device time | Observation from the AiAiAdaptiveAudio log |
| --- | --- |
| 22:16:09.062 | The earlier calibration stopped with convergence 0.659. The recorder stopped and the state returned to WAITING_FOR_CALIBRATION. |
| 22:16:17.509–.511 | Volume reached 0.56. The prior status reported currentCalibrationIsUpToDate=true and didCalibrationConverge=true. Silence detection started. |
| 22:16:17.531–.635 | AiAi reported “audio effect enabled”, started calibration, opened audio source 6 at 48,000 Hz and transitioned from DETECTING_SILENCE to CALIBRATING. |
| 22:16:18.383 | Volume reached 0.60. The service reported an existing calibration in progress. |
| 22:16:22.786 | The accelerometer requested calibration while one was already running. |
| 22:16:25.204 | Microphone and playback averages and the EQ vector were still updating when capture ended. |

Selected EQ values from the same run, indexed from one in the order logged. The log did not identify the center frequencies.

| Local time | Band 1 | Band 3 | Band 8 |
| --- | ---: | ---: | ---: |
| 22:16:17.618 | -1.066 | -0.463 | 1.283 |
| 22:16:19.159 | -0.733 | -0.016 | 1.046 |
| 22:16:21.190 | 0.130 | 0.455 | 0.852 |
| 22:16:25.204 | 0.658 | 0.433 | 0.643 |

All six permissions checked by the reference initializer were granted. AudioFlinger listed Visualizer and DynamicsProcessing after enablement. Those descriptors describe effect capabilities. The stronger evidence is the AiAi enable event followed by paired microphone/playback measurements and changing EQ values.

The final cycle was still in progress. The capture does not establish final convergence for that cycle, a measured acoustic improvement, or parity with stock. Preserve the full timestamps in future A/B runs to distinguish each toggle from a volume trigger.

## How RR connects to Google

- [Pixel Essentials build selection](../Android.mk) checks [the shared Pixel gate](../pixel-gate.mk), the three Muzel codenames and `TARGET_ENABLE_RR_PIXEL_ADAPTIVE`. Each [Muzel product](https://github.com/austineyoung2000/android_device_google_muzel/tree/rr-17.0) already includes the presigned AiAi APK. Sound needs no separately staged vibration archive.
- [SoundSettings](https://github.com/austineyoung2000/packages_apps_Settings/blob/rr-17.0/src/com/android/settings/notification/SoundSettings.java) checks Google's injected tile when building the dashboard. [PixelAdaptive](https://github.com/austineyoung2000/packages_apps_Settings/blob/rr-17.0/src/com/android/settings/PixelAdaptive.java) requires the Pixel Essentials marker `org.resurrectedremix.feature.PIXEL_ADAPTIVE` for both entry paths. It keeps the original Google tile when present. On refresh and resume it can supply a fallback only for an available, exported system activity that Settings can open.
- AiAi owns the switch, playback monitoring, calibration, and equalizer. RR does not force an app component on, write Google's preferences, grant extra permissions, or add a second audio processor.

## Reference for the next firmware release

The inspected factory image was Mustang CP2A.260805.005. The Muzel device lists subsequently targeted CP3A.261005.005. A Play update can replace the factory version on a running phone.

| Reference | Value |
| --- | --- |
| Factory path | `product/priv-app/DevicePersonalizationAiAiPrebuiltPixel2025/DevicePersonalizationAiAiPrebuiltPixel2025.apk` |
| Package and version | `com.google.android.as` · `C.0.playstore.pixel10.881198773` · code `16818960` |
| SHA-256 | `5814823001f48806eb59d6ab70f1c03caa59ff72e5b115e66853f95e28d9c2a7` |
| Settings activity | `com.google.android.apps.miphone.aiai.adaptiveaudio.settings.ui.AdaptiveAudioSettingsActivity` |
| Service | `com.google.android.apps.miphone.aiai.adaptiveaudio.service.AdaptiveAudioBackgroundService` |
| Dashboard | Action `com.android.settings.action.IA_SETTINGS`, category `com.android.settings.category.ia.sound`, group `audio_category`, order `-107` |
| Summary URI | `content://com.google.android.apps.miphone.aiai.adaptiveaudio.settings.impl.SettingsSummaryContentProvider/getSummary` |
| Strings to trace | `AdaptiveAudio__enable_adaptive_audio`, `adaptive_audio_enabled_key`, `updateAdaptiveAudioRunningState`, `GlobalEqualizerAudioEffect`, `CalibratorImpl` |

The reference manifest declares the activity exported and initially disabled. The background service is private. Check the live activity resolution after setup. A missing DeviceConfig override alone does not determine whether the feature is available.

### Compare a new release

Run these commands from Pixel Essentials. Set APK to the extracted AiAi base APK. Use the Android SDK tools for manifest and signing information. Use the optional JADX command to inspect an authorized local copy. Keep binaries and decompiled output outside the source tree.

```sh
APK=/path/to/DevicePersonalizationAiAiPrebuiltPixel2025.apk
python3 tests/adaptive-sound.py "$APK"
apkanalyzer manifest print "$APK" | grep -i -A 20 'AdaptiveAudioSettingsActivity\|AdaptiveAudioBackgroundService'
apksigner verify --print-certs "$APK"
WORK=$(mktemp -d)
jadx -d "$WORK" "$APK"
rg -n 'adaptive_audio_enabled_key|updateAdaptiveAudioRunningState|Starting calibration, EQ|GlobalEqualizerAudioEffect|CalibratorImpl' "$WORK/sources"
```

1. Run [the symbol checker](../tests/adaptive-sound.py) with `--reference` only on the exact August reference. For a new APK it prints the new hash and the DEX files containing each symbol. A missing string may reflect renaming, optimization, or a split. Inspect those changes before editing RR.
2. Compare the manifest activity, export state, permission, dashboard metadata and component name with the installed version. Trace the initializer permission checks and the user setting through the service's running-state decision. Follow the speaker playback listener, recorder, calibration state transitions and DynamicsProcessing setup. Search stable strings when class names have been obfuscated.
3. If the component moved, update both Settings entry paths and the diagnostics. If the APK moved, update the three device blob lists and their build checks. Preserve the Google signature and the Pixel gate. Verify the original entry and fallback never appear together.
4. Record the new fingerprint, device, installed version, APK hashes, RR commits and test results alongside this baseline. Include failures and the last state observed. Do not replace the reference hash merely to make a changed APK pass.

## Repeat the hardware test

From the Android root with one device connected, record the installed build and app identity. Hash every installed APK if the package uses splits.

```sh
adb shell getprop ro.build.fingerprint
adb shell dumpsys package com.google.android.as | grep -E 'versionCode=|versionName='
adb shell 'pm path com.google.android.as | sed "s/^package://" | while read -r apk; do sha256sum "$apk"; done'
python3 vendor/pixel-essentials/tests/verify.py device/google/muzel
sh vendor/pixel-essentials/tests/adaptive-device.sh
```

Check the grants for `CAPTURE_MEDIA_OUTPUT`, `MODIFY_AUDIO_ROUTING`, `CAPTURE_AUDIO_OUTPUT`, `MODIFY_AUDIO_SETTINGS`, `RECORD_AUDIO` and `WRITE_SECURE_SETTINGS`. All six are Android permissions. Check for exactly one entry under **Settings → Sound & vibration**. On an unsupported product or with the marker absent, verify that neither the injected Adaptive Sound tile nor the RR fallback appears.

Disconnect external audio devices. Play the same track through the phone speakers at a comfortable midrange volume. Keep position and volume fixed for the off/on comparison. In Termux with root, run this once with the switch off, then once with it on. Keep music playing. The command samples for 20 seconds and stops automatically.

```sh
su -c 'timeout -s KILL 35 sh -s' <<'EOF' | tee "$HOME/adaptive-sound-$(date +%s).txt"
start=$(date "+%m-%d %H:%M:%S.000")
echo "Keep speaker playback running for 20 seconds"
sleep 20
dumpsys activity services com.google.android.as | grep "ServiceRecord.*AdaptiveAudioBackgroundService"
dumpsys media.audio_flinger | grep -iE "name: (Visualizer|Dynamics ?Processing)" | head -10
logcat -d -b main -T "$start" -s AiAiAdaptiveAudio:I | grep -Ei "shouldRun|calibrat|audio effect|EQ:|Mic avg:|Pb avg:|permissions missing"
EOF
```

For a third run, leave the switch on and raise media volume by two comfortable steps during the capture. A fresh calibration may be deferred for silence, playback routing, or a recent valid calibration. Compare timestamped traces and look for effect enablement, activity in both recorder streams, and changing EQ. If logs are sparse, check the installed version, permissions, route and component state before changing code. Service presence alone cannot prove calibration. Measure the physical speaker response separately for acoustic comparisons.
