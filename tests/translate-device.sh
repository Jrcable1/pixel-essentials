#!/bin/sh
# Run on the Android build host with one ADB device. No settings are changed.
set -eu
adb_bin=${ADB:-adb}
shell() { "$adb_bin" shell "$@"; }
echo "Device $(shell getprop ro.product.device)"
shell cmd overlay list android | grep -iE 'pixelconfigcommon|pixel.essentials.translate' || :
for resource in config_defaultTranslationService config_defaultSystemCaptionsManagerService; do
    echo "$resource"
    shell cmd overlay lookup android android:string/"$resource" || :
done
for package in com.google.android.as com.google.android.as.oss; do
    shell pm path "$package" || echo "Missing $package"
done
shell dumpsys package com.google.android.as | grep -E 'versionName=|MANAGE_UI_TRANSLATION: granted|SET_SYSTEM_AUDIO_CAPTION: granted' | sort -u || :
for action in live_translate live_caption; do
    echo "$action"
    shell cmd package resolve-activity --brief --user 0 -a "com.android.settings.action.$action" -p com.google.android.as || :
done
shell service check translation || :
