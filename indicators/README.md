# Pixel status bar indicators

Open **Settings → Network & internet** as an admin. These device-wide preferences start off and do not change the SIM, IMS provisioning, call routing, carrier aggregation or dialer. The [test manifest](../integration/pixel-essentials.xml) selects all three required branches.

| Switch | Settings.Global key | When enabled |
| --- | --- | --- |
| VoLTE | `rr_pixel_show_volte` | An active SIM reports IMS registration on LTE and voice capability. |
| VoWiFi | `rr_pixel_show_vowifi` | An active SIM reports IMS registration on IWLAN and voice capability. |
| LTE+ | `rr_pixel_show_lte_plus` | The existing data badge uses LTE+ for Android LTE_CA or LTE_ADVANCED_PRO display overrides. |

The first two icons show available voice service even between calls. Each appears at most once. Two SIMs can show both. Cross-SIM and 5G voice registration do not count as Wi-Fi or LTE registration. LTE+ follows normal data badge visibility and can disappear while Wi-Fi is the default network. Turning it off restores carrier labeling, which may itself show LTE+.

## Device-tree setup

**No device-tree change is required** for eligible RR Pixel phones, including mustang, blazer, frankel and husky. The [Pixel gate](../pixel-gate.mk) checks the exact RR product, device and Google manufacturer. The Pixel Tablet (tangorpro) is excluded.

| Product makefile | Result on an eligible phone |
| --- | --- |
| Leave the flag unset | Include all three controls. Each starts off. |
| `TARGET_ENABLE_RR_PIXEL_INDICATORS := true` | Same as leaving it unset. |
| `TARGET_ENABLE_RR_PIXEL_INDICATORS := false` | Omit the feature marker and hide all three controls. |

To opt out on one product, put the following line in its `rr_<device>.mk` before the existing `$(call inherit-product, vendor/rr/config/common_full_phone.mk)` line. For Mustang this file is `device/google/muzel/rr_mustang.mk`.

```makefile
TARGET_ENABLE_RR_PIXEL_INDICATORS := false
```

After building the selected product, check for the marker from the ROM root.

```sh
ls -l "$(get_build_var PRODUCT_OUT)/product/etc/permissions/rr-pixel-indicators.xml"
```

An enabled build should contain that file. After flashing, the feature check below should return `true`. If it does and the switches are missing, verify the Settings branch, admin user and telephony feature. If the switches appear but the icons do not, verify the SystemUI branch and the network conditions in the table above.

## Verify on a phone

Build with the matching Settings and SystemUI changes. Check the following before and after toggling, without changing carrier settings.

```sh
adb shell pm has-feature org.resurrectedremix.feature.PIXEL_INDICATORS
adb shell 'for k in volte vowifi lte_plus; do echo "$k"; settings get global rr_pixel_show_$k; done'
adb shell dumpsys telephony.registry | grep -iE 'mTelephonyDisplayInfo|mImsRegistration|mImsMmTelCapabilities'
```

1. Verify the switches are off initially. An unset key is equivalent to zero.
2. On provisioned LTE, enable VoLTE. Confirm the icon goes away if voice registration drops or the switch is turned off.
3. Enable VoWiFi and test an actual Wi-Fi calling registration. Connecting to an access point alone should not add an icon.
4. Compare the LTE+ switch on and off on ordinary LTE, LTE carrier aggregation and 5G. Check that there is only one data badge.
5. Test SIM removal, dual SIM, airplane mode, reboot and light and dark status bars. Record the device and carrier. Do not post full telephony dumps with subscriber identifiers.

Host checks cover product selection, separate Java and Kotlin compilation with stand-ins and resource linking. Full builds and on-device results are pending.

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
