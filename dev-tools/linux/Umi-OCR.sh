#!/bin/sh
set -eu
launcher=$(realpath "$0")
root=$(dirname "$launcher")
export UMI_OCR_LAUNCHER="$launcher"
runtime="$root/UmiOCR-data/runtime"
if [ -d "$root/UmiOCR-data" ]; then
    python="$runtime/bin/python3.10"
    # 子进程也使用包内解释器和依赖，避免系统 Python、Qt 路径干扰。
    unset PYTHONHOME PYTHONPATH QT_QPA_PLATFORM_PLUGIN_PATH
    # PySide2 自动推导的 Qt 路径在非 ASCII 安装目录下可能损坏。
    qt="$runtime/lib/python3.10/site-packages/PySide2/Qt"
    export QT_PLUGIN_PATH="$qt/plugins"
    export QML2_IMPORT_PATH="$qt/qml"
    export PYTHONNOUSERSITE=1
    export PATH="$runtime/bin:$PATH"
    export LD_LIBRARY_PATH="$runtime/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
else
    # 源码入口在 dev-tools/linux，便携版入口在解压目录。
    root=$(realpath "$root/../..")
    python="$root/.venv/bin/python"
fi
if [ ! -x "$python" ]; then
    echo "找不到 Python 运行环境，请完整解压便携包。源码版请运行 sh dev-tools/setup-linux.sh" >&2
    exit 1
fi
export QT_QPA_PLATFORM="${QT_QPA_PLATFORM:-xcb}"
exec "$python" -EsB "$root/UmiOCR-data/main.py" "$@"
