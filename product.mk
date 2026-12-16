# SPDX-License-Identifier: Apache-2.0
# The common RR product opts in. Check the finished product identity in Android.mk
# because the common config can be inherited before PRODUCT_DEVICE is defined.
ifneq ($(TARGET_ENABLE_RR_PIXEL_AUDIO),false)
PRODUCT_PACKAGES += RRPixelEssentialsAudio
endif
ifneq ($(TARGET_ENABLE_RR_PIXEL_HAPTICS),false)
PRODUCT_PACKAGES += RRPixelEssentialsHaptics
endif
ifneq ($(TARGET_ENABLE_RR_PIXEL_AUTO_HBM),false)
PRODUCT_PACKAGES += RRPixelEssentialsAutoHbm
endif
ifneq ($(TARGET_ENABLE_RR_PIXEL_THERMALS),false)
PRODUCT_PACKAGES += RRPixelEssentialsThermals
endif
PRODUCT_PACKAGES += RRPixelEssentialsSmart5g
ifneq ($(TARGET_ENABLE_RR_PIXEL_NETWORK),false)
PRODUCT_PACKAGES += RRPixelEssentialsNetwork
endif
ifneq ($(TARGET_ENABLE_RR_PIXEL_INDICATORS),false)
PRODUCT_PACKAGES += RRPixelEssentialsIndicators
endif
ifneq ($(TARGET_ENABLE_RR_PIXEL_ADAPTIVE),false)
PRODUCT_PACKAGES += RRPixelEssentialsAdaptive
# Muzel already provides this domain in its BoardConfig. Only include the
# shared policy for other RR products with a locally staged runtime.
ifneq ($(filter rr_%,$(TARGET_PRODUCT)),)
ifeq ($(filter rr_mustang rr_blazer rr_frankel,$(TARGET_PRODUCT)),)
ifneq ($(wildcard vendor/pixel-essentials/haptics/local/$(patsubst rr_%,%,$(TARGET_PRODUCT))/google-haptics.zip),)
SYSTEM_EXT_PRIVATE_SEPOLICY_DIRS += vendor/pixel-essentials/haptics/sepolicy
endif
endif
endif
endif
ifneq ($(TARGET_ENABLE_RR_PIXEL_LIVE_TRANSLATE),false)
PRODUCT_PACKAGES += RRPixelEssentialsLiveTranslate
endif
PRODUCT_PACKAGES += RRPixelEssentialsBatteryShare
ifneq ($(TARGET_ENABLE_RR_PIXEL_SATURATION),false)
PRODUCT_PACKAGES += RRPixelEssentialsSaturation
# This app has its own system-UID SELinux domain so it can call SurfaceFlinger.
# Scope the policy to RR products; Android.mk still controls Pixel eligibility.
ifneq ($(filter rr_%,$(TARGET_PRODUCT)),)
SYSTEM_EXT_PRIVATE_SEPOLICY_DIRS += vendor/pixel-essentials/saturation/sepolicy
endif
endif
