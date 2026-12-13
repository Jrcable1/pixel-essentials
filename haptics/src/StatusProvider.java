// SPDX-License-Identifier: Apache-2.0
package org.resurrectedremix.pixel.haptics;

import android.content.ContentProvider;
import android.content.ContentValues;
import android.content.pm.PackageManager;
import android.database.Cursor;
import android.net.Uri;
import android.os.Binder;
import android.os.Bundle;
import android.os.Process;

import java.io.FileDescriptor;
import java.io.PrintWriter;

public final class StatusProvider extends ContentProvider {
    private PixelHaptics host() {
        return (PixelHaptics) getContext().getApplicationContext();
    }

    @Override public boolean onCreate() { return true; }

    @Override public Bundle call(String method, String arg, Bundle extras) {
        if (Binder.getCallingUid() != Process.SYSTEM_UID) throw new SecurityException();
        if (!"status".equals(method)) throw new IllegalArgumentException();
        Bundle result = new Bundle();
        result.putBoolean("ready", host().ready());
        return result;
    }

    @Override public void dump(FileDescriptor fd, PrintWriter out, String[] args) {
        // ActivityManager checks the caller before ActivityThread dispatches the
        // dump locally on the host main thread. The host itself does not hold DUMP.
        if (Binder.getCallingUid() != Process.myUid()
                && getContext().checkCallingPermission(android.Manifest.permission.DUMP)
                        != PackageManager.PERMISSION_GRANTED) {
            out.println("Permission denied");
            return;
        }
        out.println(host().diagnostics());
    }

    @Override public Cursor query(Uri u, String[] p, String s, String[] a, String o) { return null; }
    @Override public String getType(Uri uri) { return null; }
    @Override public Uri insert(Uri uri, ContentValues values) { throw new UnsupportedOperationException(); }
    @Override public int delete(Uri uri, String s, String[] a) { throw new UnsupportedOperationException(); }
    @Override public int update(Uri uri, ContentValues v, String s, String[] a) { throw new UnsupportedOperationException(); }
}
