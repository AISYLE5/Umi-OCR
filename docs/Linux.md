# Linux 安装与运行

## 便携版

下载 [Umi-OCR_v3.1.0_linux_x64.tar.gz](https://github.com/AISYLE5/Umi-OCR/releases/download/v3.1.0/Umi-OCR_v3.1.0_linux_x64.tar.gz)。完整解压后运行 `Umi-OCR.sh`。

```sh
tar -xzf Umi-OCR_v3.1.0_linux_x64.tar.gz
cd Umi-OCR_v3.1.0_linux_x64
./Umi-OCR.sh
```

**便携包不含任何模型。** 首次启动时分别选择检测模型和识别模型，点击「下载并启用」。安装完成后即可离线识别。模型大小、切换和卸载方法见[模型指南](https://github.com/AISYLE5/Umi-OCR/blob/main/docs/models.md)。

请使用支持执行权限的本地文件系统。移动时保留整个文件夹，移动后重新创建快捷方式。需要正常的 Linux 图形桌面、系统字体和图形驱动。在 Wayland 下使用桌面自带的 XWayland 和截图门户。此包针对 Ubuntu 26.04 x86_64 构建，其他发行版的系统库兼容性可能不同。

## 截图和命令行

- **X11** 使用应用内框选，默认按 Alt+C 截图，按 Alt+V 粘贴图片。支持重复截取同一区域。
- **Wayland** 在 Ubuntu 26.04 GNOME 上，点击「屏幕截图」后直接进入系统选区。拖动框选，按 Enter 确认本次截图，按 Esc 取消。确认后系统会将截图保存在图片目录，Umi-OCR 自动读取并识别。其他桌面可能会额外提示授权。自动按坐标截图和重复框选不可用。若全局热键无效，可以在系统快捷键中绑定 `/完整路径/Umi-OCR.sh --screenshot`，也可用系统截图后粘贴图片。
- **虚拟机** 如果界面黑屏，尝试 `QT_QUICK_BACKEND=software ./Umi-OCR.sh`。无托盘时可用 `./Umi-OCR.sh --show` 恢复窗口。

命令行与桌面共用一个应用实例，需在图形会话中使用。文件参数建议传绝对路径。使用命令行时请保留本地服务。以下示例使用便携版，源码版请把 `./Umi-OCR.sh` 换成 `./dev-tools/linux/Umi-OCR.sh`。

```sh
./Umi-OCR.sh --path "$HOME/Pictures/sample.png"
./Umi-OCR.sh --clipboard
./Umi-OCR.sh --quit
```

## WebGPU 推理

默认使用 CPU。硬件加速需要系统提供兼容的 Vulkan 显卡驱动。检测和识别模型使用 [ONNX Runtime 原生 WebGPU 插件](https://onnxruntime.ai/docs/execution-providers/WebGPU-ExecutionProvider.html)，无需浏览器或网络。界面渲染器设置不影响 OCR 推理。

在「全局设置 → 文字识别 → 推理设备」选择 **WebGPU · 自动选择**，或直接选择具体的 Vulkan 设备。独立显卡和集成显卡属于物理显卡，虚拟显卡及软件渲染器分别标注。例如 `WebGPU · 软件渲染 · llvmpipe` 使用 CPU 执行图形计算。更换显卡或更新驱动后重新启动应用刷新列表。

自动模式先尝试独立显卡，再尝试集成显卡，同类显卡按 Vulkan 枚举顺序尝试。初始化或推理失败时会换到下一张卡重试。没有可用的物理显卡时使用 CPU。软件渲染器、虚拟显卡和类型未知的设备仅可手动选择。

手动模式按设备标识保存偏好，识别前核对设备身份。指定设备不可用时直接回退 CPU。多卡环境使用 Mesa 设备选择层，仅在当前 OCR 子进程内生效。回退不会改写设备偏好。截图历史中的 `WebGPU` 或 `CPU` 表示本次实际使用的推理后端。

### 虚拟机验证结果

在 VirtualBox 的 Ubuntu 26.04 GNOME 虚拟机中，Vulkan 仅列出 `llvmpipe`。安装模型后，便携版离线识别的实测结果如下。

| 推理设备设置 | 截图历史显示 | 实际执行方式 |
| --- | --- | --- |
| CPU（默认） | CPU | ONNX Runtime CPU 推理 |
| WebGPU · 自动选择 | CPU | 未找到物理显卡，直接使用 CPU |
| 手动选择 llvmpipe | WebGPU · 软件渲染 | WebGPU 通过 CPU 执行图形计算 |

独显和集显的优先级及故障切换已用模拟设备测试。物理显卡的驱动兼容性和加速效果仍需真机验证。

## 从源码运行

1. 安装 Ubuntu 桌面依赖。Wayland 桌面还需启用 XWayland 和对应桌面的截图门户，例如 GNOME 的 `xdg-desktop-portal-gnome`。命令行的 `--clip` 选项在 Wayland 使用 `wl-copy`，在 X11 使用 `xclip`。

   ```sh
   sudo apt install build-essential libgl1 libegl1 libvulkan1 mesa-vulkan-drivers libxkbcommon-x11-0 \
     libxcb-xinerama0 libxcb-icccm4 libxcb-image0 libxcb-keysyms1 \
     libxcb-render-util0 libxcb-xkb1 xdg-utils fonts-noto-cjk wl-clipboard xclip
   ```

2. 准备 [uv](https://docs.astral.sh/uv/)，脚本将自动获取界面所需的 Python 3.10 和推理所需的 Python 3.12。也可自行准备这两个版本及其 venv、pip。两个环境分别位于 `.venv` 和 `.venv-ocr`。
3. 在源码根目录以普通用户执行以下命令。首次安装需联网，之后直接运行 `./dev-tools/linux/Umi-OCR.sh`。

   ```sh
   sh dev-tools/setup-linux.sh
   ./dev-tools/linux/Umi-OCR.sh
   ```

4. 首次启动时分别选择检测和识别模型。建议先选两项 Tiny。已安装的模型可以直接启用。

### 验证设备选择

在源码根目录运行以下测试。第一项模拟混合显卡和驱动故障。第二项需要已安装的 Tiny 模型和一张文字清晰的图片，会在本机逐一尝试枚举到的设备并比对识别文本。若设备不支持 WebGPU，测试会报告实际回退的后端。

```sh
.venv-ocr/bin/python -B dev-tools/test-webgpu-priority.py
.venv/bin/python -B dev-tools/test-linux-webgpu.py "$HOME/Pictures/sample.png"
```

## 构建便携版

在 Ubuntu 26.04 x86_64 上准备上面的桌面依赖和 uv，在源码根目录运行 `bash dev-tools/build-linux.sh`。构建脚本分别打包界面和推理环境，无需激活开发环境。构建时不会下载或复制任何模型，也会排除 ONNX Runtime 的示例模型。默认输出到 `release/Umi-OCR_v3.1.0_linux_x64.tar.gz`。终端会显示实际路径和 SHA-256。已有同名包时，新包保存在独立的构建目录中。
