# SPDX-License-Identifier: Apache-2.0
LOCAL_PATH := $(call my-dir)

include $(LOCAL_PATH)/pixel-gate.mk
rr_pe_audio :=
rr_pe_haptics :=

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

endif

include $(CLEAR_VARS)
LOCAL_MODULE := RRPixelEssentialsAudio
LOCAL_REQUIRED_MODULES := $(rr_pe_audio)
include $(BUILD_PHONY_PACKAGE)

include $(CLEAR_VARS)
LOCAL_MODULE := RRPixelEssentialsHaptics
LOCAL_REQUIRED_MODULES := $(rr_pe_haptics)
include $(BUILD_PHONY_PACKAGE)

rr_pe_install :=
rr_pe_eligible :=
rr_pe_audio :=
rr_pe_haptics :=
