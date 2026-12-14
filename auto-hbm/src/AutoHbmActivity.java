/*
 * Copyright (C) 2023-2024 The Evolution X Project
 * SPDX-License-Identifier: Apache-2.0
 * RR adaptation of PixelParts AutoHbmFragment. See NOTICE.md in Pixel Essentials.
 */
package org.resurrectedremix.pixel.autohbm;

import android.app.Activity;
import android.content.pm.PackageManager;
import android.hardware.display.BrightnessInfo;
import android.hardware.display.DisplayManager;
import android.os.Bundle;
import android.os.UserManager;
import android.provider.Settings;
import android.provider.Settings.Secure;
import android.view.Display;
import android.view.WindowInsets;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.SeekBar;
import android.widget.Switch;
import android.widget.TextView;
import android.widget.Toast;

import com.android.internal.util.RrPixelDevice;

/** Foreground controls only. RR's display service owns sensor sampling and brightness. */
public final class AutoHbmActivity extends Activity {
    private static final String ENABLE = "rr_pixel_auto_hbm";
    private static final String LUX = "rr_pixel_hbm_lux";
    private static final String START = "rr_pixel_hbm_start";
    private static final String STOP = "rr_pixel_hbm_stop";
    private TextView status;
    private LinearLayout form;
    private Switch toggle;
    private final Runnable poll = new Runnable() {
        @Override public void run() {
            BrightnessInfo info = supportedDisplay();
            if (info == null) {
                finish();
                return;
            }
            boolean auto = Settings.System.getInt(getContentResolver(),
                    Settings.System.SCREEN_BRIGHTNESS_MODE, 0)
                    == Settings.System.SCREEN_BRIGHTNESS_MODE_AUTOMATIC;
            status.setText(!auto ? R.string.manual
                    : info.highBrightnessMode == BrightnessInfo.HIGH_BRIGHTNESS_MODE_SUNLIGHT
                            ? R.string.sun
                    : info.highBrightnessMode == BrightnessInfo.HIGH_BRIGHTNESS_MODE_HDR
                            ? R.string.hdr : R.string.normal);
            status.postDelayed(this, 1500);
        }
    };

    private BrightnessInfo supportedDisplay() {
        if (!RrPixelDevice.isPixel() || !getPackageManager().hasSystemFeature(
                "org.resurrectedremix.feature.PIXEL_AUTO_HBM")
                || !getPackageManager().hasSystemFeature(PackageManager.FEATURE_SENSOR_LIGHT)
                || getSystemService(UserManager.class).hasUserRestriction(
                        UserManager.DISALLOW_CONFIG_BRIGHTNESS)) return null;
        try {
            Display display = getSystemService(DisplayManager.class).getDisplay(Display.DEFAULT_DISPLAY);
            BrightnessInfo info = display == null ? null : display.getBrightnessInfo();
            return info != null && info.highBrightnessTransitionPoint > 0
                    && info.highBrightnessTransitionPoint < 1 ? info : null;
        } catch (RuntimeException unavailable) {
            return null;
        }
    }

    @Override protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        if (supportedDisplay() == null) {
            finish();
            return;
        }
        ScrollView scroll = new ScrollView(this);
        form = new LinearLayout(this);
        form.setOrientation(LinearLayout.VERTICAL);
        int pad = Math.round(20 * getResources().getDisplayMetrics().density);
        form.setPadding(pad, pad, pad, pad);
        scroll.addView(form);
        scroll.setOnApplyWindowInsetsListener((v, insets) -> {
            var edges = insets.getInsets(WindowInsets.Type.systemBars()
                    | WindowInsets.Type.displayCutout());
            v.setPadding(edges.left, edges.top, edges.right, edges.bottom);
            return insets;
        });
        setContentView(scroll);
        if (getActionBar() != null) getActionBar().setDisplayHomeAsUpEnabled(true);
        else label(R.string.title).setTextSize(26);
        toggle = new Switch(this);
        toggle.setText(R.string.custom);
        toggle.setTextSize(18);
        toggle.setMinHeight(pad * 3);
        toggle.setChecked(Secure.getInt(getContentResolver(), ENABLE, 0) == 1);
        toggle.setOnClickListener(v -> {
            if (!write(ENABLE, toggle.isChecked() ? 1 : 0)) toggle.toggle();
        });
        form.addView(toggle);
        label(R.string.about);
        status = label(R.string.normal);
        slider(LUX, R.string.lux, 2000, 60000, 1000, 20000);
        slider(START, R.string.start, 0, 10, 1, 0);
        slider(STOP, R.string.stop, 0, 10, 1, 1);
        label(R.string.floor);
        Button reset = new Button(this);
        reset.setText(R.string.reset);
        reset.setOnClickListener(v -> {
            if (write(ENABLE, 0)) {
                write(LUX, 20000);
                write(START, 0);
                write(STOP, 1);
                recreate();
            }
        });
        form.addView(reset);
    }

    private TextView label(int text) {
        TextView view = new TextView(this);
        view.setText(text);
        view.setTextSize(16);
        view.setPaddingRelative(0, form.getPaddingTop(), 0, form.getPaddingTop() / 2);
        form.addView(view);
        return view;
    }

    private void slider(String key, int title, int min, int max, int step, int def) {
        TextView caption = label(title);
        SeekBar slider = new SeekBar(this);
        slider.setMax((max - min) / step);
        slider.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            private boolean dragging;
            @Override public void onProgressChanged(SeekBar bar, int level, boolean user) {
                int value = min + step * level;
                String text = getString(title, value);
                caption.setText(text);
                bar.setContentDescription(text);
                if (user && !dragging && !write(key, value)) {
                    bar.setProgress((Secure.getInt(getContentResolver(), key, def) - min) / step);
                }
            }
            @Override public void onStartTrackingTouch(SeekBar bar) { dragging = true; }
            @Override public void onStopTrackingTouch(SeekBar bar) {
                dragging = false;
                onProgressChanged(bar, bar.getProgress(), true);
            }
        });
        slider.setProgress((Secure.getInt(getContentResolver(), key, def) - min) / step);
        caption.setText(getString(title, min + step * slider.getProgress()));
        slider.setContentDescription(caption.getText());
        form.addView(slider);
    }

    private boolean write(String key, int value) {
        if (supportedDisplay() != null && Secure.putInt(getContentResolver(), key, value)) return true;
        Toast.makeText(this, R.string.failed, Toast.LENGTH_SHORT).show();
        return false;
    }

    @Override public boolean onNavigateUp() { finish(); return true; }
    @Override protected void onResume() {
        super.onResume();
        if (status != null) poll.run();
    }
    @Override protected void onPause() {
        if (status != null) status.removeCallbacks(poll);
        super.onPause();
    }
}
