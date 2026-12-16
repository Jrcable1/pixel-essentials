/*
 * SPDX-License-Identifier: Apache-2.0
 */

package org.resurrectedremix.pixelessentials.saturation;

import android.app.Activity;
import android.os.Bundle;
import android.util.Log;
import android.view.MenuItem;
import android.view.View;
import android.widget.Button;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.SeekBar;
import android.widget.TextView;

import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public final class SaturationActivity extends Activity {
    private static final String TAG = "RRPixelSaturation";
    private static final int DEFAULT_LEVEL = 100;
    private static final int MIN_LEVEL = 0;
    private static final int MAX_LEVEL = 200;
    private static final int[] PREVIEW_IMAGES = {
            R.drawable.saturation_preview1,
            R.drawable.saturation_preview2,
            R.drawable.saturation_preview3
    };

    private final ExecutorService mSaturationExecutor =
            Executors.newSingleThreadExecutor();
    private SeekBar mSaturationSlider;
    private TextView mValue;
    private TextView mStatus;
    private ImageView mPreview;
    private TextView[] mPreviewDots;
    private int mPreviewIndex;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        if (getActionBar() != null) {
            getActionBar().setTitle(R.string.saturation_title);
            getActionBar().setDisplayHomeAsUpEnabled(true);
        }

        int currentLevel = DEFAULT_LEVEL;
        boolean loaded = true;
        try {
            currentLevel = Math.max(MIN_LEVEL, Math.min(MAX_LEVEL,
                    SaturationController.getLevel(this)));
        } catch (RuntimeException e) {
            loaded = false;
            Log.e(TAG, "Unable to read the saved saturation level", e);
        }

        final int padding = dp(24);
        final ScrollView scrollView = new ScrollView(this);
        scrollView.setFillViewport(true);

        final LinearLayout content = new LinearLayout(this);
        content.setOrientation(LinearLayout.VERTICAL);
        content.setPadding(padding, dp(16), padding, dp(24));
        scrollView.addView(content, new ScrollView.LayoutParams(
                ScrollView.LayoutParams.MATCH_PARENT,
                ScrollView.LayoutParams.WRAP_CONTENT));

        final TextView summary = new TextView(this);
        summary.setText(R.string.saturation_summary);
        summary.setTextSize(16);
        addSpacedView(content, summary, 0);

        buildPreview(content);

        mValue = new TextView(this);
        mValue.setTextSize(28);
        mValue.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
        addSpacedView(content, mValue, dp(18));

        mSaturationSlider = new SeekBar(this);
        mSaturationSlider.setMax(MAX_LEVEL);
        mSaturationSlider.setProgress(currentLevel);
        mSaturationSlider.setMinimumHeight(dp(56));
        mSaturationSlider.setPadding(dp(4), dp(12), dp(4), dp(12));
        mSaturationSlider.setContentDescription(getString(R.string.saturation_title));
        addSpacedView(content, mSaturationSlider, dp(4));

        buildSliderButtons(content);

        final TextView range = new TextView(this);
        range.setText(R.string.saturation_range);
        range.setTextSize(14);
        addSpacedView(content, range, dp(12));

        final TextView footer = new TextView(this);
        footer.setText(R.string.saturation_footer);
        footer.setTextSize(14);
        addSpacedView(content, footer, dp(24));

        mStatus = new TextView(this);
        mStatus.setText(loaded
                ? R.string.saturation_apply_error : R.string.saturation_load_error);
        mStatus.setTextSize(14);
        mStatus.setVisibility(loaded ? View.GONE : View.VISIBLE);
        addSpacedView(content, mStatus, dp(16));

        setContentView(scrollView);
        updateValue(currentLevel);

        mSaturationSlider.setOnSeekBarChangeListener(
                new SeekBar.OnSeekBarChangeListener() {
                    @Override
                    public void onProgressChanged(
                            SeekBar seekBar, int progress, boolean fromUser) {
                        updateValue(progress);
                        if (fromUser) {
                            applySaturationInBackground(progress);
                        }
                    }

                    @Override
                    public void onStartTrackingTouch(SeekBar seekBar) {}

                    @Override
                    public void onStopTrackingTouch(SeekBar seekBar) {
                        saveLevel(seekBar.getProgress());
                    }
                });
    }

    private void buildPreview(LinearLayout parent) {
        mPreview = new ImageView(this);
        mPreview.setScaleType(ImageView.ScaleType.CENTER_CROP);
        mPreview.setAdjustViewBounds(false);
        mPreview.setImageResource(PREVIEW_IMAGES[0]);
        mPreview.setContentDescription(getString(R.string.saturation_preview_description, 1));
        final LinearLayout.LayoutParams imageParams = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, dp(224));
        imageParams.topMargin = dp(18);
        parent.addView(mPreview, imageParams);

        final LinearLayout navigation = new LinearLayout(this);
        navigation.setOrientation(LinearLayout.HORIZONTAL);
        navigation.setGravity(android.view.Gravity.CENTER_VERTICAL
                | android.view.Gravity.CENTER_HORIZONTAL);
        final LinearLayout.LayoutParams navParams = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, dp(48));
        parent.addView(navigation, navParams);

        final Button previous = new Button(this);
        previous.setText("\u2039");
        previous.setTextSize(28);
        previous.setMinWidth(dp(56));
        previous.setOnClickListener(v -> showPreview(mPreviewIndex - 1));
        navigation.addView(previous);

        final LinearLayout dots = new LinearLayout(this);
        dots.setGravity(android.view.Gravity.CENTER);
        navigation.addView(dots, new LinearLayout.LayoutParams(0,
                LinearLayout.LayoutParams.MATCH_PARENT, 1f));

        mPreviewDots = new TextView[PREVIEW_IMAGES.length];
        for (int i = 0; i < mPreviewDots.length; i++) {
            final TextView dot = new TextView(this);
            dot.setText("\u2022");
            dot.setTextSize(28);
            dot.setPadding(dp(5), 0, dp(5), 0);
            final int page = i;
            dot.setOnClickListener(v -> showPreview(page));
            mPreviewDots[i] = dot;
            dots.addView(dot);
        }

        final Button next = new Button(this);
        next.setText("\u203a");
        next.setTextSize(28);
        next.setMinWidth(dp(56));
        next.setOnClickListener(v -> showPreview(mPreviewIndex + 1));
        navigation.addView(next);
        showPreview(0);
    }

    private void showPreview(int index) {
        mPreviewIndex = (index + PREVIEW_IMAGES.length) % PREVIEW_IMAGES.length;
        if (mPreview != null) {
            mPreview.setImageResource(PREVIEW_IMAGES[mPreviewIndex]);
            mPreview.setContentDescription(getString(
                    R.string.saturation_preview_description, mPreviewIndex + 1));
        }
        if (mPreviewDots != null) {
            for (int i = 0; i < mPreviewDots.length; i++) {
                mPreviewDots[i].setAlpha(i == mPreviewIndex ? 1f : 0.35f);
            }
        }
    }

    private void buildSliderButtons(LinearLayout parent) {
        final LinearLayout controls = new LinearLayout(this);
        controls.setOrientation(LinearLayout.HORIZONTAL);
        controls.setGravity(android.view.Gravity.CENTER);
        final LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, dp(52));
        params.topMargin = dp(4);
        parent.addView(controls, params);

        final Button minus = new Button(this);
        minus.setText("\u2212");
        minus.setTextSize(22);
        minus.setOnClickListener(v -> changeLevel(-1));
        controls.addView(minus, new LinearLayout.LayoutParams(0,
                LinearLayout.LayoutParams.MATCH_PARENT, 1f));

        final Button reset = new Button(this);
        reset.setText(R.string.saturation_reset);
        reset.setOnClickListener(v -> setLevel(DEFAULT_LEVEL));
        controls.addView(reset, new LinearLayout.LayoutParams(0,
                LinearLayout.LayoutParams.MATCH_PARENT, 1.4f));

        final Button plus = new Button(this);
        plus.setText("+");
        plus.setTextSize(22);
        plus.setOnClickListener(v -> changeLevel(1));
        controls.addView(plus, new LinearLayout.LayoutParams(0,
                LinearLayout.LayoutParams.MATCH_PARENT, 1f));
    }

    private void changeLevel(int amount) {
        if (mSaturationSlider == null) return;
        setLevel(Math.max(MIN_LEVEL, Math.min(MAX_LEVEL,
                mSaturationSlider.getProgress() + amount)));
    }

    private void setLevel(int level) {
        if (mSaturationSlider == null) return;
        mSaturationSlider.setProgress(level);
        updateValue(level);
        applySaturationInBackground(level);
        saveLevel(level);
    }

    private void saveLevel(int level) {
        try {
            SaturationController.saveLevel(this, level);
        } catch (RuntimeException e) {
            Log.e(TAG, "Unable to save saturation level", e);
        }
    }

    @Override
    public boolean onOptionsItemSelected(MenuItem item) {
        if (item.getItemId() == android.R.id.home) {
            finish();
            return true;
        }
        return super.onOptionsItemSelected(item);
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (mSaturationSlider != null) {
            applySaturationInBackground(mSaturationSlider.getProgress());
        }
    }

    @Override
    protected void onPause() {
        super.onPause();
        if (mSaturationSlider != null) {
            saveLevel(mSaturationSlider.getProgress());
        }
    }

    @Override
    protected void onDestroy() {
        mSaturationExecutor.shutdown();
        super.onDestroy();
    }

    private void applySaturationInBackground(int level) {
        mSaturationExecutor.execute(() -> {
            final boolean success = SaturationController.apply(
                    getApplicationContext(), level);
            runOnUiThread(() -> {
                if (!isFinishing() && !isDestroyed() && mStatus != null) {
                    mStatus.setText(R.string.saturation_apply_error);
                    mStatus.setVisibility(success ? View.GONE : View.VISIBLE);
                }
            });
        });
    }

    private void updateValue(int level) {
        if (mValue != null) {
            mValue.setText(getString(R.string.saturation_value, level));
        }
    }

    private void addSpacedView(LinearLayout parent, View child, int topMargin) {
        final LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT);
        params.topMargin = topMargin;
        parent.addView(child, params);
    }

    private int dp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }
}
