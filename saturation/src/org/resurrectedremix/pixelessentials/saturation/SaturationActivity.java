/*
 * SPDX-License-Identifier: Apache-2.0
 */

package org.resurrectedremix.pixelessentials.saturation;

import android.app.Activity;
import android.os.Bundle;
import android.util.Log;
import android.view.MenuItem;
import android.view.View;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.SeekBar;
import android.widget.TextView;

import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public final class SaturationActivity extends Activity {
    private static final String TAG = "RRPixelSaturation";

    private final ExecutorService mSaturationExecutor =
            Executors.newSingleThreadExecutor();
    private SeekBar mSaturationSlider;
    private TextView mValue;
    private TextView mStatus;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        if (getActionBar() != null) {
            getActionBar().setTitle(R.string.saturation_title);
            getActionBar().setDisplayHomeAsUpEnabled(true);
        }

        int currentLevel = 100;
        boolean loaded = true;
        try {
            currentLevel = SaturationController.getLevel(this);
        } catch (RuntimeException e) {
            // A preference/storage problem must not leave the settings page blank.
            loaded = false;
            Log.e(TAG, "Unable to read the saved saturation level", e);
        }

        final int padding = dp(24);
        final ScrollView scrollView = new ScrollView(this);
        scrollView.setFillViewport(true);

        final LinearLayout content = new LinearLayout(this);
        content.setOrientation(LinearLayout.VERTICAL);
        content.setPadding(padding, dp(20), padding, dp(24));
        scrollView.addView(content, new ScrollView.LayoutParams(
                ScrollView.LayoutParams.MATCH_PARENT,
                ScrollView.LayoutParams.WRAP_CONTENT));

        final TextView summary = new TextView(this);
        summary.setText(R.string.saturation_summary);
        summary.setTextSize(16);
        addSpacedView(content, summary, 0);

        mValue = new TextView(this);
        mValue.setTextSize(24);
        mValue.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
        addSpacedView(content, mValue, dp(28));

        mSaturationSlider = new SeekBar(this);
        mSaturationSlider.setMax(200);
        mSaturationSlider.setProgress(currentLevel);
        mSaturationSlider.setMinimumHeight(dp(48));
        mSaturationSlider.setContentDescription(getString(R.string.saturation_title));
        addSpacedView(content, mSaturationSlider, dp(8));

        final TextView range = new TextView(this);
        range.setText(R.string.saturation_range);
        range.setTextSize(14);
        addSpacedView(content, range, dp(12));

        final TextView footer = new TextView(this);
        footer.setText(R.string.saturation_footer);
        footer.setTextSize(14);
        addSpacedView(content, footer, dp(28));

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
                        SaturationController.saveLevel(
                                SaturationActivity.this, seekBar.getProgress());
                    }
                });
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
            SaturationController.saveLevel(this, mSaturationSlider.getProgress());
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
        mValue.setText(getString(R.string.saturation_value, level));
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
