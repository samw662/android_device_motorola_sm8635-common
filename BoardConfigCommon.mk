#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

# Architecture
TARGET_ARCH := arm64
TARGET_ARCH_VARIANT := armv8-2a-dotprod
TARGET_CPU_ABI := arm64-v8a
TARGET_CPU_VARIANT := generic
TARGET_CPU_VARIANT_RUNTIME := kryo300

# Platform
TARGET_NO_BOOTLOADER := true
TARGET_BOARD_PLATFORM := pineapple
BOARD_USES_QCOM_HARDWARE := true

# Kiwi uses the Qualcomm nl80211 driver command backend.
BOARD_WLAN_DEVICE := qcwcn
BOARD_HOSTAPD_DRIVER := NL80211
BOARD_HOSTAPD_PRIVATE_LIB := lib_driver_cmd_qcwcn
BOARD_WPA_SUPPLICANT_DRIVER := NL80211
BOARD_WPA_SUPPLICANT_PRIVATE_LIB := lib_driver_cmd_qcwcn
BOARD_WPA_SUPPLICANT_PRIVATE_LIB_EVENT := ON
WIFI_FEATURE_HOSTAPD_11AX := true
WIFI_FEATURE_SUPPLICANT_11AX := true
WIFI_HIDL_UNIFIED_SUPPLICANT_SERVICE_RC_ENTRY := true
WPA_SUPPLICANT_VERSION := VER_0_8_X

# Pineapple audio uses in-process HIDL PAL and AGM.
AUDIO_FEATURE_ENABLED_AGM_HIDL := true
AUDIO_FEATURE_ENABLED_PAL_HIDL := true
AUDIO_FEATURE_ENABLED_LSM_HIDL := false
BOARD_SUPPORTS_OPENSOURCE_STHAL := true
BOARD_SUPPORTS_SOUND_TRIGGER := true

# Independently built kernel and matching module artifacts.
TARGET_KERNEL_SOURCE := kernel/motorola/sm8635
# Lineage requires a configuration when the kernel source exists, even when
# selecting a prebuilt; CTWO appends its device fragment after this list.
TARGET_KERNEL_CONFIG := gki_defconfig vendor/pineapple_GKI.config
SM8635_KERNEL_PREBUILT_DIR := device/motorola/sm8635-common/kernel-prebuilt
TARGET_PREBUILT_KERNEL := $(SM8635_KERNEL_PREBUILT_DIR)/Image
TARGET_FORCE_PREBUILT_KERNEL := true
BOARD_INCLUDE_DTB_IN_BOOTIMG := true
BOARD_PREBUILT_DTBIMAGE_DIR := $(SM8635_KERNEL_PREBUILT_DIR)/dtb
BOARD_PREBUILT_DTBOIMAGE := $(SM8635_KERNEL_PREBUILT_DIR)/dtbo.img
# Checked-in placement and load policy; artifacts are published separately.
include device/motorola/sm8635-common/KernelModules.mk

# Boot images
BOARD_KERNEL_IMAGE_NAME := Image
BOARD_KERNEL_BASE := 0x00000000
BOARD_KERNEL_CMDLINE += bootconfig
# KGSL firmware is available on the modem firmware partition and in vendor.
BOARD_KERNEL_CMDLINE += firmware_class.path=/vendor/firmware_mnt/image,/vendor/firmware
BOARD_BOOTCONFIG += \
    androidboot.hardware=qcom \
    androidboot.memcg=1 \
    androidboot.usbcontroller=a600000.dwc3
BOARD_KERNEL_PAGESIZE := 4096
BOARD_BOOT_HEADER_VERSION := 4
BOARD_INIT_BOOT_HEADER_VERSION := 4
BOARD_MKBOOTIMG_ARGS += --header_version $(BOARD_BOOT_HEADER_VERSION)
BOARD_MKBOOTIMG_INIT_ARGS += --header_version $(BOARD_INIT_BOOT_HEADER_VERSION)
BOARD_USES_GENERIC_KERNEL_IMAGE := true
BOARD_RAMDISK_USE_LZ4 := true
BOARD_EXCLUDE_KERNEL_FROM_RECOVERY_IMAGE := true

# A/B updates
AB_OTA_UPDATER := true
AB_OTA_PARTITIONS += \
    boot \
    dtbo \
    init_boot \
    product \
    recovery \
    system \
    system_dlkm \
    system_ext \
    vbmeta \
    vbmeta_system \
    vendor \
    vendor_boot \
    vendor_dlkm

# Verified boot: stock chains system and system_ext through vbmeta_system.
# Release builds must supply appropriate keys and rollback indexes.
BOARD_AVB_ENABLE := true
BOARD_AVB_VBMETA_SYSTEM := system system_ext
BOARD_AVB_VBMETA_SYSTEM_KEY_PATH ?= $(BOARD_AVB_KEY_PATH)
BOARD_AVB_VBMETA_SYSTEM_ALGORITHM ?= $(BOARD_AVB_ALGORITHM)
BOARD_AVB_VBMETA_SYSTEM_ROLLBACK_INDEX_LOCATION := 2

# Common device manifest; service packages contribute their fragments.
DEVICE_MANIFEST_FILE += device/motorola/sm8635-common/vintf/manifest.xml
DEVICE_MANIFEST_FILE += device/motorola/sm8635-common/vintf/radio_manifest.xml
DEVICE_MANIFEST_FILE += device/motorola/sm8635-common/vintf/dpm_manifest.xml
DEVICE_FRAMEWORK_COMPATIBILITY_MATRIX_FILE += \
    hardware/qcom-caf/common/vendor_framework_compatibility_matrix.xml \
    hardware/motorola/vintf/device_framework_matrix.xml \
    device/motorola/sm8635-common/vintf/audio_framework_matrix.xml \
    device/motorola/sm8635-common/vintf/camera_framework_matrix.xml
DEVICE_MATRIX_FILE += hardware/qcom-caf/common/compatibility_matrix.xml

# Vendor identities for init and generated passwd/group files.
TARGET_FS_CONFIG_GEN += device/motorola/sm8635-common/config.fs

# Filesystems: stock read-only logical partitions use EROFS.
BOARD_SYSTEMIMAGE_FILE_SYSTEM_TYPE := erofs
BOARD_SYSTEM_EXTIMAGE_FILE_SYSTEM_TYPE := erofs
BOARD_PRODUCTIMAGE_FILE_SYSTEM_TYPE := erofs
BOARD_VENDORIMAGE_FILE_SYSTEM_TYPE := erofs
TARGET_USERIMAGES_USE_EXT4 := true
TARGET_USERIMAGES_USE_F2FS := true
BOARD_USERDATAIMAGE_FILE_SYSTEM_TYPE := f2fs
TARGET_RECOVERY_FSTAB := device/motorola/sm8635-common/init/fstab.qcom
# Match stock DLKM compression: LZ4 vendor, uncompressed system.
BOARD_EROFS_COMPRESSOR := lz4
BOARD_EROFS_PCLUSTER_SIZE := 4096
BOARD_SYSTEM_DLKMIMAGE_EROFS_COMPRESSOR := none

# Partition output paths
BOARD_USES_METADATA_PARTITION := true
BOARD_SYSTEM_DLKMIMAGE_FILE_SYSTEM_TYPE := erofs
BOARD_VENDOR_DLKMIMAGE_FILE_SYSTEM_TYPE := erofs
TARGET_COPY_OUT_ODM := vendor/odm
TARGET_COPY_OUT_PRODUCT := product
TARGET_COPY_OUT_SYSTEM_DLKM := system_dlkm
TARGET_COPY_OUT_SYSTEM_EXT := system_ext
TARGET_COPY_OUT_VENDOR := vendor
TARGET_COPY_OUT_VENDOR_DLKM := vendor_dlkm

# SELinux: platform selector chooses sm8650 policy for pineapple.
include device/qcom/sepolicy_vndr/SEPolicy.mk
include hardware/motorola/sepolicy/qti/SEPolicy.mk
include device/lineage/sepolicy/common/sepolicy.mk
BOARD_VENDOR_SEPOLICY_DIRS += device/motorola/sm8635-common/sepolicy/vendor
# Debug variants inherit Qualcomm's Diag domain and contexts.
ifeq ($(TARGET_BUILD_VARIANT),user)
BOARD_VENDOR_SEPOLICY_DIRS += device/motorola/sm8635-common/sepolicy/vendor_user
endif

# Shared graphics driver selection.
TARGET_VENDOR_PROP += device/motorola/sm8635-common/vendor.prop
TARGET_SYSTEM_EXT_PROP += device/motorola/sm8635-common/system_ext.prop

# Generated proprietary board configuration
include vendor/motorola/sm8635-common/BoardConfigVendor.mk
