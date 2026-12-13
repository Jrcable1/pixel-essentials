#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# Read-only. Run from the build host. ANDROID_SERIAL selects a connected phone.
set -eu
adb_bin=${ADB:-adb}
shell() { "$adb_bin" shell "$@" | tr -d '\r'; }
device=$(shell getprop ro.product.device)
case "$device" in
    mustang|blazer|frankel) ;;
    *) echo "Expected mustang, blazer or frankel, got $device" >&2; exit 2 ;;
esac
echo "Build $(shell getprop ro.build.fingerprint)"
echo "Pixel Essentials adaptive marker $(shell pm has-feature org.resurrectedremix.feature.PIXEL_ADAPTIVE)"
echo "SELinux $(shell getenforce)"
echo
echo 'Adaptive Sound'
shell pm path com.google.android.as
shell dumpsys package com.google.android.as | grep -E 'versionCode=|versionName=|android.permission.(CAPTURE_MEDIA_OUTPUT|MODIFY_AUDIO_ROUTING|CAPTURE_AUDIO_OUTPUT|MODIFY_AUDIO_SETTINGS|RECORD_AUDIO|WRITE_SECURE_SETTINGS): granted=' | sort -u || :
shell cmd package resolve-activity --brief --user 0 -n com.google.android.as/com.google.android.apps.miphone.aiai.adaptiveaudio.settings.ui.AdaptiveAudioSettingsActivity
shell dumpsys activity services com.google.android.as | grep 'ServiceRecord.*AdaptiveAudioBackgroundService' | head -2 || :
shell "logcat -d -b main -s AiAiAdaptiveAudio:I | grep -Ei 'calibrat|shouldRun|audio effect|EQ:|Mic avg:|Pb avg:|permissions missing' | tail -40"
echo
echo 'Adaptive Touch'
shell pm path org.resurrectedremix.pixel.touch
shell service check com.google.input.ITouchContextService/default
echo "Twoshay $(shell getprop init.svc.twoshay)"
echo "Adaptive setting $(shell settings --user 0 get secure adaptive_touch_sensitivity_enabled)"
echo "Manual sensitivity $(shell getprop persist.vendor.touch_sensitivity_mode)"
shell "logcat -d -b main -s RRPixelTouch:I twoshay:I | grep -Ei 'RRPixelTouch|AdaptiveTouchSensitivity' | tail -12"
echo
echo 'Adaptive Vibration'
shell pm path com.google.android.pixelsystemservice
shell pm path org.resurrectedremix.pixel.haptics
# Older builds can throw from StatusProvider.dump. Only request it on fixed builds.
if [ "${RR_HAPTICS_DUMP:-0}" = 1 ]; then
    shell dumpsys activity provider org.resurrectedremix.pixel.haptics/.StatusProvider
fi
echo "Master vibration $(shell settings --user 0 get system vibrate_on)"
shell "logcat -d -b main -s RRPixelHaptics:I AdaptiveHaptics:I | tail -15"
shell service check android.frameworks.vibrator.IVibratorControlService/default
echo "Adaptive setting $(shell settings --user 0 get secure adaptive_haptics_v2_enable)"
registered=$(shell "dumpsys vibrator_manager | grep -F isVibratorControllerRegistered | head -1")
case "$registered" in
    *'= true'*) echo 'Vibration controller registered. Check its identity and scale changes separately.' ;;
    *'= false'*) echo 'No vibration controller registered.' ;;
    *) echo 'Controller registration unavailable.' ;;
esac
shell "dumpsys vibrator_manager | grep -E 'AdaptiveHapticsScales|^[[:space:]]*(RINGTONE|NOTIFICATION|COMMUNICATION_REQUEST|ALARM|MEDIA|TOUCH)[[:space:]]*='"
shell "dumpsys vibrator_manager | grep -iE 'adaptiveScale=.*usage: (RINGTONE|NOTIFICATION)|typesMask:.*usages:' | cut -d '|' -f 1-10 | tail -20"
echo 'These checks report integration signals only. Compare physical behavior against stock.'
