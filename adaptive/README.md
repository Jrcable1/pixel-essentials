# Adaptive Touch on Resurrected Remix 17

The owner can open **Settings → Display → Adaptive Touch** on mustang, blazer and frankel. The switch appears when the signed RR client has sent a context packet to the supported Google input service. Manual screen protector mode is independent.

Use the matching `rr-17.0` branches of Pixel Essentials, Settings and Muzel. The Pixel Essentials product checks and `TARGET_ENABLE_RR_PIXEL_ADAPTIVE` control [Adaptive Sound](ADAPTIVE_SOUND.md), Adaptive Touch and Adaptive Vibration. Only vibration requires a separately staged firmware archive.

The client checks the service version and interface hash before sending orientation, audio mode, adaptive and manual sensitivity, an absent optional IME state and the communication device. The Google service handles touch processing. The adaptive setting defaults to on. The client refreshes after rotation, audio changes, user switches and service restarts.

## Verification

Run `python3 tests/verify.py ../../device/google/muzel` from Pixel Essentials. To check an extracted stock reference, run `python3 tests/adaptive-stock.py /path/to/stock` with vendor and system_ext present.

With auto-rotate enabled, turn Adaptive Touch off, rotate and return to portrait, then repeat with it on. Run `sh vendor/pixel-essentials/tests/adaptive-device.sh` from the Android root with ADB connected. Look for Twoshay receiving OFF and ON, preserving each across rotations with screen protector mode unchanged. Mustang passed this test. Repeat on blazer and frankel. To measure physical sensitivity, compare the same gestures under matched conditions across both states. Receiving a packet establishes communication only.
