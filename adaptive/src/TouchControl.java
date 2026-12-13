// SPDX-License-Identifier: Apache-2.0
package org.resurrectedremix.pixel.touch;

import android.content.ContentProvider;
import android.content.ContentValues;
import android.database.Cursor;
import android.net.Uri;
import android.os.Binder;
import android.os.Bundle;
import android.os.UserHandle;

public final class TouchControl extends ContentProvider {
    @Override public boolean onCreate() { return true; }

    @Override public Bundle call(String method, String arg, Bundle extras) {
        getContext().enforceCallingPermission("android.permission.WRITE_SECURE_SETTINGS", method);
        if (Binder.getCallingUid() != android.os.Process.SYSTEM_UID) {
            throw new SecurityException("Only system Settings can change touch context");
        }
        if (!"adaptive".equals(method) || (arg != null && !"0".equals(arg) && !"1".equals(arg))) {
            throw new IllegalArgumentException();
        }
        int user = UserHandle.getCallingUserId();
        long token = Binder.clearCallingIdentity();
        try {
            TouchContext app = (TouchContext) getContext().getApplicationContext();
            Bundle answer = new Bundle();
            answer.putInt("state", app.apply(user, arg));
            return answer;
        } finally {
            Binder.restoreCallingIdentity(token);
        }
    }

    @Override public String getType(Uri uri) { return null; }
    @Override public Cursor query(Uri u, String[] p, String s, String[] a, String o) { return null; }
    @Override public Uri insert(Uri u, ContentValues v) { throw new UnsupportedOperationException(); }
    @Override public int delete(Uri u, String s, String[] a) { throw new UnsupportedOperationException(); }
    @Override public int update(Uri u, ContentValues v, String s, String[] a) {
        throw new UnsupportedOperationException();
    }
}
