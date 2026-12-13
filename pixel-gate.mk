# SPDX-License-Identifier: Apache-2.0
# Evaluate only after Android resolves the final product and manufacturer.
# These names match the Pixel display preset allowlist. Do not accept board aliases.
rr_pe_devices := \
    sailfish marlin walleye taimen \
    blueline crosshatch sargo bonito \
    flame coral sunfish bramble redfin \
    oriole raven bluejay panther cheetah lynx felix tangorpro \
    shiba husky akita tokay caiman komodo comet tegu \
    frankel blazer mustang rango stallion \
    cubs grizzly kodiak yogi

rr_pe_eligible := false
ifeq ($(words $(TARGET_DEVICE)),1)
ifneq ($(filter $(rr_pe_devices),$(TARGET_DEVICE)),)
ifeq ($(TARGET_PRODUCT),rr_$(TARGET_DEVICE))
ifeq ($(words $(PRODUCT_MANUFACTURER)),1)
ifneq ($(filter Google google GOOGLE,$(PRODUCT_MANUFACTURER)),)
rr_pe_eligible := true
endif
endif
endif
endif
endif
rr_pe_devices :=
