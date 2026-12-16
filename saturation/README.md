# Display saturation

Pixel Essentials provides a dedicated **Display → Saturation** page for RR Pixel devices. The page carries over PixelParts' three-image color preview, swipe-free previous/next preview navigation, a 0–200% slider, plus/minus adjustment buttons and a one-tap reset to 100%.

- **0%** — grayscale
- **100%** — neutral/default saturation
- **200%** — maximum saturation boost

The selected level is saved in device-protected preferences, applied immediately while moving the slider, and restored after direct boot. Opening the page reapplies the saved value, including after changing the display color mode. On migration, the controller imports the saved `saturation` value from PixelParts' default preferences when PixelParts is still installed; after import, Pixel Essentials owns the setting.

## Implementation

The app is packaged as `RRPixelSaturation` and discovered by Settings through the `com.android.settings.action.IA_SETTINGS` display category. It does not add a Quick Settings tile and does not modify Settings or frameworks/base.

The preview photographs are carried over from PixelParts' Apache-2.0-licensed source tree. The slider uses the platform SeekBar with explicit increment/decrement and reset controls, avoiding a dependency on SettingsLib or Material Components in this standalone app.

The app uses Android's standard `system_app` SELinux domain through the platform `user=system seinfo=platform` mapping. This preserves the normal application-service access required to attach to Activity Manager. RR's standard app Binder policy also permits calls to Binder services such as SurfaceFlinger; no saturation-specific SELinux domain or policy directory is added.

The 0–200% boost requires RR's existing **SurfaceFlinger saturation transaction 1022** (the `Set saturation boost` handler in `frameworks/native/services/surfaceflinger/SurfaceFlinger.cpp`). The app deliberately uses that transaction rather than `ColorDisplayManager.setSaturationLevel()`, whose framework API is limited to 0–100% and cannot provide the boost range.

## Build

The feature is included by default for eligible RR Pixel products. To omit it:

```make
TARGET_ENABLE_RR_PIXEL_SATURATION := false
```

The flag is a product flag and must be set before inheriting the RR common product.

## Verification

1. Build an eligible Google Pixel product and confirm `RRPixelSaturation.apk` is installed under `/system_ext/priv-app`.
2. Open **Settings → Display → Saturation**.
3. Confirm all three preview images and navigation controls render.
4. Move the slider through 0%, 100% and 200%. Confirm grayscale, neutral and boosted output respectively.
5. Confirm plus/minus adjust the value and Reset returns it to 100%.
6. Upgrade from a build with PixelParts installed and confirm its saved saturation value is imported.
7. Reboot and confirm the selected level is restored before the first unlock.
8. Change the display color mode, reopen the saturation page and confirm the saved level is reapplied.
9. Build with `TARGET_ENABLE_RR_PIXEL_SATURATION := false` and confirm the page is absent.
10. Build a non-Pixel or non-Google product and confirm the app is not included.

## Pixel Essentials build flags

Set product flags before inheriting the RR common product. Set board flags in `BoardConfig.mk`. Use `false` to omit an integration. A build default controls inclusion in the ROM. User preferences can still start off.

| Flag | Location | Default and scope |
| --- | --- | --- |
| `TARGET_ENABLE_RR_PIXEL_AUDIO` | Product | On. Bundled sounds only. |
| `TARGET_ENABLE_RR_PIXEL_HAPTICS` | Product | On. Bundled vibration patterns only. |
| `TARGET_ENABLE_RR_PIXEL_ADAPTIVE` | Product | On. Sound, Touch and Vibration each require their own dependencies. |
| `TARGET_ENABLE_RR_PIXEL_LIVE_TRANSLATE` | Product | On for `shiba`, `husky`, `akita`, `mustang`, `blazer` and `frankel`. Other [eligible Pixel 6 and newer phones](Android.mk) require `true`. |
| `TARGET_ENABLE_RR_PIXEL_THERMALS` | Product | Included on eligible Pixels. Set to `false` to omit. |
| `TARGET_ENABLE_RR_PIXEL_AUTO_HBM` | Product | Included on eligible Pixels. Custom sunlight policy starts off and requires RR-managed HBM. |
| `TARGET_ENABLE_RR_PIXEL_NETWORK` | Product | On for Pixel phones. Temporary carrier policy tests require a debuggable build. |
| `TARGET_ENABLE_RR_PIXEL_SATURATION` | Product | On for eligible RR Pixel products. Set to `false` to omit the Display saturation page. |
| `TARGET_ENABLE_RR_PIXEL_INDICATORS` | Product | On for eligible Pixel phones. |
| `TARGET_SUPPORTS_PIXEL_BATTERY_SHARE` | Board | On for eligible phones outside the Pixel 10 and 11 families. Requires PowerShare. |
| `TARGET_SUPPORTS_PIXEL_SMART_5G` | Board | On for [listed 5G phones](Android.mk). Requires a compatible modem and SIM. |
| `TARGET_SUPPORTS_PIXEL_CLEAR_CALLING` | Board | On for [listed phones](clear-calling.mk) with Google's service. |
