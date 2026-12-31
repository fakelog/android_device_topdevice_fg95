# SPDX-License-Identifier: Apache-2.0

fg95_gapps_path := device/topdevice/fg95/blobs/gapps-gtv
FG95_GAPPS ?= $(if $(wildcard $(fg95_gapps_path)),true,false)
ifeq ($(FG95_GAPPS),true)
ifeq ($(wildcard $(fg95_gapps_path)),)
$(error Run device/topdevice/fg95/tools/prepare-gapps.py first)
endif

include $(fg95_gapps_path)/modules.mk
PRODUCT_PACKAGES += $(fg95_product_apps) $(fg95_system_ext_apps) LatinIMEGoogleTvPrebuilt
PRODUCT_PACKAGES += FG95TvProfile

PRODUCT_COPY_FILES += $(foreach file, \
    etc/permissions/privapp-permissions-atv-amati-product.xml \
    etc/permissions/privapp-permissions-atv-product.xml \
    etc/permissions/privapp-permissions-google-p.xml \
    etc/sysconfig/google-hiddenapi-package-whitelist.xml \
    etc/sysconfig/google.xml, \
    $(fg95_gapps_path)/product/$(file):$(TARGET_COPY_OUT_PRODUCT)/$(file))

PRODUCT_COPY_FILES += \
    device/topdevice/fg95/amati_experience.xml:$(TARGET_COPY_OUT_PRODUCT)/etc/sysconfig/amati_experience.xml \
    $(fg95_gapps_path)/system_ext/etc/permissions/privapp-permissions-google-se.xml:$(TARGET_COPY_OUT_SYSTEM_EXT)/etc/permissions/privapp-permissions-google-se.xml
endif
