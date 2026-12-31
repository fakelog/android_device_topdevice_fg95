# LineageOS 18.1 integration

## Source layout

- Device: `device/topdevice/fg95` (this repository, `lineage-18.1` branch).
- Lights, Memtrack and Health HALs: `hardware/mstar` (`android_hardware_mstar`, branch `lineage-18.1`). Keep the vendor `ILights/default` declaration and the AOSP Memtrack 1.0 and Health 2.1 services. Exclude the MediaTek Lights binary and init service, `memtrack.m7332.so` and `android.hardware.health@2.0-impl-2.1-mediatek.so` from the vendor prebuilts.
- Kernel: `kernel/topdevice/m7332`, from [OpenTVLabs/android_kernel_mstar_m7332](https://github.com/OpenTVLabs/android_kernel_mstar_m7332/tree/lineage-18.1) (`lineage-18.1` branch).
- Vendor: `vendor/topdevice/fg95`, actual authorized vendor inputs and makefiles.
- Android source: LineageOS `lineage-18.1`, including the ATV product recipes.

The tracked kernel defconfig is `arch/arm/configs/topdevice_m7332_defconfig`. The source profile declares ARM, raw Image and Clang r383902; it must be reconciled with the exact configuration of the working TV kernel. The build integration is not yet qualified.

## Product

The product is `lineage_fg95-user`. The first targets for development are the Android system and vendor image builds, with kernel compilation from source configured separately. Do not use a generic phone-product configuration for this TV.

The vendor makefiles are required, not silently optional. Boot packaging, recovery, super and OTA output are intentionally disabled pending validation. No stock Image or complete vendor.img is required as a build input.

No build, hardware test or flash of this product has been performed.

Upstream reference: [LineageOS 18.1 kernel build rules](https://github.com/LineageOS/android_vendor_lineage/blob/lineage-18.1/build/tasks/kernel.mk).

## Optional Google TV Home, Google Setup Wizard and Google Play

For a local build, put these three unmodified files in one directory:

- [MindTheGapps-11.0.0-arm-ATV-20261128_212421.zip](https://github.com/MindTheGapps/11.0.0-arm-ATV/releases/tag/MindTheGapps-11.0.0-arm-ATV-20261128_212421)
- [TVLauncherXPrebuilt.apk](https://raw.githubusercontent.com/MindTheGapps/vendor_gapps_tv/fd3aa07ca49c4a22897075b69f5689cf7795a906/arm/proprietary/product/priv-app/TVLauncherXPrebuilt/TVLauncherXPrebuilt.apk)
- [privapp-permissions-atv-amati-product.xml](https://raw.githubusercontent.com/MindTheGapps/vendor_gapps_tv/fd3aa07ca49c4a22897075b69f5689cf7795a906/common/proprietary/product/etc/permissions/privapp-permissions-atv-amati-product.xml)

From the Android root, run `python3 device/topdevice/fg95/tools/prepare-gapps.py /path/to/downloads`.
The script verifies SHA-256 hashes and prepares ignored local inputs. Do not redistribute them.
Prepared builds default to Google TV Home, Google Setup Wizard, Play Store,
Play services, Google Services Framework, the authentication bridge and one-time initializer.
Google Setup Wizard replaces Lineage SetupWizard. Assistant and voice search are not included.

Set `FG95_GAPPS=false` for vanilla or `FG95_GAPPS=true` to require the prepared inputs.
Run preparation again when upgrading from the old `gapps-atv` layout. First-run setup is intended for an unprovisioned device.
