#!/system/bin/sh
# SPDX-License-Identifier: Apache-2.0
# Read-only. Run from Termux with an outer timeout as described in TESTING.md.
echo "Device $(getprop ro.product.device)"
echo "Use Adaptive brightness, Auto HBM and an unlocked screen."
for phase in "Stay in shade" "Move into bright sunlight" "Return to shade"; do
    printf '\a\n%s now (about 12 seconds)\n' "$phase"
    for tick in 1 2 3 4 5 6; do
        line=$(timeout -s KILL 3 dumpsys display | grep -F 'RRPixelAutoHbm ')
        if [ -z "$line" ]; then
            echo "No RR sunlight controller reported. Check framework build and panel support."
            exit 1
        fi
        echo "$(date +%T) $line"
        sleep 2
    done
done
printf '\aTest complete\n'
