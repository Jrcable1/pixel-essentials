# Advanced network settings

Open **Settings → Network & internet → SIMs → [active SIM] → Advanced network settings**. The page requires an administrator with permission to configure mobile networks. The Pixel Tablet is excluded.

Use the [development manifest](integration/pixel-essentials.xml) for all four projects. The vendor/rr test branch selects Pixel sources in Soong. Pixel Essentials installs `rr-pixel-network.xml` on eligible phones. Set `TARGET_ENABLE_RR_PIXEL_NETWORK := false` before inheriting the common product to omit the marker. Settings also checks the manufacturer, device codename, radio feature, subscription and slot. Smart 5G and status bar indicators have separate gates.

## Readouts

- Connected cellular network uses registered WWAN packet service. NR is shown as 5G SA. LTE with an active NR secondary connection is 5G NSA. LTE with reported aggregation is 4G+. Wi-Fi and the status bar badge do not determine this readout.
- Tap IMS registration to refresh the listeners. Voice, video and SMS reflect reported IMS capabilities. Carrier switches alone cannot establish registration.
- 5G NR carrier policy shows Android’s allowed SA and NSA modes on supported phone families. The modem can ignore this policy. Selecting SA does not prove the device attached to a standalone network.

## Temporary tests

On debuggable builds, including userdebug, tap the NR policy row or a carrier switch and confirm the test. The switches cover VoLTE, Enhanced 4G visibility, editability and default, Wi-Fi calling availability, preferences, roaming and Wi-Fi only, video calling, VoNR availability and visibility, LTE+ and 4G labeling. The device-wide RR LTE+ indicator can take precedence. Turn it off when comparing carrier labels.

Settings sends only the selected key to the temporary CarrierConfig override API and reads back the effective configuration. A change can interrupt calls and data. Test on an idle phone with another way to call. The carrier still controls provisioning. This page leaves the preferred network type, Smart 5G, persistent overrides and installed dialer alone.

**Clear temporary overrides** clears every temporary override on the current phone slot, including those from other test tools. Clear before swapping SIMs or switching eSIM profiles. Restarting the phone service or rebooting also discards temporary values. Record the original values before testing. Android does not expose an inventory of other tools’ temporary overrides to this screen.

## Source comparison

[Pixel 5G at a982f07](https://github.com/saeeddev94/pixel-5g/tree/a982f070c968fa825f16d945af9907db9aecd82a/app/src/main/java/io/github/saeeddev94/pixelnr) edits cached phone service XML in CarrierConfig.kt and uses root to access the modem router in Modem.kt. HomeViewModel.kt selects a slot-specific NV key and a shared manual-mode flag. RR uses platform callbacks and CarrierConfigManager instead. It does not read SIM serial numbers, change SELinux policy or write modem NV. A true modem lock needs a supported vendor interface and per-device validation.

## Validation

From the RR source root run the following checks.

```sh
python3 vendor/pixel-essentials/tests/verify.py
python3 vendor/pixel-essentials/tests/network.py packages/apps/Settings frameworks/base
python3 vendor/rr/tools/test_pixel_sources.py
```

Build and device verification is pending. Test both a Pixel userdebug build and a non-Pixel build with the flag enabled.

1. Confirm that the page is absent on a non-Pixel, a Pixel with the marker omitted and a restricted user. On a Pixel user build confirm that policy is read-only.
2. Record cellular and IMS status for each active SIM separately. Check airplane mode, recovery, page reopen and SIM removal. Tap IMS registration to reconnect after a phone service restart.
3. Cancel a change and verify the original value. Test one label at a time with the RR LTE+ override off. Compare both SIMs. Clear temporary overrides and compare with the baseline.
4. On a spare test line, compare the requested NR policy with actual WWAN registration, then restore the baseline. Check IMS capability updates separately from carrier availability. Verify normal incoming and outgoing calls and data after restoring service.
