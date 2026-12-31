# SPDX-License-Identifier: Apache-2.0

include $(CLEAR_VARS)
LOCAL_MODULE := LatinIMEGoogleTvPrebuilt
LOCAL_MODULE_CLASS := APPS
LOCAL_MODULE_SUFFIX := $(COMMON_ANDROID_PACKAGE_SUFFIX)
LOCAL_PRODUCT_MODULE := true
LOCAL_CERTIFICATE := PRESIGNED
LOCAL_DEX_PREOPT := false
LOCAL_OVERRIDES_PACKAGES := LeanbackIME
LOCAL_SRC_FILES := blobs/gboard/$(LOCAL_MODULE).apk
ifeq ($(wildcard $(LOCAL_PATH)/$(LOCAL_SRC_FILES)),)
$(error Run python3 $(LOCAL_PATH)/tools/prepare-gboard.py $(LOCAL_MODULE).apk first)
endif
# The signed APK loads its uncompressed, page-aligned ARM libraries in place.
LOCAL_REPLACE_PREBUILT_APK_INSTALLED := $(LOCAL_PATH)/$(LOCAL_SRC_FILES)
include $(BUILD_PREBUILT)
