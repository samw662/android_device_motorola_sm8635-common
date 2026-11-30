# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-License-Identifier: Apache-2.0

# Publish one matching OSS build as flat module files in these directories.
# Lists come from the independent CTWO scripts/config.json module_layout.
SM8635_MODULE_CONFIG := device/motorola/sm8635-common
BOARD_VENDOR_RAMDISK_KERNEL_MODULES := $(addprefix $(SM8635_KERNEL_PREBUILT_DIR)/vendor_ramdisk/,$(strip $(shell cat $(SM8635_MODULE_CONFIG)/modules.load.vendor_ramdisk)))
BOARD_VENDOR_KERNEL_MODULES := $(addprefix $(SM8635_KERNEL_PREBUILT_DIR)/vendor_dlkm/,$(strip $(shell cat $(SM8635_MODULE_CONFIG)/modules.vendor_dlkm)))
BOARD_SYSTEM_KERNEL_MODULES := $(addprefix $(SM8635_KERNEL_PREBUILT_DIR)/system_dlkm/,$(strip $(shell cat $(SM8635_MODULE_CONFIG)/modules.load.system_dlkm)))
BOARD_RECOVERY_KERNEL_MODULES := $(BOARD_VENDOR_RAMDISK_KERNEL_MODULES)

# Preserve policy ordering and repeated requests; Android emits basenames.
BOARD_VENDOR_KERNEL_MODULES_LOAD := $(strip $(shell cat $(SM8635_MODULE_CONFIG)/modules.load))
BOARD_SYSTEM_KERNEL_MODULES_LOAD := $(strip $(shell cat $(SM8635_MODULE_CONFIG)/modules.load.system_dlkm))
BOARD_VENDOR_RAMDISK_KERNEL_MODULES_LOAD := $(strip $(shell cat $(SM8635_MODULE_CONFIG)/modules.load.vendor_boot))
BOARD_VENDOR_RAMDISK_RECOVERY_KERNEL_MODULES_LOAD := $(strip $(shell cat $(SM8635_MODULE_CONFIG)/modules.load.recovery))
BOARD_RECOVERY_KERNEL_MODULES_LOAD := $(BOARD_VENDOR_RAMDISK_RECOVERY_KERNEL_MODULES_LOAD)
BOARD_VENDOR_KERNEL_MODULES_BLOCKLIST_FILE := $(SM8635_MODULE_CONFIG)/modules.blocklist.vendor
BOARD_VENDOR_RAMDISK_KERNEL_MODULES_BLOCKLIST_FILE := $(BOARD_VENDOR_KERNEL_MODULES_BLOCKLIST_FILE)
BOARD_RECOVERY_KERNEL_MODULES_BLOCKLIST_FILE := $(BOARD_VENDOR_KERNEL_MODULES_BLOCKLIST_FILE)
BOARD_SYSTEM_KERNEL_MODULES_BLOCKLIST_FILE := $(SM8635_MODULE_CONFIG)/modules.blocklist.system_dlkm
BOARD_VENDOR_KERNEL_MODULES_OPTIONS_FILE := $(SM8635_MODULE_CONFIG)/modules.options.vendor
