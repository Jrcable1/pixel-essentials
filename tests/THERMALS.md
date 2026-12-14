# Pixel thermals

Build Settings and frameworks/base from Austin's `rr-17.0-test` branches,
with Pixel Essentials on `test-branch`. The existing RR Pixel source selection,
product and manufacturer checks apply. Set `TARGET_ENABLE_RR_PIXEL_THERMALS := false`
to omit the feature. A non-Pixel build uses the original RR controller.
The Battery dashboard remains universal.

In Remixer → Gaming → Game profiles, choose **Game profile provider**.
RR is the default. The inactive provider's default control is disabled. The
thermal status row shows Android severity while the page is open.

Both providers use the same saved Game Space choices. Specific games take
precedence over the selected default. The Game Space picker keeps its original
labels. With Pixel thermals selected, they have these effects.

| Game Space choice | Pixel behavior |
| --- | --- |
| Default | Use Pixel default profile (initially Adaptive) |
| Eco | Eco throughout the session |
| Balance | Cool starts at Balance and moves to Eco at light heat |
| Rise | Adaptive starts at Rise, uses Balance at moderate heat and Eco at severe heat |
| Overdrive | Supported devices start in Overdrive with the same thermal steps as Adaptive |

When thermal monitoring cannot start, Adaptive, Cool and Overdrive use Balance.
The original Overdrive guard stays in place. RR profile signals and Android
game interventions follow the active session. The previously saved Android
mode is used again on exit. Vendor support and game intervention availability
determine the effect on performance. These are RR policies for Pixels, not
Google thermal presets. They never raise temperature limits.

## Device checks

1. Check for `/product/etc/permissions/rr-pixel-thermals.xml` and the Pixel thermals
   row on a supported Pixel. Check absence on a non-Pixel and on an opted-out build.
2. Set an eligible Game Space game to Default. Check `getprop sys.rr.game_profile`
   from ADB while the game is foreground. At normal severity expect rise for
   Adaptive, balance for Cool and eco for Eco. Set an explicit Rise selection
   with a Pixel Eco default and expect rise at normal severity. Check the
   profile returns to none after exit and RR defaults return when reselected.
3. For dashboard diagnostics run `su -c 'sh -s' < rr-graphs.sh` from Termux.
   Follow the timed prompts, keeping the screen awake. No split screen is needed.
   Logging is enabled temporarily. This counts posted dashboard updates and
   committed SQLite frames. It does not measure GPU frames or power draw.
   A history count of zero can occur after a full charge. Reopen the Battery page
   on 1h after ordinary unplugged use and compare the Battery temperature trace.
   CPU/GPU history covers foreground visits only.
