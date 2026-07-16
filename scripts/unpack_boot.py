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

    # 强制优先 magiskboot 解包，兼容性远强于 abootimg
    print(f"使用 magiskboot 解包 {boot_path}")
    try:
        run_cmd(f"magiskboot unpack {boot_path} {out_dir}/")
    except Exception as e:
        print(f"magiskboot 解包失败，尝试 abootimg 备选方案: {e}")
        run_cmd(f"abootimg -x {boot_path} {out_dir}/bootimg.cfg {out_dir}/zImage {out_dir}/initrd.img")

    # 解压 ramdisk，先判断文件是否存在
    ramdisk_file = os.path.join(out_dir, "initrd.img")
    ramdisk_dir = os.path.join(out_dir, "ramdisk")
    if os.path.exists(ramdisk_file):
        os.makedirs(ramdisk_dir, exist_ok=True)
        print("开始解压 ramdisk")
        try:
            run_cmd(f"cd {ramdisk_dir} && cpio -i -md < {ramdisk_file}")
        except Exception as e:
            print(f"ramdisk 解压失败，跳过: {e}")
    else:
        print("未检测到独立 initrd.img，跳过 ramdisk 解压步骤")

    # DTB 解析容错
    dtb_file = os.path.join(out_dir, "dtb")
    dtb_dts_out = os.path.join(out_dir, "device.dts")
    dtc_bin = shutil.which("dtc")
    if dtc_bin and os.path.exists(dtb_file):
        try:
            run_cmd(f"{dtc_bin} -I dtb -O dts {dtb_file} -o {dtb_dts_out}")
            print("DTB 转 DTS 完成")
        except Exception as e:
            print(f"DTB 解析失败，跳过: {e}")
    else:
        print("无可用 DTB 文件或 dtc 工具，跳过DTS转换")

    print(f"Boot 解包流程执行完毕，输出目录: {out_dir}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python unpack_boot.py boot.img output_dir")
        sys.exit(1)
    unpack_boot(sys.argv[1], sys.argv[2])
