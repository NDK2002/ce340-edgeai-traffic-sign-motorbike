"""So kết quả của bo với máy tính trên CÙNG tensor đầu vào (dòng DUMPIN của env esp32s3_qvga_dumpin).

Mỗi DUMPIN: kết quả bo (dòng CSV,pred cùng t_ms), INT8 TFLite trên máy tính, Keras FP32, và INT8 sau khi tăng
độ bão hoà màu (thử giả thuyết set_saturation(-2) của OV3660 làm nhạt viền đỏ).

  python tools/dumpin_compare.py --logs results/dumpin_2026-12-17 \\
      --header ../../04_tinyml_optimization/traffic_sign_model_int8.h --keras ~/ce340-data/s8_dynamic_batch.keras
"""
import argparse
import base64
import csv
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance

LABELS = ["P.102", "P.123a", "P.123b", "P.124a", "P.104", "R.303", "40", "50", "60", "W.245", "nen"]


def tflite_from_header(path: Path) -> bytes:
    text = path.read_text()
    body = text[text.index("{", text.index("traffic_sign_model_int8[]")):]
    body = body[:body.index("};")]
    return bytes(int(h, 16) for h in re.findall(r"0x([0-9a-fA-F]{2})", body))


def parse_log(path: Path):
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    out = []
    for i, line in enumerate(lines):
        if not line.startswith("DUMPIN,"):
            continue
        p = line.split(",", 7)
        if len(p) != 8 or not p[1].isdigit():
            continue
        try:
            h, w, c, scale, zp = int(p[2]), int(p[3]), int(p[4]), float(p[5]), int(p[6])
            raw = base64.b64decode(p[7].strip(), validate=True)
        except ValueError:
            continue
        if min(h, w, c) <= 0 or len(raw) != h * w * c:
            continue
        q = np.frombuffer(raw, np.int8).reshape(h, w, c)
        pred = next((x for x in lines[i + 1:] if x.startswith(f"CSV,pred,{p[1]},")), None)
        board = None
        if pred:
            f = pred.split(",")
            try:
                board = (int(f[3]), float(f[4]), int(f[5]), float(f[6]))
            except (ValueError, IndexError):
                pass  # Không thay bằng dự đoán của khung khác.
        out.append((int(p[1]), q, scale, zp, board))
    return out


class Int8Model:
    def __init__(self, model_bytes: bytes):
        import tensorflow as tf

        self.it = tf.lite.Interpreter(model_content=model_bytes)
        self.it.allocate_tensors()
        self.inp = self.it.get_input_details()[0]
        self.out = self.it.get_output_details()[0]

    def __call__(self, q: np.ndarray) -> np.ndarray:
        self.it.set_tensor(self.inp["index"], q[None].astype(np.int8))
        self.it.invoke()
        y = self.it.get_tensor(self.out["index"])[0].astype(np.float32)
        s, z = self.out["quantization"]
        return (y - z) * s if s else y


def quantize(img: np.ndarray, scale: float, zp: int) -> np.ndarray:
    x = img.astype(np.float32) / 127.5 - 1.0
    return np.clip(np.round(x / scale) + zp, -128, 127).astype(np.int8)


def top(p: np.ndarray) -> str:
    i = int(np.argmax(p))
    return f"{LABELS[i]} {p[i]:.2f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--logs", type=Path, required=True)
    ap.add_argument("--header", type=Path, required=True)
    ap.add_argument("--keras", type=Path)
    ap.add_argument("--gt", type=Path, help="gt.csv để ghi lớp đúng theo thứ tự file gtNN")
    a = ap.parse_args()

    int8 = Int8Model(tflite_from_header(a.header))
    keras = None
    if a.keras:
        import tensorflow as tf

        keras = tf.keras.models.load_model(a.keras, compile=False)
    gt = [int(r["class_id"]) for r in csv.DictReader(open(a.gt))] if a.gt else []

    rows, tiles = [], []
    for log in sorted(a.logs.glob("gt*.log")):
        k = int(log.name[2:4])
        for t_ms, q, scale, zp, board in parse_log(log):
            img = np.clip(((q.astype(np.float32) - zp) * scale + 1.0) * 127.5, 0, 255).astype(np.uint8)
            p_int8 = int8(q)
            p_fp32 = keras.predict(((q.astype(np.float32) - zp) * scale)[None], verbose=0)[0] if keras else None
            sat = np.asarray(ImageEnhance.Color(Image.fromarray(img)).enhance(1.8))
            p_sat = int8(quantize(sat, scale, zp))
            row = {
                "file": log.name, "t_ms": t_ms, "gt": LABELS[gt[k]] if k < len(gt) else "",
                "bo": f"{LABELS[board[0]]} {board[1]:.2f}" if board else "",
                "int8_may": top(p_int8), "fp32_may": top(p_fp32) if p_fp32 is not None else "",
                "int8_bao_hoa_x1.8": top(p_sat),
            }
            rows.append(row)
            tile = Image.fromarray(img).resize((192, 192), Image.NEAREST)
            canvas = Image.new("RGB", (192, 240), (0, 0, 0))
            canvas.paste(tile, (0, 0))
            d = ImageDraw.Draw(canvas)
            d.text((4, 194), f"gt {row['gt']} | bo {row['bo']}", fill=(255, 255, 0))
            d.text((4, 208), f"may {row['int8_may']} | fp32 {row['fp32_may']}", fill=(255, 255, 255))
            d.text((4, 222), f"sat {row['int8_bao_hoa_x1.8']}", fill=(0, 255, 255))
            tiles.append(canvas)

    if not rows:
        raise SystemExit("Không có DUMPIN hợp lệ trong gt*.log")
    with open(a.logs / "compare.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    cols = 6
    sheet = Image.new("RGB", (192 * cols, 240 * ((len(tiles) + cols - 1) // cols)))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * 192, (i // cols) * 240))
    sheet.save(a.logs / "compare_sheet.jpg", quality=90)
    for r in rows:
        print(r)


if __name__ == "__main__":
    main()
