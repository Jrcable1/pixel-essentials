#!/system/bin/sh
# SPDX-License-Identifier: Apache-2.0
# Run with su -c 'sh -s' <rr-graphs.sh. No log clearing or sensor overrides.
set -u
if [ "$(id -u)" != 0 ]; then echo "Root required"; exit 1; fi
key=log.tag.RRGraphTest
old=$(getprop "$key")
trap 'setprop "$key" "$old"' EXIT
trap 'exit 130' HUP INT TERM
setprop "$key" DEBUG || exit 1
[ "$(getprop "$key")" = DEBUG ] || { echo "Cannot enable diagnostics"; exit 1; }
start=$(date '+%m-%d %H:%M:%S.000')
readlog() { timeout 4 logcat -d -b main -v raw -T "$start" -s RRGraphTest:I; }
prompt() { printf '\a\n%s\n' "$1"; }
echo "RR graphs | $(getprop ro.product.device) | $(getprop ro.build.display.id)"
if [ -r /product/etc/permissions/rr-pixel-thermals.xml ]; then
    echo "Pixel thermals marker present"
else
    echo "Pixel thermals marker absent"
fi
prompt "1. Open Settings > Battery now. Leave the graphs visible for 45 seconds."
sleep 45
prompt "2. Return to Termux now. Leave Battery closed for 10 seconds."
sleep 10
prompt "3. Open Settings > Display > Auto HBM. Vary the light for 25 seconds."
sleep 25
prompt "4. Return to Termux now. Checking for updates after leaving."
sleep 5
quiet=$(date '+%m-%d %H:%M:%S.000')
sleep 7
if ! records=$(readlog); then echo "INCONCLUSIVE: logcat unavailable"; exit 1; fi
if ! idle=$(timeout 4 logcat -d -b main -v raw -T "$quiet" -s RRGraphTest:I); then
    echo "INCONCLUSIVE: cannot read quiet interval"; exit 1
fi
printf '%s\n' "$records" | grep -E '^(thermal |flush |hbm |history )'
check_rate() {
    tag=$1; lo=$2; hi=$3; min=$4
    count=0; prev=0; good=0; total=0
    for t in $(printf '%s\n' "$records" | sed -n "s/^$tag t=\\([0-9]*\\) .*/\\1/p"); do
        [ "$prev" = "$t" ] && continue
        if [ "$prev" -gt 0 ]; then
            delta=$((t-prev))
            total=$((total+delta))
            if [ "$delta" -ge "$lo" ] && [ "$delta" -le "$hi" ]; then good=$((good+1)); fi
        fi
        prev=$t
        count=$((count+1))
    done
    if [ "$count" -lt "$min" ]; then
        echo "INCONCLUSIVE $tag: only $count updates"
    else
        result=CHECK
        if [ $((good*100)) -ge $(((count-1)*80)) ]; then result=PASS; fi
        echo "$result $tag: $count updates, mean $((total/(count-1))) ms, $good/$((count-1)) intervals in range"
    fi
}
echo "=== Results ==="
check_rate thermal 2700 3900 5
samples=$count
check_rate hbm 750 1350 5
saved=0; batches=0; full=0
for n in $(printf '%s\n' "$records" | sed -n 's/^flush count=\([0-9]*\)$/\1/p'); do
    saved=$((saved+n)); batches=$((batches+1))
    if [ "$n" = 10 ]; then full=1; fi
done
echo "Rendered thermal samples $samples | committed frames $saved | transactions $batches"
if [ "$full" = 0 ]; then
    echo "INCONCLUSIVE: no ten-frame batch. Keep Battery visible longer."
elif [ "$saved" = "$samples" ]; then
    echo "PASS: batching and committed frame count"
else
    echo "CHECK: rendered and saved counts differ. Keep both pages visible for their full steps."
fi
if printf '%s\n' "$idle" | grep -qE '^(thermal |hbm )'; then
    echo "CHECK: still rendering. Close both pages including split screen."
elif [ "$count" -ge 5 ] && [ "$samples" -ge 5 ]; then
    echo "PASS: no dashboard redraws observed during final 7 seconds"
else
    echo "INCONCLUSIVE: missing active samples"
fi
echo "=== Done ==="
