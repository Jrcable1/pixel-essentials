# Adaptive Touch on Resurrected Remix 17

The owner can open **Settings → Display → Adaptive Touch** on mustang, blazer and frankel. The switch appears when the signed RR client has sent a context packet to the supported Google input service. Manual screen protector mode is independent.

The Pixel Essentials product checks and `TARGET_ENABLE_RR_PIXEL_ADAPTIVE` control [Adaptive Sound](ADAPTIVE_SOUND.md), Adaptive Touch and Adaptive Vibration. Only vibration requires a separately staged firmware archive.

The client checks the service version and interface hash before sending orientation, audio mode, adaptive and manual sensitivity, an absent optional IME state and the communication device. The Google service handles touch processing. The adaptive setting defaults to on. The client refreshes after rotation, audio changes, user switches and service restarts.

## Verification

Run `python3 tests/verify.py ../../device/google/muzel` from Pixel Essentials. To check an extracted stock reference, run `python3 tests/adaptive-stock.py /path/to/stock` with vendor and system_ext present.

With auto-rotate enabled, turn Adaptive Touch off, rotate and return to portrait, then repeat with it on. Run `sh vendor/pixel-essentials/tests/adaptive-device.sh` from the Android root with ADB connected. Look for Twoshay receiving OFF and ON, preserving each across rotations with screen protector mode unchanged. Mustang passed this test. Repeat on blazer and frankel. To measure physical sensitivity, compare the same gestures under matched conditions across both states. Receiving a packet establishes communication only.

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
