# TWRP Device Tree Auto Generator
通过 GitHub Actions，输入 Boot.img 直链，全自动生成可用于编译 TWRP 的设备树。

## 使用方法
1. Fork 本仓库到你的 GitHub 账号
2. 进入仓库页面 → Actions → 选择 `Auto Generate TWRP Device Tree From Boot Image URL`
3. 点击 **Run workflow**，填写参数：
   - boot_url：boot.img 公开直链地址（必须HTTPS可直接下载）
   - device_codename：设备代号（如raphael、lmi）
   - brand_name：手机品牌
   - model_name：机型名称
4. 等待Action运行结束，在 Artifacts 中下载打包好的设备树压缩包

## 后续编译TWRP步骤
1. 解压下载的 `twrp_dt_xxx.tar.gz`
2. 将文件夹放入 `device/品牌/设备代号` 路径
3. 在TWRP编译源码根目录执行：
   ```bash
   source build/envsetup.sh
   lunch omni_代号-eng
   mka recoveryimage
