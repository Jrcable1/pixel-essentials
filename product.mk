# SPDX-License-Identifier: Apache-2.0
# The common RR product opts in. Check the finished product identity in Android.mk
# because the common config can be inherited before PRODUCT_DEVICE is defined.
ifneq ($(TARGET_ENABLE_RR_PIXEL_AUDIO),false)
PRODUCT_PACKAGES += RRPixelEssentialsAudio
endif
ifneq ($(TARGET_ENABLE_RR_PIXEL_HAPTICS),false)
PRODUCT_PACKAGES += RRPixelEssentialsHaptics
endif
PRODUCT_PACKAGES += RRPixelEssentialsSmart5g
ifneq ($(TARGET_ENABLE_RR_PIXEL_INDICATORS),false)
PRODUCT_PACKAGES += RRPixelEssentialsIndicators
endif
ifneq ($(TARGET_ENABLE_RR_PIXEL_ADAPTIVE),false)
PRODUCT_PACKAGES += RRPixelEssentialsAdaptive
endif
ifneq ($(TARGET_ENABLE_RR_PIXEL_LIVE_TRANSLATE),false)
PRODUCT_PACKAGES += RRPixelEssentialsLiveTranslate
endif
PRODUCT_PACKAGES += RRPixelEssentialsBatteryShare
