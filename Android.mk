# SPDX-License-Identifier: Apache-2.0
LOCAL_PATH := $(call my-dir)

include $(LOCAL_PATH)/pixel-gate.mk
rr_pe_indicators :=
rr_pe_audio :=
rr_pe_haptics :=
rr_pe_smart_5g :=
rr_pe_adaptive :=
rr_pe_translate :=
rr_pe_battery_share :=

# All hardware-specific packages belong inside this gate.
ifeq ($(rr_pe_eligible),true)

# Arguments: source path, product media directory, module group
define rr_pe_install
include $(CLEAR_VARS)
LOCAL_MODULE := rr_pe_$(subst /,_,$(basename $(1)))
LOCAL_MODULE_CLASS := ETC
LOCAL_PRODUCT_MODULE := true
LOCAL_MODULE_PATH := $(TARGET_OUT_PRODUCT)/media/$(2)
LOCAL_MODULE_STEM := RR_$(notdir $(1))
LOCAL_SRC_FILES := $(1)
include $(BUILD_PREBUILT)
rr_pe_$(3) += rr_pe_$(subst /,_,$(basename $(1)))
endef

include $(LOCAL_PATH)/assets.mk
rr_pe_haptics += RRPixelEssentialsVibrationOverlay

# Muzel phones only. The client also checks the live v8 interface hash.
ifneq ($(filter mustang blazer frankel,$(TARGET_DEVICE)),)
ifneq ($(TARGET_ENABLE_RR_PIXEL_ADAPTIVE),false)
include $(CLEAR_VARS)
LOCAL_MODULE := RRPixelAdaptiveFeature
LOCAL_MODULE_CLASS := ETC
LOCAL_PRODUCT_MODULE := true
LOCAL_MODULE_PATH := $(TARGET_OUT_PRODUCT)/etc/permissions
LOCAL_MODULE_STEM := rr-pixel-adaptive.xml
LOCAL_SRC_FILES := permissions/rr-pixel-adaptive.xml
include $(BUILD_PREBUILT)
rr_pe_adaptive := RRPixelAdaptiveFeature RRPixelTouchContext
ifneq ($(wildcard $(LOCAL_PATH)/haptics/local/$(TARGET_DEVICE)/google-haptics.zip),)
include $(CLEAR_VARS)
LOCAL_MODULE := RRGoogleHapticsRuntime
LOCAL_MODULE_CLASS := ETC
LOCAL_SYSTEM_EXT_MODULE := true
LOCAL_MODULE_PATH := $(TARGET_OUT_SYSTEM_EXT)/etc
LOCAL_MODULE_STEM := rr-google-haptics.zip
LOCAL_SRC_FILES := haptics/local/$(TARGET_DEVICE)/google-haptics.zip
include $(BUILD_PREBUILT)
rr_pe_adaptive += RRGoogleHapticsRuntime RRPixelHaptics
else
$(warning RR: Adaptive Vibration omitted. To include it before building, run python3 $(LOCAL_PATH)/haptics/check-build.py $(TARGET_DEVICE) --ensure)
endif
endif
endif

# Live Translate for text and captions. No dialer or media audio dependencies.
# Muzel already supplies the Google platform apps. Other eligible trees must opt in.
ifneq ($(filter oriole raven bluejay panther cheetah lynx felix shiba husky akita \
    tokay caiman komodo comet tegu frankel blazer mustang rango stallion \
    cubs grizzly kodiak yogi,$(TARGET_DEVICE)),)
ifneq ($(TARGET_ENABLE_RR_PIXEL_LIVE_TRANSLATE),false)
ifneq ($(filter mustang blazer frankel,$(TARGET_DEVICE))$(filter true,$(TARGET_ENABLE_RR_PIXEL_LIVE_TRANSLATE)),)
rr_pe_translate := RRPixelLiveTranslateOverlay
endif
endif
endif

ifneq ($(TARGET_ENABLE_RR_PIXEL_INDICATORS),false)
ifneq ($(TARGET_DEVICE),tangorpro)
include $(CLEAR_VARS)
LOCAL_MODULE := RRPixelIndicatorsFeature
LOCAL_MODULE_CLASS := ETC
LOCAL_PRODUCT_MODULE := true
LOCAL_MODULE_PATH := $(TARGET_OUT_PRODUCT)/etc/permissions
LOCAL_MODULE_STEM := rr-pixel-indicators.xml
LOCAL_SRC_FILES := permissions/rr-pixel-indicators.xml
include $(BUILD_PREBUILT)
rr_pe_indicators := RRPixelIndicatorsFeature
endif
endif

# Qi reception alone does not imply reverse wireless charging.
TARGET_SUPPORTS_PIXEL_BATTERY_SHARE ?= true
ifeq ($(TARGET_SUPPORTS_PIXEL_BATTERY_SHARE),true)
ifneq ($(filter redfin oriole raven panther cheetah shiba husky tokay caiman komodo,$(TARGET_DEVICE)),)
include $(CLEAR_VARS)
LOCAL_MODULE := RRPixelBatteryShareFeature
LOCAL_MODULE_CLASS := ETC
LOCAL_PRODUCT_MODULE := true
LOCAL_MODULE_PATH := $(TARGET_OUT_PRODUCT)/etc/permissions
LOCAL_MODULE_STEM := rr-pixel-battery-share.xml
LOCAL_SRC_FILES := permissions/rr-pixel-battery-share.xml
include $(BUILD_PREBUILT)
rr_pe_battery_share := RRPixelBatteryShareFeature
endif
endif

# Only 5G-capable Pixel phone families. Settings also checks the SIM and modem.
TARGET_SUPPORTS_PIXEL_SMART_5G ?= true
ifeq ($(TARGET_SUPPORTS_PIXEL_SMART_5G),true)
ifneq ($(filter bramble redfin oriole raven bluejay panther cheetah lynx felix \
    shiba husky akita tokay caiman komodo comet tegu frankel blazer mustang \
    rango stallion cubs grizzly kodiak yogi,$(TARGET_DEVICE)),)
include $(CLEAR_VARS)
LOCAL_MODULE := RRPixelSmart5gFeature
LOCAL_MODULE_CLASS := ETC
LOCAL_PRODUCT_MODULE := true
LOCAL_MODULE_PATH := $(TARGET_OUT_PRODUCT)/etc/permissions
LOCAL_MODULE_STEM := rr-pixel-smart-5g.xml
LOCAL_SRC_FILES := permissions/rr-pixel-smart-5g.xml
include $(BUILD_PREBUILT)
rr_pe_smart_5g := RRPixelSmart5gFeature
endif
endif

endif

include $(CLEAR_VARS)
LOCAL_MODULE := RRPixelEssentialsIndicators
LOCAL_REQUIRED_MODULES := $(rr_pe_indicators)
include $(BUILD_PHONY_PACKAGE)
rr_pe_indicators :=

include $(CLEAR_VARS)
LOCAL_MODULE := RRPixelEssentialsAudio
LOCAL_REQUIRED_MODULES := $(rr_pe_audio)
include $(BUILD_PHONY_PACKAGE)

include $(CLEAR_VARS)
LOCAL_MODULE := RRPixelEssentialsHaptics
LOCAL_REQUIRED_MODULES := $(rr_pe_haptics)
include $(BUILD_PHONY_PACKAGE)

include $(CLEAR_VARS)
LOCAL_MODULE := RRPixelEssentialsSmart5g
LOCAL_REQUIRED_MODULES := $(rr_pe_smart_5g)
include $(BUILD_PHONY_PACKAGE)

include $(CLEAR_VARS)
LOCAL_MODULE := RRPixelEssentialsLiveTranslate
LOCAL_REQUIRED_MODULES := $(rr_pe_translate)
include $(BUILD_PHONY_PACKAGE)

include $(CLEAR_VARS)
LOCAL_MODULE := RRPixelEssentialsAdaptive
LOCAL_REQUIRED_MODULES := $(rr_pe_adaptive)
include $(BUILD_PHONY_PACKAGE)
rr_pe_adaptive :=
rr_pe_translate :=

include $(CLEAR_VARS)
LOCAL_MODULE := RRPixelEssentialsBatteryShare
LOCAL_REQUIRED_MODULES := $(rr_pe_battery_share)
include $(BUILD_PHONY_PACKAGE)

rr_pe_smart_5g :=
rr_pe_battery_share :=
rr_pe_install :=
rr_pe_eligible :=
rr_pe_audio :=
rr_pe_haptics :=
