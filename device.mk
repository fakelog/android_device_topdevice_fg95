# SPDX-License-Identifier: Apache-2.0

PRODUCT_SHIPPING_API_LEVEL := 30
PRODUCT_SYSTEM_DEFAULT_PROPERTIES += \
    ro.radio.noril=true \
    ro.hdmi.device_type=0 \
    ro.config.media_vol_steps=100 \
    ro.config.media_vol_default=20

DEVICE_PACKAGE_OVERLAYS += device/topdevice/fg95/overlay

PRODUCT_USE_DYNAMIC_PARTITIONS := true
PRODUCT_USE_DYNAMIC_PARTITION_SIZE := true

# Assemble system and vendor from their respective build-time inputs.
# Product/system_ext are embedded in the system logical partition.
PRODUCT_BUILD_SYSTEM_IMAGE := true
PRODUCT_BUILD_SYSTEM_OTHER_IMAGE := false
PRODUCT_BUILD_VENDOR_IMAGE := true
PRODUCT_BUILD_PRODUCT_IMAGE := false
PRODUCT_BUILD_SYSTEM_EXT_IMAGE := false
PRODUCT_BUILD_ODM_IMAGE := false
PRODUCT_BUILD_CACHE_IMAGE := true
PRODUCT_BUILD_USERDATA_IMAGE := true

PRODUCT_BUILD_RAMDISK_IMAGE := true
PRODUCT_BUILD_BOOT_IMAGE := true
PRODUCT_BUILD_RECOVERY_IMAGE := false
PRODUCT_BUILD_SUPER_PARTITION := true

PRODUCT_PACKAGES += \
    MStarParts \
    android.hardware.health@2.1-impl.mstar \
    android.hardware.lights-service.mstar \
    memtrack.m7332 \
    init_vendor \
    libaudiopolicyengineconfigurable \
    libpolicy-subsystem

PRODUCT_COPY_FILES += \
    device/topdevice/fg95/init.fg95.backlight.rc:$(TARGET_COPY_OUT_SYSTEM)/etc/init/init.fg95.backlight.rc

ifeq ($(TARGET_BUILD_VARIANT):$(FG95_BOOT_DIAGNOSTICS),userdebug:true)
ifneq ($(strip $(WITH_ADB_INSECURE)),)
$(error FG95 diagnostics require authenticated ADB)
endif
ifeq ($(strip $(FG95_ADB_PUBLIC_KEY)),)
$(error Set FG95_ADB_PUBLIC_KEY to the diagnostic host's adbkey.pub)
endif
PRODUCT_ADB_KEYS := $(FG95_ADB_PUBLIC_KEY)
PRODUCT_SYSTEM_DEFAULT_PROPERTIES += ro.logd.kernel=true
ifeq ($(FG95_USB_LOG),true)
PRODUCT_SYSTEM_DEFAULT_PROPERTIES += persist.sys.usb.config=none
PRODUCT_COPY_FILES += \
    device/topdevice/fg95/init.fg95.usblog.rc:$(TARGET_COPY_OUT_SYSTEM)/etc/init/init.fg95.usblog.rc \
    device/topdevice/fg95/fg95-usblog.sh:$(TARGET_COPY_OUT_SYSTEM)/etc/fg95-usblog.sh
else
PRODUCT_SYSTEM_DEFAULT_PROPERTIES += persist.sys.usb.config=adb
endif
PRODUCT_COPY_FILES += \
    device/topdevice/fg95/init.fg95.diagnostics.rc:$(TARGET_COPY_OUT_SYSTEM)/etc/init/init.fg95.diagnostics.rc
endif

# The external vendor module declarations must describe the real HALs,
# configuration and services. They may include authorized proprietary
# components; a prebuilt complete vendor.img is not used.
FG95_VENDOR_PATH ?= vendor/topdevice/fg95
PRODUCT_COPY_FILES += \
    $(FG95_VENDOR_PATH)/config/etc/fstab.m7332:$(TARGET_COPY_OUT_RAMDISK)/fstab.m7332
$(call inherit-product, $(FG95_VENDOR_PATH)/fg95-vendor.mk)
