/*
 * SPDX-License-Identifier: Apache-2.0
 */

package org.resurrectedremix.pixelessentials.saturation;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.util.Log;

public final class SaturationBootReceiver extends BroadcastReceiver {
    private static final String TAG = "RRPixelSaturation";

    @Override
    public void onReceive(Context context, Intent intent) {
        if (!Intent.ACTION_LOCKED_BOOT_COMPLETED.equals(intent.getAction())) {
            return;
        }

        if (!SaturationController.restore(context)) {
            Log.e(TAG, "Failed to restore the saved saturation level after boot");
        }
    }
}
