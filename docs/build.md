# LineageOS 18.1 integration

## Source layout

- Device: `device/topdevice/fg95` (this repository, `lineage-18.1` branch).
- Lights, Memtrack and Health HALs: `hardware/mstar` (`android_hardware_mstar`, branch `lineage-18.1`). Keep the vendor `ILights/default` declaration and the AOSP Memtrack 1.0 and Health 2.1 services. Exclude the MediaTek Lights binary and init service, `memtrack.m7332.so` and `android.hardware.health@2.0-impl-2.1-mediatek.so` from the vendor prebuilts.
- Kernel: `kernel/topdevice/m7332`, from [OpenTVLabs/android_kernel_mstar_m7332](https://github.com/OpenTVLabs/android_kernel_mstar_m7332/tree/lineage-18.1) (`lineage-18.1` branch).
- Vendor: `vendor/topdevice/fg95`, actual authorized vendor inputs and makefiles.
- Android source: LineageOS `lineage-18.1`, including the ATV product recipes.

The tracked kernel defconfig is `arch/arm/configs/topdevice_m7332_defconfig`. The source profile declares ARM, raw Image and Clang r383902; it must be reconciled with the exact configuration of the working TV kernel. The build integration is not yet qualified.

## Product

Use `lineage_fg95-userdebug` for the diagnostics described below. The kernel is compiled from source.

The vendor makefiles are required. Boot and super are enabled, but this product does not build recovery or the bootloader. No stock Image or complete vendor.img is required as a build input.

Upstream reference: [LineageOS 18.1 kernel build rules](https://github.com/LineageOS/android_vendor_lineage/blob/lineage-18.1/build/tasks/kernel.mk).

## Optional Google TV Home, Google Setup Wizard and Google Play

For a local build, put these four unmodified files in one directory:

- [MindTheGapps-11.0.0-arm-ATV-20261128_212421.zip](https://github.com/MindTheGapps/11.0.0-arm-ATV/releases/tag/MindTheGapps-11.0.0-arm-ATV-20261128_212421)
- [TVLauncherXPrebuilt.apk](https://raw.githubusercontent.com/MindTheGapps/vendor_gapps_tv/fd3aa07ca49c4a22897075b69f5689cf7795a906/arm/proprietary/product/priv-app/TVLauncherXPrebuilt/TVLauncherXPrebuilt.apk)
- [privapp-permissions-atv-amati-product.xml](https://raw.githubusercontent.com/MindTheGapps/vendor_gapps_tv/fd3aa07ca49c4a22897075b69f5689cf7795a906/common/proprietary/product/etc/permissions/privapp-permissions-atv-amati-product.xml)
- [LatinIMEGoogleTvPrebuilt.apk](https://raw.githubusercontent.com/MindTheGapps/vendor_gapps_tv/fd3aa07ca49c4a22897075b69f5689cf7795a906/arm/proprietary/product/app/LatinIMEGoogleTvPrebuilt/LatinIMEGoogleTvPrebuilt.apk)

From the Android root, run `python3 device/topdevice/fg95/tools/prepare-gapps.py /path/to/downloads`
and `python3 device/topdevice/fg95/tools/prepare-gboard.py /path/to/downloads/LatinIMEGoogleTvPrebuilt.apk`.
The scripts verify SHA-256 hashes and prepare ignored local inputs. Do not redistribute them.
Google builds use Gboard for TV instead of LeanbackIME. Vanilla builds keep LeanbackIME.
Prepared builds default to Google TV Home, Google Setup Wizard, Play Store,
Play services, Google Services Framework, the authentication bridge and one-time initializer.
Google Setup Wizard replaces Lineage SetupWizard. Assistant and voice search are not included.
The Google build includes `FG95TvProfile`, a local single-user service for LauncherX
`1.0.858724980`. It does not create child profiles or switch accounts. Recheck the
Binder interface before updating LauncherX.

Set `FG95_GAPPS=false` for vanilla or `FG95_GAPPS=true` to require the prepared inputs.
Run preparation again when upgrading from the old `gapps-atv` layout. First-run setup is intended for an unprovisioned device.

## FG95 diagnostics and power

For USB logging set `FG95_BOOT_DIAGNOSTICS=true`, `FG95_USB_LOG=true` and
`FG95_ADB_PUBLIC_KEY` to the path of the diagnostic host's public ADB key.
This profile uses permissive SELinux and network debugging. Use only on a trusted network.
Place an empty `FG95.LOG` on a trusted FAT drive.
`DONE.TXT` marks the three boot snapshots. If Android mounts the drive, keep it connected
for ten minutes after detection for `TRACE.TXT`, rotated `events.txt` logs (about 4 MiB total) and `pwm.txt`.
Logs can contain private information. Do not publish them.

The factory power service remains the default. `FG95_MSTAR_POWER=true` selects the
experimental ARM32 MStar service instead. It requires the matching vendor makefiles,
the MStar PM driver with firmware read checks and suspend veto, and the factory
`libmi3.so` and `libmmdisp.so`. Suspend and wake are not qualified on hardware.
