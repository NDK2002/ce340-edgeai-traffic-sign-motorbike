"""Lượng tử INT8 student (150 crop calibration của S8, thu về size) và đo trên:
63 crop K5.3, test sạch (issue #25), 11 biển PVD x 4 cỡ, 13 tensor thật của bo (thu từ 128 về size).
python quant_eval.py <run_dir> [size]"""
import csv
import json
import sys
from pathlib import Path

import cv2
import numpy as np
import tensorflow as tf
from PIL import Image

REPO = Path("/Users/duyvu/Downloads/CE340.G12.LT.TTNT - Trí tuệ nhân tạo cho hệ thống nhúng/ce340-edgeai-traffic-sign-motorbike")
sys.path.insert(0, str(REPO / "05_firmware_esp32s3/traffic_sign_alert/tools"))
from dumpin_compare import parse_log  # noqa: E402

run = Path(sys.argv[1])
size = int(sys.argv[2]) if len(sys.argv) > 2 else 64
def load(p):
    a = np.asarray(Image.open(p).convert("RGB").resize((size, size), Image.BILINEAR), np.float32)
    return a / 127.5 - 1.0


if str(run).endswith(".tflite"):
    blob = run.read_bytes()
    run = Path("/tmp") / run.stem
    run.mkdir(exist_ok=True)
else:
    model = tf.keras.models.load_model(run / "best.keras", compile=False)
    # đầu ra là logits -> thêm softmax để giống firmware (output [1,11] xác suất)
    inp = tf.keras.Input((size, size, 3), batch_size=1)
    deploy = tf.keras.Model(inp, tf.keras.layers.Softmax()(model(inp)))
    calib = [load(p) for p in sorted(Path.home().glob("ce340-precheck/trung_0912/roi11/calibration/**/*.jpg"))]
    conv = tf.lite.TFLiteConverter.from_keras_model(deploy)
    conv.optimizations = [tf.lite.Optimize.DEFAULT]
    conv.representative_dataset = lambda: ([c[None]] for c in calib)
    conv.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
    conv.inference_input_type = tf.int8
    conv.inference_output_type = tf.int8
    blob = conv.convert()
    (run / "int8.tflite").write_bytes(blob)
it = tf.lite.Interpreter(model_content=blob)
it.allocate_tensors()
di, do = it.get_input_details()[0], it.get_output_details()[0]
s_in, z_in = di["quantization"]


def pred(x):  # x float [-1,1] size x size x 3
    q = np.clip(np.round(x / s_in + z_in), -128, 127).astype(np.int8)
    it.set_tensor(di["index"], q[None])
    it.invoke()
    return int(np.argmax(it.get_tensor(do["index"])[0]))


res = {"tflite_bytes": len(blob)}
# 63 crop K5.3
rows = list(csv.DictReader(open("/tmp/demo_bench/demo_samples.csv", encoding="utf-8")))
res["bench63"] = sum(pred(load(f"/tmp/demo_bench/images/{r['image']}")) == int(r["class_id"]) for r in rows)
# test sạch issue #25
clean = REPO / "01_dataset/audit/issue25/clean_test.csv"
if clean.exists():
    srcs = {r["source_image"] for r in csv.DictReader(open(clean, encoding="utf-8"))}
    ok = n = 0
    for r in csv.DictReader(open(Path.home() / "ce340-data/roi_context_v2/manifest.csv", encoding="utf-8")):
        if r["split"] == "test" and r["source_image"] in srcs:
            n += 1
            ok += pred(load(Path.home() / "ce340-data/roi_context_v2" / r["file"])) == int(r["class_id"])
    res["clean_test"] = f"{ok}/{n}"
# PVD crops
pvd = Path.home() / "ce340-data/pvd"
cands = {(r["src"], round(float(r["t_best"]), 2)): r for r in csv.DictReader(open(pvd / "candidates.csv"))}
by = {}
for s in csv.DictReader(open(pvd / "demo_right/timeline.csv")):
    cls = int(s["marks"].split(";")[0].split(":")[0])
    if cls < 0:
        continue
    a = float(s["src_from_s"])
    c = cands[(s["src"], round(a + 6, 2))]
    cap = cv2.VideoCapture(str(pvd / s["src"]))
    cap.set(cv2.CAP_PROP_POS_MSEC, (a + 6) * 1000)
    ok_, f = cap.read()
    h, w = f.shape[:2]
    cx, cy, sw = float(c["cx_frac"]) * w, float(c["cy_frac"]) * h, float(c["max_w_px"])
    for fill in (0.45, 0.6, 0.75, 0.85):
        side = int(sw / fill)
        x0, y0 = int(cx - side / 2), int(cy - side / 2)
        img = np.zeros((side, side, 3), np.uint8)
        sx0, sy0, sx1, sy1 = max(0, x0), max(0, y0), min(w, x0 + side), min(h, y0 + side)
        img[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = f[sy0:sy1, sx0:sx1]
        rgb = cv2.cvtColor(cv2.resize(img, (size, size), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)
        by[fill] = by.get(fill, 0) + (pred(rgb.astype(np.float32) / 127.5 - 1) == cls)
res["pvd_crops_by_fill"] = by
res["pvd_crops_total"] = f"{sum(by.values())}/44"
# tensor thật của bo (128) -> thu về size
gt = [int(r["class_id"]) for r in csv.DictReader(open(pvd / "demo_framed_freeze/gt.csv"))]
d = REPO / "05_firmware_esp32s3/traffic_sign_alert/results/espnn160_check_2026-12-18/nn160"
ok = n = 0
for log in sorted(d.glob("gt*.log")):
    dumps = parse_log(log)
    if not dumps:
        continue
    _, q, sc, zp, _ = dumps[-1]
    x = (q.astype(np.float32) - zp) * sc
    xs = cv2.resize(x, (size, size), interpolation=cv2.INTER_AREA)
    n += 1
    ok += pred(xs) == gt[int(log.name[2:4])]
res["board_tensors"] = f"{ok}/{n}"
print(json.dumps(res, ensure_ascii=False))
(run / "eval.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
