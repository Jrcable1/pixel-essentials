# SPDX-License-Identifier: Apache-2.0
LOCAL_PATH := $(call my-dir)

# These names match the Pixel display preset allowlist. Do not accept board aliases.
rr_pe_devices := \
    sailfish marlin walleye taimen \
    blueline crosshatch sargo bonito \
    flame coral sunfish bramble redfin \
    oriole raven bluejay panther cheetah lynx felix tangorpro \
    shiba husky akita tokay caiman komodo comet tegu \
    frankel blazer mustang rango stallion \
    cubs grizzly kodiak yogi
rr_pe_audio :=
rr_pe_haptics :=

# Resolve product metadata after inheritance. The two package groups below
# stay empty on every other target, even if a feature flag is forced on.
ifeq ($(words $(TARGET_DEVICE)),1)
ifneq ($(filter $(rr_pe_devices),$(TARGET_DEVICE)),)
ifeq ($(TARGET_PRODUCT),rr_$(TARGET_DEVICE))
ifeq ($(words $(PRODUCT_MANUFACTURER)),1)
ifneq ($(filter Google google GOOGLE,$(PRODUCT_MANUFACTURER)),)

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
endif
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

rr_pe_install :=
rr_pe_devices :=
rr_pe_audio :=
rr_pe_haptics :=
