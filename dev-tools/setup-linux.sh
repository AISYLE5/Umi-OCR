#!/bin/sh
set -eu
cd "$(dirname "$(realpath "$0")")/.."
setup_python() {
    envdir=$1
    version=$2
    requirements=$3
    if [ ! -x "$envdir/bin/python" ]; then
        if command -v uv >/dev/null; then
            uv venv --python "$version" "$envdir"
        elif command -v "python$version" >/dev/null; then
            "python$version" -m venv "$envdir"
        else
            echo "请先安装 uv 或 Python $version（含 venv）" >&2
            exit 1
        fi
    fi
    if ! "$envdir/bin/python" -c 'import sys; sys.exit(sys.version_info[:2] != tuple(map(int, sys.argv[1].split("."))))' "$version"; then
        echo "$envdir 需要 Python $version，请先移走现有的其他版本环境。" >&2
        exit 1
    fi
    if command -v uv >/dev/null; then
        uv pip install --python "$envdir/bin/python" -r "$requirements"
    else
        "$envdir/bin/python" -m pip install -r "$requirements"
    fi
}
setup_python .venv 3.10 dev-tools/linux-requirements.in
setup_python .venv-ocr 3.12 dev-tools/linux-ocr-requirements.in
chmod +x dev-tools/linux/Umi-OCR.sh
