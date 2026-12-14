// SPDX-License-Identifier: Apache-2.0
package com.android.server.display;

public final class PixelAutoHbmTest {
    public static void main(String[] args) {
        if (!PixelAutoHbmTest.class.desiredAssertionStatus()) throw new Error("Use -ea");
        PixelAutoHbmPolicy p = new PixelAutoHbmPolicy();
        p.configure(false, 20000, 3, 1);
        assert p.evaluate(0, 10000, 10000, false);
        assert !p.evaluate(0, 9999, 10000, true);
        p.configure(true, 20000, 3, 1);
        assert !p.evaluate(0, 20000, 10000, false);
        assert !p.evaluate(1, 21000, 10000, false) && p.deadline == 3001;
        assert !p.evaluate(500, 22000, 10000, false) && p.deadline == 3001;
        assert !p.evaluate(501, 15000, 10000, false) && p.deadline == -1;
        assert !p.evaluate(502, 22000, 10000, false);
        assert !p.evaluate(3501, 22000, 10000, false);
        assert p.evaluate(3502, 22000, 10000, false);
        assert p.evaluate(3600, 14000, 10000, true);
        assert p.evaluate(3601, 22000, 10000, true) && p.deadline == -1;
        assert p.evaluate(3700, 17000, 10000, true);
        assert !p.evaluate(4700, 17000, 10000, true);
        assert !p.evaluate(4800, 9500, 10000, true);
        assert !p.evaluate(4900, Float.NaN, 10000, true);
        assert !p.evaluate(5000, 21000, 10000, false);
        p.cancel();
        assert !p.evaluate(9000, 21000, 10000, false) && p.deadline == 12000;
        p.configure(true, 0, -1, 99);
        assert p.threshold == 2000 && p.startMs == 0 && p.stopMs == 10000;
        assert !p.evaluate(9010, 9999, 10000, false);
        assert p.evaluate(9020, 10000, 10000, false);
        p.configure(false, 20000, 0, 1);
        assert p.evaluate(9021, 12000, 10000, false) && p.deadline == -1;
        System.out.println("Sunlight policy passed");
    }
}
