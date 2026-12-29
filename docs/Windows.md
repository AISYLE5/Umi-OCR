# Windows 安装与运行

## 便携版

下载 [Umi-OCR_v3.1.0_win_x64.zip](https://github.com/AISYLE5/Umi-OCR/releases/download/v3.1.0/Umi-OCR_v3.1.0_win_x64.zip)，完整解压后运行 `Umi-OCR.exe`。

**便携包不含任何模型。** 首次启动时分别选择检测模型和识别模型，点击「下载并启用」。安装完成后即可离线识别。模型大小、切换和卸载方法见[模型指南](https://github.com/AISYLE5/Umi-OCR/blob/main/docs/models.md)。

## DirectML 推理

默认使用 CPU。在「全局设置 → 文字识别 → 推理设备」中选择显卡后，下一次识别会使用 DirectML。图像预处理和部分辅助计算仍由 CPU 完成。显卡初始化或推理失败时，引擎会[回退到 CPU](models.md#推理设备)。

## 从源码构建

在 Windows x64 上准备 PowerShell 5.1 或 7、Python 3.13、[uv](https://docs.astral.sh/uv/) 和 Windows 自带的 `tar`。首次构建需要联网下载 Python 嵌入包和推理依赖。

脚本从已解压的 Umi-OCR 2.1.5 便携版复制启动器和界面运行库。默认在仓库的 `Temp/BaseRuntime/` 下查找以下文件和目录。

```text
Temp/BaseRuntime/
├─ Umi-OCR.exe
└─ UmiOCR-data/
   ├─ runtime/
   └─ site-packages/
```

在仓库根目录打开 PowerShell，按需选择一条命令运行。

```powershell
# 默认构建，首次使用时按需下载模型
.\dev-tools\build-ppocrv6.ps1

# 指定已解压的基础程序目录，并预装全部六个模型
.\dev-tools\build-ppocrv6.ps1 -BaseDirectory "C:\Apps\Umi-OCR_2.1.5" -AllModels
```

两个参数可独立使用。`-BaseDirectory` 应指向直接包含 `Umi-OCR.exe` 的目录。`-AllModels` 会优先复用基础程序目录中已有的模型，下载缺失或校验失败的文件。

v3.1.0 默认输出到 `release/Umi-OCR_v3.1.0_win64/`。若目录已存在，脚本会追加 `_2`、`_3` 等后缀。构建完成后，运行终端显示的 `Umi-OCR.exe` 即可。

## 对比推理性能

在仓库根目录运行以下命令，将 `$plugin` 指向已安装 Small 检测和识别模型的基准版本插件目录。脚本使用同一套引擎和模型，交替测试基准版本与当前源码的 `worker.py`。

```powershell
$plugin = "./release/Umi-OCR_v3.1.0_win64/UmiOCR-data/plugins/PP_OCRv6"
python ./dev-tools/benchmark-ppocrv6.py $plugin
python ./dev-tools/benchmark-ppocrv6.py $plugin --gpu 0
```

默认使用 `docs/images/` 下匹配 `Umi-OCR-*.png` 的界面截图、4 个 CPU 线程和 2048 边长限制。每张图各预热一次，报告随后 5 次请求的耗时中位数，包含进程通信和图片解码。脚本会逐行比对文字和坐标，报告置信度最大差值。指定 GPU 后如果引擎回退到 CPU，测试会中止。可在插件路径后传入图片路径，或用 `--model tiny`、`--model medium` 测试其他已安装模型。
