"""PP-OCRv6 CPU / DirectML 推理。标准输出仅用于逐行 JSON 通信。"""
import base64
import json
import sys
from pathlib import Path

output = sys.stdout.buffer
sys.stdout = sys.stderr


def send(data):
    output.write(json.dumps(data, ensure_ascii=True).encode() + b"\n")
    output.flush()


def error_text(exc):
    # Windows 驱动可能以系统代码页返回本地化错误，ORT 会尝试按 UTF-8 解码。
    if isinstance(exc, UnicodeDecodeError) and sys.platform == "win32":
        return exc.object.decode("mbcs", errors="replace")
    return str(exc) or type(exc).__name__


def tensor(image):
    return image.transpose(2, 0, 1)[None].copy()


def detect(image, session, limit, threshold):
    h, w = image.shape[:2]
    ratio = min(1, limit / max(h, w))
    width, height = [max(32, round(v * ratio / 32) * 32) for v in (w, h)]
    pixels = cv2.resize(image, (width, height)).astype(np.float32) / 255
    pixels -= (0.485, 0.456, 0.406)
    pixels /= (0.229, 0.224, 0.225)
    prob = session.run(None, {"x": tensor(pixels)})[0][0, 0]
    mask = (prob > 0.2).astype(np.uint8)
    contours, _ = cv2.findContours(mask, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    boxes = []
    for contour in contours[:3000]:
        x, y, bw, bh = cv2.boundingRect(contour)
        if min(bw, bh) < 3:
            continue
        region = np.zeros((bh, bw), np.uint8)
        cv2.fillPoly(region, [contour - (x, y)], 1)
        if cv2.mean(prob[y:y+bh, x:x+bw], mask=region)[0] < threshold:
            continue
        rect = cv2.minAreaRect(contour)
        a, b = rect[1]
        if min(a, b) < 3:
            continue
        # DB 检测框按面积与周长的比值向外扩展。
        offset = pyclipper.PyclipperOffset()
        offset.AddPath(cv2.boxPoints(rect).round().astype(int).tolist(),
                       pyclipper.JT_ROUND, pyclipper.ET_CLOSEDPOLYGON)
        expanded = offset.Execute(1.4 * a * b / (2 * (a + b)))
        if not expanded:
            continue
        points = cv2.boxPoints(cv2.minAreaRect(np.array(expanded[0], np.int32)))
        points *= (w / prob.shape[1], h / prob.shape[0])
        points = points.clip((0, 0), (w-1, h-1)).astype(np.float32)
        left, right = np.split(points[np.argsort(points[:, 0])], 2)
        tl, bl = left[np.argsort(left[:, 1])]
        tr, br = right[np.argsort(right[:, 1])]
        boxes.append(np.array([tl, tr, br, bl]))
    boxes.sort(key=lambda box: (box[0, 1], box[0, 0]))
    for i in range(1, len(boxes)):
        while i and abs(boxes[i][0, 1]-boxes[i-1][0, 1]) < 10 and boxes[i][0, 0] < boxes[i-1][0, 0]:
            boxes[i-1], boxes[i] = boxes[i], boxes[i-1]
            i -= 1
    return boxes


def crop_line(image, box):
    w, h = [max(2, round(float(np.linalg.norm(box[i]-box[0])))) for i in (1, 3)]
    dest = np.float32([[0, 0], [w-1, 0], [w-1, h-1], [0, h-1]])
    crop = cv2.warpPerspective(image, cv2.getPerspectiveTransform(box, dest),
                               (w, h), borderMode=cv2.BORDER_REPLICATE)
    if h >= 1.5 * w:
        crop = np.rot90(crop)
    width = min(3200, max(1, round(48 * crop.shape[1] / crop.shape[0])))
    pixels = np.zeros((48, max(320, width), 3), np.float32)
    pixels[:, :width] = cv2.resize(crop, (width, 48)).astype(np.float32) / 127.5 - 1
    return pixels


def decode_line(probs, box, keys):
    # CTC 解码，跳过空白和连续重复字符。
    ids = probs.argmax(axis=1)
    keep = (ids != 0) & (ids != np.roll(ids, 1))
    keep[0] = ids[0] != 0
    if not keep.any():
        return None
    score = float(probs[keep, ids[keep]].mean())
    if score >= 0.5:
        return {"box": box.round().astype(int).tolist(), "score": score,
                "text": "".join(keys[i] for i in ids[keep])}


def sessions(config, gpu):
    options = ort.SessionOptions()
    options.add_session_config_entry("session.set_denormal_as_zero", "1")
    options.enable_cpu_mem_arena = False
    if gpu is None:
        options.intra_op_num_threads = config["threads"]
        providers = ["CPUExecutionProvider"]
    else:
        if "DmlExecutionProvider" not in ort.get_available_providers():
            raise RuntimeError("当前推理引擎无法加载 DirectML，请检查显卡驱动和引擎安装。")
        options.enable_mem_pattern = False
        options.add_session_config_entry("session.intra_op.allow_spinning", "0")
        options.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
        providers = [("DmlExecutionProvider", {"device_id": gpu})]
    pair = []
    for key, label in (("det", "检测"), ("rec", "识别")):
        try:
            # 由调用方统一切换两个模型，避免 ORT 单独切换其中一个。
            session = ort.InferenceSession(config["paths"][key], options,
                                           providers=providers, enable_fallback=False)
            if gpu is not None and session.get_providers()[0] != "DmlExecutionProvider":
                raise RuntimeError("未能启用 DirectML")
            pair.append(session)
        except Exception as exc:
            raise RuntimeError(f"{label}模型加载失败：{error_text(exc)}") from exc
    return pair


def infer(image, pair, limit, threshold, keys):
    boxes = detect(image, pair[0], limit, threshold)
    rows = [None] * len(boxes)
    gpu = pair[1].get_providers()[0] == "DmlExecutionProvider"
    # 分段收集同宽文本行，减少 GPU 调用并限制中间张量大小。
    for start in range(0, len(boxes), 16):
        groups = {}
        for i in range(start, min(start + 16, len(boxes))):
            pixels = crop_line(image, boxes[i])
            groups.setdefault(pixels.shape[1], []).append((i, pixels))
        for width, group in groups.items():
            batch = min(8, max(1, 2560 // width)) if gpu else 1
            for pos in range(0, len(group), batch):
                items = group[pos:pos + batch]
                inputs = np.stack([p.transpose(2, 0, 1) for _, p in items])
                outputs = pair[1].run(None, {"x": inputs})[0]
                for (i, _), probs in zip(items, outputs, strict=True):
                    rows[i] = decode_line(probs, boxes[i], keys)
    return [row for row in rows if row]


def main():
    config = json.loads(sys.stdin.buffer.readline())
    gpu = config.get("gpu")
    try:
        pair = sessions(config, gpu)
    except Exception:
        if gpu is None:
            raise
        gpu = None
        pair = sessions(config, None)
    paths = config["paths"]
    dictionary = "tiny_keys.json" if paths["rec"].endswith("_tiny.onnx") else "small_keys.json"
    keys = [""] + json.loads(Path(__file__).with_name(dictionary).read_text("utf8")) + [" "]
    if pair[1].get_outputs()[0].shape[-1] != len(keys):
        raise ValueError("识别字典与模型不匹配")
    threshold = 0.4 if paths["det"].endswith("_tiny.onnx") else 0.45
    send({"code": 100, "provider": pair[0].get_providers()[0]})
    for line in sys.stdin.buffer:
        try:
            raw = base64.b64decode(line.strip(), validate=True)
            image = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
            del raw
            if image is None:
                raise ValueError("无法解码图片")
            try:
                rows = infer(image, pair, config["limit"], threshold, keys)
            except Exception:
                if gpu is None:
                    raise
                pair = sessions(config, None)
                gpu = None
                rows = infer(image, pair, config["limit"], threshold, keys)
            send({"code": 100 if rows else 101, "data": rows or "",
                  "provider": pair[0].get_providers()[0]})
        except Exception as exc:
            send({"code": 901, "data": error_text(exc)})


if __name__ == "__main__":
    try:
        import cv2
        import numpy as np
        import onnxruntime as ort
        import pyclipper
        main()
    except Exception as exc:
        send({"code": 901, "data": error_text(exc)})
