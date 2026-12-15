# Adaptive Touch on Resurrected Remix 17

The owner can open **Settings → Display → Adaptive Touch** on eligible RR Pixels. The switch appears when the signed RR client has sent a context packet to the supported Google input service. Manual screen protector mode is independent.

The Pixel Essentials product checks and `TARGET_ENABLE_RR_PIXEL_ADAPTIVE` control [Adaptive Sound](ADAPTIVE_SOUND.md), Adaptive Touch and Adaptive Vibration. Only vibration requires a separately staged firmware archive.

The client checks the service version and interface hash before sending orientation, audio mode, adaptive and manual sensitivity, an absent optional IME state and the communication device. The Google service handles touch processing. The adaptive setting defaults to on. The client refreshes after rotation, audio changes, user switches and service restarts.

## Verification

Run `python3 tests/verify.py ../../device/google/muzel` from Pixel Essentials. To check an extracted stock reference, run `python3 tests/adaptive-stock.py /path/to/stock` with vendor and system_ext present.

With auto-rotate enabled, turn Adaptive Touch off, rotate and return to portrait, then repeat with it on. Run `sh vendor/pixel-essentials/tests/adaptive-device.sh` from the Android root with ADB connected. Look for Twoshay receiving OFF and ON, preserving each across rotations with screen protector mode unchanged. Mustang passed this test. Repeat on blazer and frankel. To measure physical sensitivity, compare the same gestures under matched conditions across both states. Receiving a packet establishes communication only.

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
