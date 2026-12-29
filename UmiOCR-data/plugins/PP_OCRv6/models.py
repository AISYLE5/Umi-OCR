import hashlib
import threading
from functools import lru_cache
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
BASE = "https://www.modelscope.cn/models/PaddlePaddle/PP-OCRv6_{}_{}_onnx/resolve/master/inference.onnx"
HASHES = {
    "det": {
        "medium": "eb13b44b25bb36f89528b68720af8a61d9cf381176107f465db1757b65d086e1",
        "small": "d73e0058b7a8086bbd57f3d10b8bcd4ff95363f67e06e2762b5e814fe9c9410e",
        "tiny": "193bab7a04fca699a6c82e6abb5b81bdb28177f0abd4062552b04908dafb19f8"
    },
    "rec": {
        "medium": "9c09abf0957f7968c7586464b7397b84ad2387a0497a351af40e9acc71b673ba",
        "small": "5435fd747c9e0efe15a96d0b378d5bd157e9492ed8fd80edf08f30d02fa24634",
        "tiny": "9ef676d6ed3c88256a2d92c640c44f25b0c40947e111b14b8be8f594091563e6"
    }
}
# 与上方校验值对应的 ONNX 文件字节数，供离线展示和计算下载总量。
MODEL_BYTES = {
    "tiny": {"det": 1780590, "rec": 4462639},
    "small": {"det": 9880512, "rec": 21159378},
    "medium": {"det": 62032837, "rec": 76554979},
}
_lock = threading.Lock()


def checksum(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def installed():
    return {
        task: [size for size, expected in variants.items()
               if valid(task, size, expected)]
        for task, variants in HASHES.items()
    }


@lru_cache(maxsize=24)
def cached_checksum(path, modified, length, file_id):
    return checksum(path)


def model_path(task, size):
    if task not in HASHES or size not in HASHES[task]:
        raise ValueError("未知的 PP-OCRv6 模型")
    return ROOT / "models" / f"PP-OCRv6_{task}_{size}.onnx"


def uninstall(task, size):
    path = model_path(task, size)
    if not _lock.acquire(blocking=False):
        raise RuntimeError("正在准备模型，请稍后重试。")
    try:
        path.unlink(missing_ok=True)
        cached_checksum.cache_clear()
    finally:
        _lock.release()


def valid(task, size, expected):
    path = model_path(task, size)
    try:
        stat = path.stat()
        return cached_checksum(path, stat.st_mtime_ns, stat.st_size, stat.st_ino) == expected
    except OSError:
        return False


def prepare(options, progress=lambda message: None, *, download=False):
    sizes = {"det": options.get("model"), "rec": options.get("recognizer")}
    if not download and not all(sizes.values()):
        raise ValueError("请在「全局设置 → 文字识别」中选择并安装检测模型和识别模型。")
    paths = {}
    with _lock:
        folder = ROOT / "models"
        for task, size in sizes.items():
            if not size:  # 设置页允许只安装其中一项。
                continue
            expected = HASHES[task][size]
            path = model_path(task, size)
            paths[task] = str(path)
            if valid(task, size, expected):
                continue
            if not download:
                kind = "检测" if task == "det" else "识别"
                raise FileNotFoundError(
                    f"PP-OCRv6 {size.title()} {kind}模型未安装或校验失败，请在「全局设置 → 文字识别」中安装。"
                )
            folder.mkdir(exist_ok=True)
            progress(f"正在下载 {path.name}（{MODEL_BYTES[size][task] / 1048576:.1f} MiB）")
            partial = path.with_suffix(".onnx.part")
            with urlopen(BASE.format(size, task), timeout=60) as response:
                with partial.open("wb") as stream:
                    for chunk in iter(lambda: response.read(1024 * 1024), b""):
                        stream.write(chunk)
            if checksum(partial) != expected:
                raise ValueError(f"{path.name} 校验失败，请重新下载")
            partial.replace(path)
    return paths
