// SPDX-License-Identifier: Apache-2.0
package org.resurrectedremix.pixel.touch;

import android.app.ActivityManager;
import android.app.Application;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.database.ContentObserver;
import android.hardware.display.DisplayManager;
import android.media.AudioDeviceInfo;
import android.media.AudioManager;
import android.os.Handler;
import android.os.HandlerThread;
import android.os.IBinder;
import android.os.Parcel;
import android.os.RemoteException;
import android.os.ServiceManager;
import android.os.UserHandle;
import android.provider.Settings;
import android.util.Log;
import android.view.Display;

/** Supplies context to Muzel's Google input service. No touch algorithm runs here. */
public final class TouchContext extends Application implements DisplayManager.DisplayListener {
    static final String KEY = "adaptive_touch_sensitivity_enabled";
    private static final String MANUAL = "touch_sensitivity_enabled";
    private static final String HIGH = "high_touch_sensitivity_enable";
    private static final String TAG = "RRPixelTouch";
    private static final String DESCRIPTOR = "com.google.input.ITouchContextService";
    private static final String SERVICE = DESCRIPTOR + "/default";
    // Frozen interface hash in Muzel CP2A.260805.005 com.google.input-V8-ndk.so.
    private static final String HASH = "e1f863fa8abbe862e4c3deca28ea6ef8382fcac0";
    private Handler worker;
    private AudioManager audio;
    private DisplayManager displays;
    private IBinder remote;
    private boolean delivered;
    private int retryMs = 2000;
    private final Runnable refresh = () -> {
        synchronized (this) {
            try {
                if (remote == null) connect();
                if (remote != null) send(read());
            } catch (RemoteException | RuntimeException e) {
                Log.w(TAG, "Context update failed", e);
                reconnect();
            }
        }
    };
    private final IBinder.DeathRecipient death = () -> worker.post(this::reconnect);

    @Override public void onCreate() {
        super.onCreate();
        if (UserHandle.myUserId() != 0 || !getPackageManager().hasSystemFeature(
                "org.resurrectedremix.feature.PIXEL_ADAPTIVE")) return;
        HandlerThread thread = new HandlerThread(TAG);
        thread.start();
        worker = new Handler(thread.getLooper());
        audio = getSystemService(AudioManager.class);
        displays = getSystemService(DisplayManager.class);
        ContentObserver observer = new ContentObserver(worker) {
            @Override public void onChange(boolean self) { worker.post(refresh); }
        };
        for (String key : new String[]{KEY, MANUAL}) {
            getContentResolver().registerContentObserver(Settings.Secure.getUriFor(key),
                    false, observer, UserHandle.USER_ALL);
        }
        getContentResolver().registerContentObserver(Settings.System.getUriFor(HIGH),
                false, observer, UserHandle.USER_ALL);
        registerReceiver(new BroadcastReceiver() {
            @Override public void onReceive(Context c, Intent i) { worker.post(refresh); }
        }, new IntentFilter(Intent.ACTION_USER_SWITCHED), Context.RECEIVER_NOT_EXPORTED);
        displays.registerDisplayListener(this, worker);
        audio.addOnModeChangedListener(worker::post, mode -> refresh.run());
        audio.addOnCommunicationDeviceChangedListener(worker::post, device -> refresh.run());
        // Device init starts Twoshay at sys.boot_completed.
        registerReceiver(new BroadcastReceiver() {
            @Override public void onReceive(Context c, Intent i) { worker.post(refresh); }
        }, new IntentFilter(Intent.ACTION_BOOT_COMPLETED), Context.RECEIVER_NOT_EXPORTED);
        worker.post(refresh);
    }

    private synchronized void reconnect() {
        if (remote != null && remote.isBinderAlive()) {
            try { remote.unlinkToDeath(death, 0); } catch (java.util.NoSuchElementException ignored) {}
        }
        remote = null;
        delivered = false;
        worker.removeCallbacks(refresh);
        worker.postDelayed(refresh, retryMs);
        retryMs = Math.min(300000, retryMs * 2);
    }

    private void connect() throws RemoteException {
        IBinder service = ServiceManager.checkService(SERVICE);
        if (service == null) {
            reconnect();
            return;
        }
        if (!DESCRIPTOR.equals(service.getInterfaceDescriptor())) return;
        Parcel data = Parcel.obtain(service);
        Parcel reply = Parcel.obtain();
        try {
            data.writeInterfaceToken(DESCRIPTOR);
            // Stable AIDL getInterfaceVersion.
            if (!service.transact(16777215, data, reply, 0)) return;
            reply.readException();
            if (reply.readInt() != 8) {
                Log.w(TAG, "Unsupported touch context interface version");
                return;
            }
        } finally {
            reply.recycle();
            data.recycle();
        }
        data = Parcel.obtain(service);
        reply = Parcel.obtain();
        try {
            data.writeInterfaceToken(DESCRIPTOR);
            // Stable AIDL getInterfaceHash.
            if (!service.transact(16777214, data, reply, 0)) return;
            reply.readException();
            if (!HASH.equals(reply.readString())) {
                Log.w(TAG, "Unsupported touch context interface hash");
                return;
            }
        } finally {
            reply.recycle();
            data.recycle();
        }
        service.linkToDeath(death, 0);
        remote = service;
    }

    private boolean read() {
        return Settings.Secure.getIntForUser(getContentResolver(), KEY, 1,
                ActivityManager.getCurrentUser()) == 1;
    }

    synchronized int apply(int user, String change) {
        if (!delivered || remote == null || !remote.isBinderAlive() || user != ActivityManager.getCurrentUser()) {
            return -1;
        }
        boolean old = read();
        if (change == null) return old ? 1 : 0;
        boolean value = "1".equals(change);
        try {
            send(value);
            if (!Settings.Secure.putIntForUser(getContentResolver(), KEY, value ? 1 : 0, user)) {
                send(old);
                return -1;
            }
            return value ? 1 : 0;
        } catch (RemoteException | RuntimeException e) {
            Log.w(TAG, "Cannot apply adaptive touch", e);
            reconnect();
            return -1;
        }
    }

    private void send(boolean enabled) throws RemoteException {
        int user = ActivityManager.getCurrentUser();
        int manual = Settings.System.getIntForUser(getContentResolver(), HIGH,
                Settings.Secure.getIntForUser(getContentResolver(), MANUAL, 0, user), user);
        Display display = displays.getDisplay(Display.DEFAULT_DISPLAY);
        AudioDeviceInfo device = audio.getCommunicationDevice();
        Parcel p = Parcel.obtain(remote);
        try {
            p.writeInterfaceToken(DESCRIPTOR);
            p.writeInt(1); // Non-null ContextPacket
            int start = p.dataPosition();
            p.writeInt(0);
            p.writeByte((byte) (display == null ? 0 : display.getRotation()));
            p.writeByte((byte) audio.getMode());
            p.writeByte((byte) (enabled ? 1 : 0));
            p.writeByte((byte) (manual == 1 ? 1 : 0));
            p.writeInt(0); // No optional IME state
            p.writeByte((byte) (device == null ? 0 : device.getType()));
            int end = p.dataPosition();
            p.setDataPosition(start);
            p.writeInt(end - start);
            p.setDataPosition(end);
            if (!remote.transact(IBinder.FIRST_CALL_TRANSACTION, p, null, IBinder.FLAG_ONEWAY)) {
                throw new RemoteException("updateTouchContext unavailable");
            }
            if (!delivered) Log.i(TAG, "Sent first v8 context packet to Twoshay");
            delivered = true;
            retryMs = 2000;
        } finally {
            p.recycle();
        }
    }

    @Override public void onDisplayChanged(int id) {
        if (id == Display.DEFAULT_DISPLAY) worker.post(refresh);
    }
    @Override public void onDisplayAdded(int id) {}
    @Override public void onDisplayRemoved(int id) {}
}
