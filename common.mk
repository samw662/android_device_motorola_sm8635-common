#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

# Shared Qualcomm definitions and firmware filesystem links.
$(call inherit-product, hardware/qcom-caf/common/common.mk)

# Widevine uses the stock vendor APEX and inherited OEMCrypto linker export.
# ClearKey owns only the AOSP software DRM instance.
PRODUCT_PACKAGES += \
    android.hardware.drm-service.clearkey

# Dynamically loaded by the stock TSA HDCP backend.
PRODUCT_PACKAGES += libqdutils

# Source audio service, Pineapple primary HAL and its dynamically loaded modules.
PRODUCT_PACKAGES += \
    android.hardware.audio.service \
    android.hardware.audio@7.1-impl \
    android.hardware.audio.effect@7.0-impl \
    android.hardware.soundtrigger@2.3-impl \
    audio.primary.pineapple \
    audio.r_submix.default \
    audio.usb.default \
    audioadsprpcd \
    lib_bt_aptx \
    lib_bt_ble \
    lib_bt_bundle \
    libagm_compress_plugin \
    libagm_mixer_plugin \
    libagm_pcm_plugin \
    libaudiochargerlistener \
    libbundlewrapper \
    libcustomva_intf \
    libdownmix \
    libdynproc \
    libeffectproxy \
    libhfp_pal \
    libhotword_intf \
    libldnhncr \
    libqcompostprocbundle \
    libqcomvisualizer \
    libqcomvoiceprocessing \
    libreverbwrapper \
    libvisualizer \
    sound_trigger.primary.pineapple \
    vendor_bt_firmware_mountpoint \
    vendor_dsp_mountpoint \
    vendor_firmware_mnt_mountpoint

$(call soong_config_set_bool,android_hardware_audio,run_64bit,true)

PRODUCT_COPY_FILES += \
    device/motorola/sm8635-common/init/init.qti.media.rc:$(TARGET_COPY_OUT_VENDOR)/etc/init/init.qti.media.rc \
    device/motorola/sm8635-common/init/cnd.rc:$(TARGET_COPY_OUT_VENDOR)/etc/init/cnd.rc

# PAL client used by the Qualcomm audio Codec2 hardware components.
PRODUCT_PACKAGES += libpalclient

# Generic first-stage ramdisk and emulated storage requirements.
$(call inherit-product, $(SRC_TARGET_DIR)/product/generic_ramdisk.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/emulated_storage.mk)

# Virtual A/B devices with a separate vendor_boot partition.
$(call inherit-product, $(SRC_TARGET_DIR)/product/virtual_ab_ota/compression.mk)
PRODUCT_USE_DYNAMIC_PARTITIONS := true

PRODUCT_PACKAGES += \
    android.hardware.graphics.mapper@4.0-impl-qti-display \
    vendor.qti.hardware.display.allocator-service \
    vendor.qti.hardware.display.composer-service \
    vendor.qti.hardware.display.demura-service \
    android.hardware.boot-service.qti \
    android.hardware.boot-service.qti.recovery \
    init.sm8635.rc \
    init.qcril.rc \
    init.qcril.mbn.sh \
    init.qti.display_boot.rc \
    init.qti.display_boot.sh \
    toolbox_vendor \
    android.hardware.hardware_keystore_V3.xml \
    sm8635_kiwi_WCNSS_prc_cfg_ini_symlink \
    sm8635_kiwi_WCNSS_qcom_cfg_ini_symlink \
    sm8635_kiwi_wlan_mac_bin_symlink \
    update_engine \
    update_engine_sideload \
    update_verifier

# Qualcomm display sources use DRM and the gralloc 4 mapper.
$(call soong_config_set_bool,qtidisplay,drmpp,true)
$(call soong_config_set_bool,qtidisplay,gralloc4,true)
$(call soong_config_set_bool,qtidisplay,default,true)

PRODUCT_COPY_FILES += \
    device/motorola/sm8635-common/init/qseecom-start.sh:$(TARGET_COPY_OUT_VENDOR)/etc/qseecom-start.sh

# Common source namespaces; provider-specific namespaces are added with their HALs.
PRODUCT_SOONG_NAMESPACES += \
    device/motorola/sm8635-common \
    hardware/qcom-caf/bootctrl \
    hardware/qcom-caf/sm8650 \
    hardware/qcom-caf/wlan/qcwcn \
    hardware/motorola

PRODUCT_PACKAGES += \
    hostapd \
    wpa_supplicant \
    wpa_supplicant.conf

PRODUCT_COPY_FILES += \
    device/motorola/sm8635-common/init/cnss.rc:$(TARGET_COPY_OUT_VENDOR)/etc/init/cnss.rc

# Privileged permissions for the Qualcomm Radio clients.
PRODUCT_COPY_FILES += \
    device/motorola/sm8635-common/configs/permissions/privapp-permissions-qti-radio.xml:$(TARGET_COPY_OUT_SYSTEM_EXT)/etc/permissions/privapp-permissions-qti-radio.xml \
    device/motorola/sm8635-common/configs/permissions/qti-ims-uce-libraries.xml:$(TARGET_COPY_OUT_SYSTEM_EXT)/etc/permissions/qti-ims-uce-libraries.xml

PRODUCT_PACKAGES += Sm8635ImsTelephonyOverlay Sm8635IwlanFrameworksOverlay
PRODUCT_PACKAGES += CneApp.libvndfwk_detect_jni.qti_vendor_symlink

PRODUCT_COPY_FILES += \
    device/motorola/sm8635-common/init/dpm.rc:$(TARGET_COPY_OUT_VENDOR)/etc/init/dpm.rc

# Qualcomm's SM8650 IPACM supplies the AIDL offload service and its manifest.
PRODUCT_PACKAGES += ipacm

PRODUCT_COPY_FILES += \
    device/motorola/sm8635-common/init/init.mobile_data.rc:$(TARGET_COPY_OUT_VENDOR)/etc/init/init.mobile_data.rc

# Basic hardware features present in the stock product.
PRODUCT_COPY_FILES += \
    frameworks/native/data/etc/handheld_core_hardware.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/handheld_core_hardware.xml \
    frameworks/native/data/etc/android.hardware.audio.low_latency.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.audio.low_latency.xml \
    frameworks/native/data/etc/android.hardware.bluetooth.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.bluetooth.xml \
    frameworks/native/data/etc/android.hardware.bluetooth_le.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.bluetooth_le.xml \
    frameworks/native/data/etc/android.hardware.telephony.ims.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.telephony.ims.xml \
    frameworks/native/data/etc/android.hardware.usb.accessory.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.usb.accessory.xml \
    frameworks/native/data/etc/android.hardware.usb.host.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.usb.host.xml \
    frameworks/native/data/etc/android.hardware.wifi.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.wifi.xml \
    frameworks/native/data/etc/android.hardware.wifi.direct.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.wifi.direct.xml

# Expose the stock Adreno OpenCL loader to applications.
PRODUCT_COPY_FILES += \
    device/motorola/sm8635-common/configs/public.libraries.txt:$(TARGET_COPY_OUT_VENDOR)/etc/public.libraries.txt

# Stock system loader reads this blocklist from vendor_dlkm.
PRODUCT_COPY_FILES += \
    device/motorola/sm8635-common/modules.blocklist.system_dlkm:$(TARGET_COPY_OUT_VENDOR_DLKM)/lib/modules/system_dlkm.modules.blocklist

# Install the same storage and encryption policy for first stage and vold.
PRODUCT_COPY_FILES += \
    device/motorola/sm8635-common/init/fstab.qcom:$(TARGET_COPY_OUT_VENDOR_RAMDISK)/first_stage_ramdisk/fstab.qcom \
    device/motorola/sm8635-common/init/fstab.qcom:$(TARGET_COPY_OUT_VENDOR)/etc/fstab.qcom \
    device/motorola/sm8635-common/init/ueventd.rc:$(TARGET_COPY_OUT_VENDOR)/etc/ueventd.rc

# Storage and virtual A/B properties are supplied by the inherited products.

# Generated proprietary product configuration.
$(call inherit-product, vendor/motorola/sm8635-common/sm8635-common-vendor.mk)

# Complete the inherited MPSS RFS links with stock FSG lookup paths.
PRODUCT_PACKAGES += \
    sm8635_rfs_msm_mpss_readonly_fsg_symlink \
    sm8635_rfs_msm_mpss_readonly_vendor_fsg_symlink

# Platform AIDL subsystems (Health, Lights, Power, Sensors, Thermal, Vibrator)
PRODUCT_PACKAGES += \
    android.hardware.health-service.qti \
    android.hardware.health-service.qti_recovery \
    android.hardware.lights-service.qti \
    android.hardware.power-service \
    android.hardware.sensors-service.multihal \
    android.hardware.thermal-service.qti \
    libsensorndkbridge \
    vendor.qti.hardware.vibrator.service

PRODUCT_COPY_FILES += \
    frameworks/native/data/etc/android.hardware.sensor.accelerometer.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.sensor.accelerometer.xml \
    frameworks/native/data/etc/android.hardware.sensor.compass.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.sensor.compass.xml \
    frameworks/native/data/etc/android.hardware.sensor.gyroscope.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.sensor.gyroscope.xml \
    frameworks/native/data/etc/android.hardware.sensor.light.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.sensor.light.xml \
    frameworks/native/data/etc/android.hardware.sensor.proximity.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.sensor.proximity.xml \
    frameworks/native/data/etc/android.hardware.sensor.stepcounter.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.sensor.stepcounter.xml \
    frameworks/native/data/etc/android.hardware.sensor.stepdetector.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.sensor.stepdetector.xml \
    frameworks/native/data/etc/android.hardware.nfc.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.nfc.xml \
    frameworks/native/data/etc/android.hardware.nfc.hce.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.nfc.hce.xml \
    frameworks/native/data/etc/android.hardware.nfc.hcef.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.nfc.hcef.xml

# NFC base packages
PRODUCT_PACKAGES += \
    NfcNci \
    Tag \
    SecureElement
