// SPDX-License-Identifier: Apache-2.0
package org.resurrectedremix.pixel.haptics;

import android.app.Application;
import android.content.*;
import android.content.pm.PackageManager;
import android.content.res.AssetManager;
import android.content.res.Resources;
import android.hardware.location.ContextHubManager;
import android.os.*;
import android.provider.Settings;
import android.util.Log;

import dalvik.system.PathClassLoader;

import java.io.FileInputStream;
import java.lang.reflect.Field;
import java.security.MessageDigest;
import java.util.Objects;
import java.util.concurrent.TimeUnit;

public final class PixelHaptics extends Application {
    private static final String TAG = "RRPixelHaptics";
    private static final String PATH = "/system_ext/etc/rr-google-haptics.zip";
    private static final String CONTROL = "android.frameworks.vibrator.IVibratorControlService/default";
    private static final String GOOGLE = "com.google.android.haptics.";
    private static native Object allocateService(Class<?> service);

    private final Handler main = new Handler(Looper.getMainLooper());
    private volatile Object adaptive;
    private volatile IBinder control;
    volatile String state = "waiting for boot";

    @Override public void onCreate() {
        super.onCreate();
        if (UserHandle.myUserId() != 0 || !getPackageManager().hasSystemFeature(
                "org.resurrectedremix.feature.PIXEL_ADAPTIVE")) {
            state = "unsupported";
            return;
        }
        if (SystemProperties.getBoolean("sys.boot_completed", false)) {
            schedule();
        } else {
            registerReceiver(new BroadcastReceiver() {
                @Override public void onReceive(Context context, Intent intent) {
                    unregisterReceiver(this);
                    schedule();
                }
            }, new IntentFilter(Intent.ACTION_BOOT_COMPLETED), RECEIVER_NOT_EXPORTED);
        }
    }

    private void schedule() {
        new Thread(this::prepare, TAG).start();
    }

    private void prepare() {
        try {
            try {
                getPackageManager().getApplicationInfo("com.google.android.pixelsystemservice", 0);
                state = "stock host installed";
                return;
            } catch (PackageManager.NameNotFoundException expected) {
                // Only run when there is no competing stock host.
            }
            SharedPreferences prefs = createDeviceProtectedStorageContext()
                    .getSharedPreferences("startup", MODE_PRIVATE);
            int boot = Settings.Global.getInt(getContentResolver(), Settings.Global.BOOT_COUNT);
            if (prefs.getInt("attempt", -1) == boot) {
                state = "already attempted this boot";
                return;
            }
            state = "checking firmware";
            verify();
            for (int attempt = 0; attempt < 3; attempt++) {
                if (attempt > 0) Thread.sleep(10000);
                state = "waiting for vibrator control";
                if (ServiceManager.checkService(CONTROL) == null) continue;
                state = "waiting for VICE";
                if (!hasVice()) continue;
                // Don't restart a crashing controller in a persistent process.
                if (!prefs.edit().putInt("attempt", boot).commit()) {
                    state = "cannot record startup";
                    return;
                }
                main.post(this::startGoogle);
                return;
            }
            Log.w(TAG, state);
        } catch (Exception | LinkageError e) {
            fail(e);
        }
    }

    private boolean hasVice() throws InterruptedException {
        ContextHubManager hub = getSystemService(ContextHubManager.class);
        if (hub == null || hub.getContextHubs().isEmpty()) return false;
        try {
            var result = hub.queryNanoApps(hub.getContextHubs().get(0))
                    .waitForResponse(5, TimeUnit.SECONDS);
            if (result.getContents() != null) {
                for (var app : result.getContents()) {
                    if (app.getNanoAppId() == 0x476f6f676c001041L && app.isEnabled()) return true;
                }
            }
        } catch (java.util.concurrent.TimeoutException e) {
            Log.w(TAG, "Hub query timed out");
        }
        return false;
    }

    private static void verify() throws Exception {
        String expected = switch (Build.DEVICE) {
            // Other test targets use the same pinned reference after the Pixel feature check.
            default -> "d64d6160c715bdc606fb9136167243c7ed82b99b23a65d81e8fea0888ff8e82e";
            case "shiba" -> "d5c855606e3301e7b1dab85bbfcb09fb2d9fa247f3cb6ec75fcd3b2fe84c2e09";
            case "akita" -> "ff72378eea0351fd427ee7c25f0148db2a1af8f28c7cd819e32f9a9b7f52521c";
            case "husky" -> "a6f4bfe17dd9f5254cf385045b4355e1dcb6f6a6418cd504d43cdedc0649f112";
            case "blazer" -> "f7e9f3eb0e49d0af0e8c589fef6110b7958301e5f2bb5cbbfb3bc91f01e3312f";
            case "frankel" -> "6ed901025b5d03fbb140c5c9ce51d753cf5be317c5221bd8da847aea7ddb9b79";
        };
        MessageDigest sha = MessageDigest.getInstance("SHA-256");
        try (FileInputStream in = new FileInputStream(PATH)) {
            byte[] buffer = new byte[65536];
            int count;
            while ((count = in.read(buffer)) != -1) sha.update(buffer, 0, count);
        }
        StringBuilder hex = new StringBuilder();
        for (byte b : sha.digest()) hex.append(String.format("%02x", b & 255));
        if (!expected.contentEquals(hex)) throw new SecurityException("Firmware mismatch");
    }

    private static Field field(Class<?> type, String name) throws ReflectiveOperationException {
        Field f = type.getDeclaredField(name);
        f.setAccessible(true);
        return f;
    }

    private static Object read(Object obj, String name) throws ReflectiveOperationException {
        return Objects.requireNonNull(field(obj.getClass(), name).get(obj), name);
    }

    private void startGoogle() {
        try {
            state = "starting Google controller";
            System.loadLibrary("rr_pixel_haptics");
            ClassLoader loader = new PathClassLoader(PATH, getClassLoader());
            AssetManager assets = new AssetManager();
            if (assets.addAssetPath(PATH) == 0) throw new IllegalStateException("Missing resources");
            Resources stock = new Resources(assets, getResources().getDisplayMetrics(),
                    getResources().getConfiguration());
            stock.getStringArray(2130903046);
            stock.getStringArray(2130903047);
            Context context = new ContextWrapper(this) {
                @Override public Resources getResources() { return stock; }
                @Override public AssetManager getAssets() { return assets; }
                @Override public ClassLoader getClassLoader() { return loader; }
            };
            Object dispatcher = field(loader.loadClass(
                    "kotlinx.coroutines.internal.MainDispatcherLoader"), "dispatcher").get(null);
            var ctor = loader.loadClass(
                    "com.google.android.pixelsystemservice.common.ManagedExecutionEnvironment")
                    .getDeclaredConstructor(loader.loadClass("kotlinx.coroutines.CoroutineDispatcher"));
            ctor.setAccessible(true);
            Class<?> type = loader.loadClass(GOOGLE + "PixelVibratorService");
            Object service = allocateService(type);
            field(type, "context").set(service, context);
            field(type, "env").set(service, ctor.newInstance(dispatcher));
            var start = type.getDeclaredMethod("start");
            start.setAccessible(true);
            start.invoke(service);
            main.postDelayed(() -> inspect(service), 2000);
        } catch (Exception | LinkageError e) {
            fail(e);
        }
    }

    private void inspect(Object service) {
        try {
            Object haptics = read(service, "adaptiveHapticsService");
            read(haptics, "mDetector");
            read(haptics, "mObserver");
            Object proxy = read(read(haptics, "mController"), "mVibratorControlService");
            control = ((IInterface) proxy).asBinder();
            adaptive = haptics;
            state = "initialized";
            Log.i(TAG, state);
        } catch (Exception | LinkageError e) {
            fail(e);
        }
    }

    boolean ready() {
        return adaptive != null && control != null && control.isBinderAlive();
    }

    String diagnostics() {
        if (!ready()) return state + " ready=false";
        try {
            Class<?> nano = adaptive.getClass().getClassLoader().loadClass(
                    GOOGLE + "detector.NanoAppUtils");
            return state + " ready=true enabled=" + read(adaptive, "mEnabled")
                    + " hubClient=" + (field(nano, "sClient").get(null) != null);
        } catch (Exception | LinkageError e) {
            return state + " inspection failed " + e;
        }
    }

    private void fail(Throwable e) {
        state = "failed while " + state;
        Log.e(TAG, state, e);
    }
}
