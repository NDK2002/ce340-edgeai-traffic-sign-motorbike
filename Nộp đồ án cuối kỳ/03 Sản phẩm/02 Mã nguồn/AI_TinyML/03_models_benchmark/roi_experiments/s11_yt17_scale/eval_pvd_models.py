"""So nhiều model INT8 trên 2 bộ ngoài train: (a) 11 biển PVD cắt thẳng từ video ở 4 mức biển/ô,
(b) 11 tensor đầu vào thật của bo (DUMPIN 17/12). python eval_pvd_models.py name=path.tflite ..."""
import csv
import sys
from pathlib import Path

import cv2
import numpy as np

TOOLS = Path(__file__).resolve().parents[3] / "05_firmware_esp32s3" / "traffic_sign_alert"
sys.path.insert(0, str(TOOLS / "tools"))
from dumpin_compare import LABELS, Int8Model, parse_log, quantize  # noqa: E402

FILLS = (0.45, 0.6, 0.75, 0.85)


def pvd_crops():
    cands = {(r["src"], round(float(r["t_best"]), 2)): r for r in csv.DictReader(open("candidates.csv"))}
    out = []
    for s in csv.DictReader(open("demo_right/timeline.csv")):
        cls = int(s["marks"].split(";")[0].split(":")[0])
        if cls < 0:
            continue
        a = float(s["src_from_s"])
        c = cands[(s["src"], round(a + 6, 2))]
        cap = cv2.VideoCapture(s["src"])
        cap.set(cv2.CAP_PROP_POS_MSEC, (a + 6) * 1000)
        ok, f = cap.read()
        h, w = f.shape[:2]
        cx, cy, sw = float(c["cx_frac"]) * w, float(c["cy_frac"]) * h, float(c["max_w_px"])
        for fill in FILLS:
            side = int(sw / fill)
            x0, y0 = int(cx - side / 2), int(cy - side / 2)
            img = np.zeros((side, side, 3), np.uint8)
            sx0, sy0, sx1, sy1 = max(0, x0), max(0, y0), min(w, x0 + side), min(h, y0 + side)
            img[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = f[sy0:sy1, sx0:sx1]
            out.append((cls, fill, cv2.cvtColor(img, cv2.COLOR_BGR2RGB)))
        cap.release()
    return out


def board_inputs():
    gt = [int(r["class_id"]) for r in csv.DictReader(open("demo_framed_freeze/gt.csv"))]
    out = []
    for log in sorted((TOOLS / "results/dumpin_2026-12-17").glob("gt*.log")):
        k = int(log.name[2:4])
        dumps = parse_log(log)
        if dumps:
            out.append((gt[k], dumps[0][1:4]))
    return out


def main():
    models = {a.split("=")[0]: Int8Model(Path(a.split("=")[1]).read_bytes()) for a in sys.argv[1:]}
    crops, board = pvd_crops(), board_inputs()
    print(f"PVD crop: {len(crops) // len(FILLS)} biển x {len(FILLS)} mức | tensor trên bo: {len(board)}")
    for name, m in models.items():
        by_fill = {f: 0 for f in FILLS}
        _, height, width, _ = m.inp["shape"]
        scale, zp = m.inp["quantization"]
        if scale <= 0:
            raise ValueError(f"{name}: expected quantized input")

        def encode(rgb):
            return quantize(cv2.resize(rgb, (width, height), interpolation=cv2.INTER_AREA), scale, zp)

        for cls, fill, rgb in crops:
            q = encode(rgb)
            by_fill[fill] += int(np.argmax(m(q)) == cls)
        n = len(crops) // len(FILLS)
        predictions = []
        for cls, (q, src_scale, src_zp) in board:
            if q.shape[:2] != (height, width) or src_zp != zp or abs(src_scale - scale) > 1e-7:
                rgb = np.clip(np.rint(((q.astype(np.float32) - src_zp) * src_scale + 1) * 127.5), 0, 255)
                q = encode(rgb.astype(np.uint8))
            predictions.append((cls, int(np.argmax(m(q)))))
        ok_board = [pred == cls for cls, pred in predictions]
        preds = [LABELS[pred] for _, pred in predictions]
        print(f"{name:6s} PVD crop " + " ".join(f"{int(f * 100)}%:{by_fill[f]}/{n}" for f in FILLS)
              + f" | tong {sum(by_fill.values())}/{len(crops)} | tensor bo {sum(ok_board)}/{len(board)} {preds}")


if __name__ == "__main__":
    main()
