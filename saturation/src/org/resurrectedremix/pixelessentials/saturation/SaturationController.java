/*
 * SPDX-License-Identifier: Apache-2.0
 */

package org.resurrectedremix.pixelessentials.saturation;

import android.content.Context;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.os.IBinder;
import android.os.Parcel;
import android.os.RemoteException;
import android.os.ServiceManager;
import android.util.Log;

final class SaturationController {
    private static final String TAG = "RRPixelSaturation";
    private static final String PREFS_NAME = "pixel_saturation";
    private static final String KEY_LEVEL = "saturation_level";
    private static final String LEGACY_PACKAGE = "org.evolution.pixelparts";
    private static final String LEGACY_PREFS = "org.evolution.pixelparts_preferences";
    private static final String LEGACY_KEY = "saturation";
    private static final int DEFAULT_LEVEL = 100;
    private static final int MIN_LEVEL = 0;
    private static final int MAX_LEVEL = 200;

    /*
     * RR's SurfaceFlinger saturation-boost transaction. Keep this in sync with
     * the matching Set saturation boost handler in frameworks/native.
     */
    private static final int TRANSACTION_SET_SATURATION = 1022;
    private static final String SURFACE_COMPOSER_DESCRIPTOR = "android.ui.ISurfaceComposer";

    private SaturationController() {}

    static int getLevel(Context context) {
        final SharedPreferences preferences = getPreferences(context);
        if (!preferences.contains(KEY_LEVEL)) {
            // Preserve the existing PixelParts choice on upgrades where it is installed.
            final int legacyLevel = readLegacyLevel(context);
            preferences.edit().putInt(KEY_LEVEL, clamp(legacyLevel)).apply();
        }
        return clamp(preferences.getInt(KEY_LEVEL, DEFAULT_LEVEL));
    }

    static void saveLevel(Context context, int level) {
        getPreferences(context).edit().putInt(KEY_LEVEL, clamp(level)).apply();
    }

    static boolean restore(Context context) {
        return apply(context, getLevel(context));
    }

    static boolean apply(Context context, int level) {
        final IBinder surfaceFlinger = ServiceManager.getService("SurfaceFlinger");
        if (surfaceFlinger == null) {
            Log.e(TAG, "SurfaceFlinger service is unavailable");
            return false;
        }

        final int clampedLevel = clamp(level);
        // Preserve the original neutral point while allowing the full 0-200 range.
        final float saturation = clampedLevel == DEFAULT_LEVEL
                ? 1.001f : clampedLevel / 100.0f;

        final Parcel data = Parcel.obtain();
        try {
            data.writeInterfaceToken(SURFACE_COMPOSER_DESCRIPTOR);
            data.writeFloat(saturation);
            final boolean handled = surfaceFlinger.transact(
                    TRANSACTION_SET_SATURATION, data, null, 0);
            if (!handled) {
                Log.e(TAG, "SurfaceFlinger does not handle saturation transaction "
                        + TRANSACTION_SET_SATURATION);
            }
            return handled;
        } catch (RemoteException e) {
            Log.e(TAG, "Unable to apply display saturation", e);
            return false;
        } finally {
            data.recycle();
        }
    }

    private static int readLegacyLevel(Context context) {
        try {
            final Context legacyContext = context
                    .createPackageContext(LEGACY_PACKAGE, 0)
                    .createDeviceProtectedStorageContext();
            final SharedPreferences legacyPreferences = legacyContext.getSharedPreferences(
                    LEGACY_PREFS, Context.MODE_PRIVATE);
            return legacyPreferences.getInt(LEGACY_KEY, DEFAULT_LEVEL);
        } catch (PackageManager.NameNotFoundException e) {
            // PixelParts is no longer installed; use the normal default.
            return DEFAULT_LEVEL;
        }
    }

    private static SharedPreferences getPreferences(Context context) {
        return context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE);
    }

    private static int clamp(int level) {
        return Math.max(MIN_LEVEL, Math.min(MAX_LEVEL, level));
    }
}
