# SPDX-License-Identifier: Apache-2.0
LOCAL_PATH := $(call my-dir)

include $(LOCAL_PATH)/pixel-gate.mk
rr_pe_audio :=
rr_pe_haptics :=
rr_pe_smart_5g :=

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

rr_pe_smart_5g :=
rr_pe_install :=
rr_pe_eligible :=
rr_pe_audio :=
rr_pe_haptics :=
