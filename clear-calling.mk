# SPDX-License-Identifier: Apache-2.0
# Included by vendor/rr/config/permissions/Android.mk after product selection.
# Pixel 7 and later phones, including A-series and Fold. No board aliases.
rr_cca_phones := panther cheetah lynx felix \
    shiba husky akita \
    tokay caiman komodo comet tegu \
    frankel blazer mustang rango stallion \
    cubs grizzly kodiak yogi

include vendor/pixel-essentials/pixel-gate.mk
TARGET_SUPPORTS_PIXEL_CLEAR_CALLING ?= true
ifeq ($(rr_pe_eligible),true)
ifeq ($(TARGET_SUPPORTS_PIXEL_CLEAR_CALLING),true)
ifneq ($(filter $(rr_cca_phones),$(TARGET_DEVICE)),)
rr_pixel_clear_calling := true
endif
endif
endif
rr_pe_eligible :=
rr_cca_phones :=
