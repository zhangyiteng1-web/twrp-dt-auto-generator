#!/usr/bin/env python3
import os
import sys
import shutil
import subprocess

def run_cmd(cmd):
    return subprocess.check_call(cmd, shell=True)

def unpack_boot(boot_path, out_dir):
    if os.path.exists(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)

    # 使用abootimg解包标准Android boot.img
    run_cmd(f"abootimg -x {boot_path} {out_dir}/bootimg.cfg {out_dir}/zImage {out_dir}/initrd.img")

    # 解压ramdisk
    ramdisk_dir = os.path.join(out_dir, "ramdisk")
    os.makedirs(ramdisk_dir, exist_ok=True)
    run_cmd(f"cd {ramdisk_dir} && cpio -i -md < {out_dir}/initrd.img")

    # 提取dtb
    dtb_out = os.path.join(out_dir, "dtb")
    os.makedirs(dtb_out, exist_ok=True)
    run_cmd(f"dtc -I dtb -O dts {out_dir}/zImage -o {dtb_out}/device.dts")

    print(f"解包完成，输出目录: {out_dir}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python unpack_boot.py boot.img output_dir")
        sys.exit(1)
    unpack_boot(sys.argv[1], sys.argv[2])
