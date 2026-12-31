# SPDX-License-Identifier: Apache-2.0

ifeq ($(TARGET_DEVICE),fg95)
ifneq ($(filter PrebuiltGmsCorePano,$(PRODUCT_PACKAGES)),)
LOCAL_PATH := $(call my-dir)
include $(LOCAL_PATH)/blobs/gapps-gtv/modules.mk

$(foreach app,$(fg95_product_apps) $(fg95_system_ext_apps), \
    $(eval include $(LOCAL_PATH)/gapps-app.mk))
include $(LOCAL_PATH)/gboard.mk
endif
endif
