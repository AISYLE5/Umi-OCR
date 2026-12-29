import atexit
import base64
import json
import subprocess
import sys
from contextlib import suppress
from functools import partial
from threading import Timer
from pathlib import Path

from .devices import gpu_options
from .models import MODEL_BYTES, ROOT, installed, prepare, uninstall


def worker_python():
    if sys.platform == "win32":
        return str(ROOT / "engine/python.exe")
    if sys.platform.startswith("linux"):
        # PySide2 需要 Python 3.10，WebGPU 插件需要更新的 Python。
        for path in (ROOT / "engine/bin/python3.12", ROOT.parents[2] / ".venv-ocr/bin/python"):
            if path.is_file():
                return str(path)
    return sys.executable


def probe_webgpu(*args):
    try:
        probe = subprocess.run(
            [worker_python(), "-EsB", str(ROOT / "vulkan_devices.py"), *args],
            capture_output=True, timeout=5, check=True,
        )
        return json.loads(probe.stdout)
    except (OSError, subprocess.SubprocessError, ValueError):
        return []


def session_configs(options, limit):
    device = options.get("device", "cpu")
    config = {"limit": limit, "threads": int(options.get("numThread", 4)),
              "paths": prepare(options)}
    if sys.platform.startswith("linux"):
        automatic = device == "gpu:webgpu"
        if automatic or str(device).startswith("gpu:webgpu:"):
            keys = probe_webgpu("--auto") if automatic else [device]
            for key in keys:
                yield dict(config, gpu="webgpu", adapter=key, automatic=automatic)
    elif sys.platform == "win32" and device != "cpu":
        available = gpu_options()
        if device in available:
            config["gpu"] = available[device][0]
    yield config


class Api:
    def __init__(self, options):
        self.options = options
        self.process = None
        self._active_config = None
        self.provider = None
        self.adapter = None
        self._remaining = None

    def start(self, args):
        limit = args.get("maxSideLen", 2048)
        options = self.options.copy()
        config_key = (options, limit)
        if self.process and self.process.poll() is None and config_key == self._active_config:
            return ""
        self.stop()
        try:
            result = self._start_next(session_configs(options, limit), config_key)
            if result["code"] != 100:
                raise RuntimeError(result["data"])
            return ""
        except Exception as exc:
            self.stop()
            return f"[Error] PP-OCRv6 启动失败：{exc}"

    def _start_next(self, candidates, config_key):
        # Dawn 的设备上下文和 Vulkan 过滤环境变量仅在本次子进程内有效。
        for config in candidates:
            result = self._launch(config)
            if result["code"] == 100:
                self._active_config = config_key
                self._remaining = candidates if config.get("gpu") == "webgpu" else None
                return result
            self.stop()
            if config.get("gpu") != "webgpu":
                return result
        return {"code": 902, "data": "没有可用的推理设备"}

    def _launch(self, config):
        self.process = subprocess.Popen(
            [worker_python(), "-EsB" if sys.platform.startswith("linux") else "-B", str(ROOT / "worker.py")],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
        )
        atexit.register(self.stop)
        return self._exchange(json.dumps(config).encode())

    def stop(self):
        process = self.process
        if process is None:
            return
        # 两个推理会话都在子进程中。确认它退出后才能加载下一组模型。
        with suppress(BrokenPipeError):
            process.stdin.close()
        try:
            process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            process.terminate()
            process.wait()
        process.stdout.close()
        self.process = None
        self.provider = None
        self.adapter = None
        self._active_config = None
        self._remaining = None
        atexit.unregister(self.stop)

    def _request(self, payload):
        active = self._active_config
        while True:
            remaining = self._remaining
            result = self._exchange(payload)
            if remaining is None or result["code"] != 902:
                return result
            # WebGPU 推理失败或驱动进程退出，换设备重试同一张图片。
            self.stop()
            try:
                ready = self._start_next(remaining, active)
                if ready["code"] != 100:
                    return ready
            except Exception as exc:
                self.stop()
                return {"code": 902, "data": str(exc)}

    def _exchange(self, payload):
        process = self.process
        if process is None:
            return {"code": 902, "data": "PP-OCRv6 引擎未启动"}
        watchdog = Timer(120, process.terminate)
        watchdog.daemon = True
        watchdog.start()
        try:
            process.stdin.write(payload + b"\n")
            process.stdin.flush()
            line = process.stdout.readline()
            if not line:
                if not watchdog.is_alive():
                    raise TimeoutError("PP-OCRv6 识别超时，请降低图像边长限制")
                raise RuntimeError("PP-OCRv6 引擎已退出")
            result = json.loads(line)
            self.provider = result.pop("provider", self.provider)
            self.adapter = result.pop("adapter", None)
            return result
        except Exception as exc:
            self.stop()
            return {"code": 902, "data": str(exc)}
        finally:
            watchdog.cancel()

    def runPath(self, imgPath):
        try:
            return self.runBytes(Path(imgPath).read_bytes())
        except OSError as exc:
            return {"code": 901, "data": str(exc)}

    def runBytes(self, imageBytes):
        return self._request(base64.b64encode(imageBytes))

    def runBase64(self, imageBase64):
        if not isinstance(imageBase64, str) or not imageBase64.isascii() or not imageBase64.strip():
            return {"code": 901, "data": "请提供有效的 Base64 图片字符串"}
        return self._request(b"".join(imageBase64.encode("ascii").split()))


sizes = [[s, f"PP-OCRv6 {s.title()}", lengths] for s, lengths in MODEL_BYTES.items()]
model_tip = "选择缺少的模型时会提示确认安装。也可点击右侧的「下载」直接安装。卸载当前模型前请先切换。"
devices = [["cpu", "CPU"]]
if sys.platform.startswith("linux"):
    devices.append(["gpu:webgpu", "WebGPU · 自动选择"])
    devices.extend(probe_webgpu())
elif sys.platform == "win32":
    devices.extend([key, "GPU · " + name] for key, (_, name) in gpu_options().items())
PluginInfo = {
    "group": "ocr",
    "api_class": Api,
    "prepare": partial(prepare, download=True),
    "installed": installed,
    "uninstall": uninstall,
    "global_options": {
        "title": "PP-OCRv6",
        "type": "group",
        "device": {
            "title": "推理设备",
            "default": "cpu",
            "optionsList": devices,
            "toolTip": (
                "自动选择依次尝试独立显卡、集成显卡和 CPU。软件渲染和虚拟显卡仅可手动选择。"
                if sys.platform.startswith("linux") else
                "GPU 使用 DirectML 加速检测和识别。显卡不可用或推理失败时自动切换到 CPU。"
            ),
        },
        "model": {
            "title": "检测模型",
            "toolTip": model_tip,
            "default": "",
            "optionsList": sizes,
        },
        "recognizer": {
            "title": "识别模型",
            "toolTip": model_tip,
            "default": "",
            "optionsList": sizes,
        },
        "numThread": {"title": "线程数", "default": 4, "min": 1, "isInt": True},
    },
    "local_options": {
        "title": "PP-OCRv6",
        "type": "group",
        "maxSideLen": {
            "title": "限制图像边长",
            "default": 2048,
            "optionsList": [[n, str(n)] for n in (1024, 2048, 4096, 8192)],
        },
    },
}
