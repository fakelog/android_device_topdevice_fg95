# SPDX-License-Identifier: Apache-2.0

include $(CLEAR_VARS)
LOCAL_MODULE := $(app)
LOCAL_MODULE_CLASS := APPS
LOCAL_MODULE_SUFFIX := $(COMMON_ANDROID_PACKAGE_SUFFIX)
LOCAL_PRIVILEGED_MODULE := true
LOCAL_CERTIFICATE := PRESIGNED
LOCAL_DEX_PREOPT := false
ifneq ($(filter $(fg95_system_ext_apps),$(app)),)
LOCAL_SYSTEM_EXT_MODULE := true
fg95_app_dir := blobs/gapps-gtv/system_ext/priv-app/$(app)
else
LOCAL_PRODUCT_MODULE := true
fg95_app_dir := blobs/gapps-gtv/product/priv-app/$(app)
endif
ifeq ($(app),TVLauncherXPrebuilt)
LOCAL_OVERRIDES_PACKAGES := TVLauncher TVRecommendations TVLauncherNoGMS TVRecommendationsNoGMS Catapult
else ifeq ($(app),SetupWraithPrebuilt)
LOCAL_OVERRIDES_PACKAGES := LineageSetupWizard Provision
endif
LOCAL_SRC_FILES := $(fg95_app_dir)/$(app).apk
# Do not realign or rewrite Google-signed APKs.
LOCAL_REPLACE_PREBUILT_APK_INSTALLED := $(LOCAL_PATH)/$(LOCAL_SRC_FILES)
LOCAL_PREBUILT_JNI_LIBS := $(addprefix $(fg95_app_dir)/,$(fg95_jni_$(app)))
include $(BUILD_PREBUILT)
