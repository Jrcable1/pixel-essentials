# Auto HBM test

Use Pixel Essentials `test-branch` with Settings and frameworks/base on `rr-17.0-test` and RR Pixel sources enabled. Build and flash the complete ROM. The controls now live in RR Settings. The old standalone RRPixelAutoHbm APK is no longer packaged. No LiveDisplay dependency or additional device flag is required on eligible Pixel builds. Set `TARGET_ENABLE_RR_PIXEL_AUTO_HBM := false` before inheriting the product to omit the marker.

The [PixelParts adaptation](../NOTICE.md#auto-hbm) uses RR’s filtered ambient light and existing sunlight controller. It does not write sysfs, force manual brightness, add a light sensor listener or change the panel's brightness curve. RR owns screen and lock state, power saving, HDR, thermal caps and the time budget. Unlike the standalone service, there is no separate keyguard rule. The custom policy can delay or restrict normal sunlight eligibility. It cannot raise the panel maximum or lower its minimum lux requirement.

## On the phone

1. In Settings → Display, check for **Auto HBM** immediately after Brightness level. The switch defaults off. An absent row can indicate missing Pixel sources, marker, light sensor, restricted brightness settings or no RR-managed HBM transition between 0 and 1.
2. Enable Adaptive brightness. Tap the Auto HBM label and cover then uncover the light sensor. Verify the live lux value and progress against the threshold even with the switch off. The raw sensor reading may differ from filtered display lux. Change the threshold and check that the meter updates immediately. Leave the page and verify the Settings listener is released. Use the RR sliders to set the lux threshold (2,000–60,000, default 20,000) and activation/release delays (0–10 seconds, defaults 0/1). Select a threshold above the reported floor and reachable outdoors. Try a 3-second activation delay. Enable Auto HBM.
3. Keep the phone unlocked, avoid HDR playback and run the following in Termux. Follow the three prompts. The command samples for around 36 seconds and terminates within 60 seconds.

```sh
curl -fsSL https://raw.githubusercontent.com/austineyoung2000/pixel-essentials/test-branch/auto-hbm/test-device.sh -o ~/auto-hbm.sh &&
su -c 'timeout -s KILL 60 sh -s' < ~/auto-hbm.sh | tee ~/auto-hbm.txt
```

4. Look for enabled=true, auto=true and fresh=true. Above the configured threshold and at or above the floor, deadlineUptime marks the pending transition in uptime milliseconds. A value of -1 means no timer. Returning below the panel floor ends eligibility immediately. Release delay applies only between the floor and the configured threshold.
5. Check **mode=sunlight** (case insensitive) together with **brightness greater than transition** for framework evidence of boost. Eligibility alone does not prove higher output. If brightness stays low, inspect thermal and time limits with `dumpsys display`. A physical luminance measurement requires a meter.
6. Repeat with the switch off. Expect RR's original threshold and no custom delays. Disable Adaptive brightness during a pending timer and verify it cancels. Check reboot, user switches, restricted users and an opted-out build. Reset to defaults also turns the customization off.

## Host checks from the ROM root

```sh
python3 vendor/pixel-essentials/tests/verify.py
outdir=$(mktemp -d)
javac -d "$outdir" frameworks/base/services/core/java/com/android/server/display/PixelAutoHbmPolicy.java vendor/pixel-essentials/tests/PixelAutoHbmTest.java &&
java -ea -cp "$outdir" com.android.server.display.PixelAutoHbmTest
```

These tests cover product selection and the timing policy. Device results are pending.
