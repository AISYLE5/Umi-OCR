"""用已安装插件的引擎和模型，交替测试该插件与当前源码的 worker。"""
import argparse
import base64
import json
import subprocess
from contextlib import contextmanager
from pathlib import Path
from statistics import median
from time import perf_counter


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "UmiOCR-data/plugins/PP_OCRv6"


@contextmanager
def worker(engine, directory, config):
    provider = "DmlExecutionProvider" if "gpu" in config else "CPUExecutionProvider"
    with subprocess.Popen(
        [engine, "-B", directory / "worker.py"],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE,
    ) as process:
        def request(payload):
            process.stdin.write(payload)
            process.stdin.flush()
            line = process.stdout.readline()
            if not line:
                raise RuntimeError(f"{directory} 推理进程已退出")
            result = json.loads(line)
            if result["code"] not in (100, 101):
                raise RuntimeError(result["data"])
            if result["provider"] != provider:
                raise RuntimeError(f"请求 {provider}，实际使用 {result['provider']}")
            return result.get("data") or []

        request(json.dumps(config).encode() + b"\n")
        yield request


def compare(image, workers, runs):
    payload = base64.b64encode(image.read_bytes()) + b"\n"
    times = [[], []]
    results = [None, None]
    max_delta = 0
    for n in range(runs + 1):
        for i in ((0, 1) if n % 2 == 0 else (1, 0)):
            start = perf_counter()
            results[i] = workers[i](payload)
            if n:  # 每张图片各预热一次
                times[i].append((perf_counter() - start) * 1000)
        old, new = results
        if len(old) != len(new):
            raise ValueError(f"{image.name} 结果数量不同，原版 {len(old)}，源码 {len(new)}")
        for index, (a, b) in enumerate(zip(old, new), 1):
            if a["text"] != b["text"] or a["box"] != b["box"]:
                raise ValueError(f"{image.name} 第 {index} 行文字或坐标不同")
            max_delta = max(max_delta, abs(a["score"] - b["score"]))
    before, after = map(median, times)
    print(f"{image.name}  {len(old)} 行  {before:.1f} → {after:.1f} ms  "
          f"耗时变化 {after / before - 1:+.1%}  置信度最大差值 {max_delta:.3g}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plugin", type=Path, help="已安装模型的 PP_OCRv6 插件目录")
    parser.add_argument("images", nargs="*", type=Path, help="默认使用 docs/images 中的界面截图")
    parser.add_argument("--model", choices=("tiny", "small", "medium"), default="small")
    parser.add_argument("--gpu", type=int, help="DirectML 设备编号，默认使用 CPU")
    parser.add_argument("--runs", type=int, default=5, help="预热后的测试次数")
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("--runs 必须大于零")
    plugin = args.plugin.resolve()
    engine = plugin / "engine/python.exe"
    paths = {k: str(plugin / "models" / f"PP-OCRv6_{k}_{args.model}.onnx")
             for k in ("det", "rec")}
    config = {"paths": paths, "limit": 2048, "threads": 4}
    if args.gpu is not None:
        config["gpu"] = args.gpu
    images = args.images or sorted((ROOT / "docs/images").glob("Umi-OCR-*.png"))
    with worker(engine, plugin, config) as old, worker(engine, SOURCE, config) as new:
        for image in images:
            compare(image, (old, new), args.runs)


if __name__ == "__main__":
    main()
