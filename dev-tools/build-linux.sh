#!/usr/bin/env bash
# 在 Ubuntu x86_64 上构建 CPU / WebGPU 便携包。构建依赖见 docs/Linux.md。
set -euo pipefail
cd "$(dirname "$(realpath "$0")")/.."
[[ $(uname -sm) == "Linux x86_64" ]] || exit 1
uv python install 3.10 3.12
python=$(uv python find --managed-python --system 3.10)
version=$("$python" -c 'import json; print("{major}.{minor}.{patch}".format(**json.load(open("UmiOCR-data/about.json"))["version"]))')
name="Umi-OCR_v${version}_linux_x64"
mkdir -p release
build=$(mktemp -d "$PWD/release/build.XXXXXXXX")
app="$build/$name"
data="$app/UmiOCR-data"
runtime="$data/runtime"
plugin="$data/plugins/PP_OCRv6"
mkdir -p "$runtime/bin" "$runtime/lib" "$runtime/licenses" "$plugin"
install -m 755 dev-tools/linux/Umi-OCR.sh "$app/"
cp LICENSE "$runtime/licenses/Umi-OCR.txt"
cp docs/Linux.md "$data/"
cp UmiOCR-data/{main.py,about.json} "$data/"
cp -r UmiOCR-data/{py_src,qt_res,i18n} "$data/"
cp UmiOCR-data/plugins/PP_OCRv6/*.{py,json} "$plugin/"

# 从独立 CPython 复制标准库，第三方包安装到干净的构建目录。
bundle_python() {
    local ver=$1 dest=$2 requirements=$3 exe base packages
    exe=$(uv python find --managed-python --system "$ver")
    base=$(dirname "$(dirname "$(realpath "$exe")")")
    packages="$dest/lib/python$ver/site-packages"
    mkdir -p "$dest/bin" "$packages"
    install -m 755 "$exe" "$dest/bin/python$ver"
    tar -C "$base/lib" --exclude=site-packages --exclude=ensurepip --exclude=__pycache__ \
        -cf - "python$ver" | tar -C "$dest/lib" -xf -
    cp -L "$base/lib/libpython$ver.so.1.0" "$dest/lib/"
    uv pip install --python "$exe" --target "$build/packages-$ver" -r "$requirements"
    tar -C "$build/packages-$ver" --exclude=./onnxruntime/datasets --exclude=./bin --exclude=__pycache__ --exclude=tests \
        --exclude='PySide2/QtWeb*' --exclude='PySide2/Qt/lib/libQt5Web*' \
        --exclude='PySide2/Qt/qml/QtWeb*' --exclude='PySide2/Qt/plugins/webview' \
        --exclude='PySide2/Qt/resources' --exclude='PySide2/Qt/libexec' \
        --exclude='PySide2/Qt/translations/qtwebengine*' -cf - . | tar -C "$packages" -xf -
}
bundle_python 3.10 "$runtime" dev-tools/linux-requirements.in
bundle_python 3.12 "$plugin/engine" dev-tools/linux-ocr-requirements.in

# 补齐 Ubuntu 默认桌面可能缺少的 XCB 库和命令行剪贴板工具。
bundle() {
    local file=$1 dest=$2 package
    cp -L "$file" "$runtime/$dest/"
    package=$(dpkg-query -S "$(realpath "$file")" | head -n1 | cut -d: -f1)
    cp -L "/usr/share/doc/$package/copyright" "$runtime/licenses/$package.copyright"
}
for lib in libxcb-{icccm.so.4,image.so.0,keysyms.so.1,render-util.so.0,util.so.1,xinerama.so.0,xkb.so.1} \
           libxkbcommon-x11.so.0 libX11-xcb.so.1 libXmu.so.6 libXt.so.6 libSM.so.6 libICE.so.6; do
    bundle "/usr/lib/x86_64-linux-gnu/$lib" lib
done
bundle /usr/lib/x86_64-linux-gnu/libvulkan.so.1 lib
bundle /usr/lib/x86_64-linux-gnu/libVkLayer_MESA_device_select.so lib
mkdir -p "$plugin/engine/vulkan-layers"
cp /usr/share/vulkan/implicit_layer.d/VkLayer_MESA_device_select.json "$plugin/engine/vulkan-layers/"
bundle /usr/bin/wl-copy bin
bundle /usr/bin/xclip bin
cp /usr/share/common-licenses/{GPL-2,GPL-3,LGPL-2.1} "$runtime/licenses/"

# 不预选或分发模型。即使开发目录已有模型，首次启动仍由用户选择。
if [[ -n $(find "$app" -type f \( -iname '*.onnx' -o -iname '*.ort' -o -iname '*.onnx_data' \) -print -quit) ]]; then
    echo "便携包中发现模型文件，构建中止" >&2
    exit 1
fi
archive="$PWD/release/$name.tar.gz"
if [[ -e $archive ]]; then archive="$build/$name.tar.gz"; fi
tar -C "$build" --exclude=__pycache__ --owner=0 --group=0 -cf - "$name" | gzip -1 >"$archive"
sha256sum "$archive"
