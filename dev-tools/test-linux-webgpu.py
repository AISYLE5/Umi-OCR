"""用已安装的 Tiny 模型验证 WebGPU 和回退。参数为一张文字清晰的图片。"""

import argparse
import os
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "UmiOCR-data/plugins"))
from PP_OCRv6 import Api, devices, probe_webgpu


def recognize(image, device, expected):
    api = Api({"model": "tiny", "recognizer": "tiny", "device": device})
    try:
        error = api.start({})
        if error:
            raise RuntimeError(error)
        result = api.runBytes(image)
        if result["code"] != 100:
            raise RuntimeError(result)
        if api.provider != expected:
            raise AssertionError(f"期望 {expected}，实际 {api.provider}")
        if expected == "WebGpuExecutionProvider":
            allowed = probe_webgpu("--auto") if device == "gpu:webgpu" else [device]
            if not api.adapter or api.adapter["key"] not in allowed:
                raise AssertionError(f"适配器不匹配：{api.adapter}")
            print(api.adapter["kind"], api.adapter["name"])
        elif expected == "CPUExecutionProvider" and api.adapter:
            raise AssertionError("回退后仍显示 WebGPU 设备")
        text = "".join(row["text"] for row in result["data"])
        print(device, api.provider, text)
        return text
    finally:
        api.stop()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    image = parser.parse_args().image.read_bytes()
    cpu = recognize(image, "cpu", "CPUExecutionProvider")
    expected = "WebGpuExecutionProvider" if probe_webgpu("--auto") else "CPUExecutionProvider"
    webgpu = recognize(image, "gpu:webgpu", expected)
    adapters = [key for key, _ in devices if key.startswith("gpu:webgpu:")]
    for key in adapters:
        if recognize(image, key, "WebGpuExecutionProvider") != cpu:
            raise AssertionError(f"{key} 与 CPU 识别文本不一致")
    missing = recognize(image, "gpu:webgpu:missing", "CPUExecutionProvider")
    with patch.dict(os.environ, VK_DRIVER_FILES="/nonexistent/umi-test-icd.json"):
        fallback = recognize(image, "gpu:webgpu", "CPUExecutionProvider")
    if not cpu or cpu != webgpu or cpu != fallback or cpu != missing:
        raise AssertionError("请检查各次识别的文本差异。")
