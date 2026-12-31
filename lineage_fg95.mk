# SPDX-License-Identifier: Apache-2.0

# Use the qualified board display mode rather than forcing a generic mode.
TARGET_ATV_RES_FORCE := false

# Official Android 11 TV framework and application layers.
# Include directly so the ATV package list can be filtered for this board.
include device/google/atv/products/atv_system.mk
PRODUCT_PACKAGES := $(filter-out Bluetooth,$(PRODUCT_PACKAGES))
PRODUCT_PROPERTY_OVERRIDES += atv.setup.bt_remote_pairing=false
PRODUCT_PACKAGE_OVERLAYS += device/topdevice/fg95/overlay-product
$(call inherit-product, device/google/atv/products/atv_system_ext.mk)
$(call inherit-product, device/google/atv/products/atv_product.mk)
$(call inherit-product, vendor/lineage/config/common_tv.mk)
$(call inherit-product, device/topdevice/fg95/device.mk)
include device/topdevice/fg95/gapps.mk

PRODUCT_NAME := lineage_fg95
PRODUCT_DEVICE := fg95
PRODUCT_BRAND := Topdevice
PRODUCT_MANUFACTURER := Topdevice
PRODUCT_MODEL := TDTV50BS06U
PRODUCT_CHARACTERISTICS := tv
