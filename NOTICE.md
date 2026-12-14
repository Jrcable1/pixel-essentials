# Asset sources

The 45 audio recordings and 21 vibration definitions are unmodified assets from [Pixel Style at 83b45b0fe3](https://github.com/RisingOS-Revived/android_vendor_pixel-style/tree/83b45b0fe3993b0737c6d6bf0d62730d200d7db6). The vibration metric IDs follow [the original mapping](https://github.com/RisingOS-Revived/android_vendor_pixel-style/blob/83b45b0fe3993b0737c6d6bf0d62730d200d7db6/rro_overlays/Pixelframework-res/res/values/arrays.xml). See [checksums](SHA256SUMS) for the imported files.

The original assets remain subject to their respective owners' terms. The SPDX headers on build files apply only to those files. The Resurrected Remix emblem is based on the [project artwork](https://github.com/ResurrectedRemixOS/manifest/blob/rr-17.0/Manifests_Banner.png).

## Auto HBM

The sunlight controls and timing policy adapt [Evolution X PixelParts, revision 5af9b6a](https://github.com/Evolution-X-Devices/packages_apps_PixelParts/tree/5af9b6a3a682db8a99daca833c8b05e536fb597d/src/org/evolution/pixelparts/autohbm). Copyright (C) 2023-2024 The Evolution X Project. PixelParts credits Hikari no Tenshi and maxwen for the original AutoHBMService. See the [Apache 2.0 license](auto-hbm/LICENSE). RR uses its display controller in place of direct backlight writes.
