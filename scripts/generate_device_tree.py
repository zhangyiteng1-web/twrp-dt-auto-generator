#!/usr/bin/env python3
import os
import argparse

# TWRP设备树模板常量
DEVICE_MK_TPL = """
# TWRP Device Tree Auto Generated
DEVICE_PATH := device/{brand_lower}/{codename}

# For building with minimal manifest
ALLOW_MISSING_DEPENDENCIES := true

# Architecture
TARGET_ARCH := arm64
TARGET_ARCH_VARIANT := armv8-a
TARGET_CPU_ABI := arm64-v8a
TARGET_CPU_ABI2 :=
TARGET_CPU_VARIANT := generic

# Bootloader
TARGET_BOOTLOADER_BOARD_NAME := {codename}
TARGET_NO_BOOTLOADER := true

# Platform
TARGET_BOARD_PLATFORM := default
TARGET_BOARD_PLATFORM_GPU := qcom-adreno

# Kernel
BOARD_KERNEL_BASE := 0x00000000
BOARD_KERNEL_CMDLINE := {cmdline}
BOARD_KERNEL_PAGESIZE := 4096
BOARD_RAMDISK_OFFSET := 0x01000000
BOARD_KERNEL_TAGS_OFFSET := 0x00000100
BOARD_KERNEL_IMAGE_NAME := Image.gz-dtb
TARGET_KERNEL_CONFIG := {codename}_defconfig
TARGET_KERNEL_SOURCE := kernel/{brand_lower}/{codename}

# Partitions
BOARD_FLASH_BLOCK_SIZE := 131072
BOARD_BOOTIMAGE_PARTITION_SIZE := 67108864
BOARD_RECOVERYIMAGE_PARTITION_SIZE := 67108864
BOARD_SYSTEMIMAGE_PARTITION_SIZE := 3221225472
BOARD_USERDATAIMAGE_PARTITION_SIZE := 52848236544
BOARD_USERDATAIMAGE_FILE_SYSTEM_TYPE := ext4

# File system
TARGET_USERIMAGES_USE_EXT4 := true
TARGET_USERIMAGES_USE_F2FS := true

# TWRP Settings
TW_THEME := portrait_hdpi
RECOVERY_SDCARD_ON_DATA := true
TARGET_RECOVERY_PIXEL_FORMAT := RGBX_8888
TW_BRIGHTNESS_PATH := "/sys/class/leds/lcd-backlight/brightness"
TW_MAX_BRIGHTNESS := 2047
TW_DEFAULT_BRIGHTNESS := 1200
TW_INCLUDE_NTFS_3G := true
TW_EXCLUDE_DEFAULT_USB_INIT := true
TW_INPUT_BLACKLIST := "hbtp_vm"
TW_USE_TOOLBOX := true
"""

ANDROID_MK_TPL = """
LOCAL_PATH := $(call my-dir)

include $(CLEAR_VARS)
LOCAL_MODULE := twrp.fstab
LOCAL_MODULE_TAGS := optional
LOCAL_MODULE_CLASS := RECOVERY_EXECUTABLES
LOCAL_SRC_FILES := recovery/root/twrp.fstab
LOCAL_MODULE_PATH := $(TARGET_RECOVERY_ROOT_OUT)
include $(BUILD_PREBUILT)
"""

FSTAB_TPL = """
/boot           emmc        /dev/block/bootdevice/by-name/boot
/system         ext4        /dev/block/bootdevice/by-name/system
/system_ext     ext4        /dev/block/bootdevice/by-name/system_ext
/vendor         ext4        /dev/block/bootdevice/by-name/vendor
/data           f2fs        /dev/block/bootdevice/by-name/userdata    flags=encryptable
/cache          ext4        /dev/block/bootdevice/by-name/cache
"""

def generate_dt(unpack_dir, codename, brand, model, out_root):
    brand_lower = brand.lower()
    dt_root = os.path.join(out_root)
    os.makedirs(dt_root, exist_ok=True)

    # 解析bootimg.cfg提取cmdline
    boot_cfg = os.path.join(unpack_dir, "bootimg.cfg")
    cmdline = "androidboot.hardware=" + codename
    if os.path.exists(boot_cfg):
        with open(boot_cfg, "r", encoding="utf-8") as f:
            for line in f.readlines():
                if line.startswith("cmdline"):
                    cmdline = line.split("=",1)[1].strip()

    # 写入BoardConfig.mk (device.mk)
    device_mk_content = DEVICE_MK_TPL.format(
        codename=codename,
        brand_lower=brand_lower,
        cmdline=cmdline
    )
    with open(os.path.join(dt_root, "device.mk"), "w", encoding="utf-8") as f:
        f.write(device_mk_content)

    # Android.mk
    with open(os.path.join(dt_root, "Android.mk"), "w", encoding="utf-8") as f:
        f.write(ANDROID_MK_TPL)

    # 新建recovery/root目录放fstab
    rec_root = os.path.join(dt_root, "recovery", "root")
    os.makedirs(rec_root, exist_ok=True)
    with open(os.path.join(rec_root, "twrp.fstab"), "w", encoding="utf-8") as f:
        f.write(FSTAB_TPL)

    # BoardConfig.mk 空基础文件
    with open(os.path.join(dt_root, "BoardConfig.mk"), "w", encoding="utf-8") as f:
        f.write(f"# Auto generated BoardConfig for {codename}\ninclude device/{brand_lower}/{codename}/device.mk\n")

    # vendorsetup.sh (编译入口)
    vendor_setup = f'add_lunch_combo omni_{codename}-eng\n'
    with open(os.path.join(dt_root, "vendorsetup.sh"), "w", encoding="utf-8") as f:
        f.write(vendor_setup)

    print(f"TWRP设备树已生成至: {dt_root}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--unpack-path", required=True)
    parser.add_argument("--codename", required=True)
    parser.add_argument("--brand", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    generate_dt(args.unpack_path, args.codename, args.brand, args.model, args.output)
