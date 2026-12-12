#!/usr/bin/env python3
"""Thử lại lượng tử hoá INT8 của S8 (không train lại): đổi tập calibration, so độ khớp FP32/INT8.

Đầu vào: Keras FP32 của S8 (SHA cd93e2b5…), thư mục calibration, bộ 63 mẫu K5.3 (images/ + demo_samples.csv).
Đầu ra: <out>/<variant>.tflite và bảng so sánh in ra stdout + <out>/summary.json.
Bộ 63 mẫu chỉ dùng để ĐO, không dùng để calibrate.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import tensorflow as tf
from PIL import Image, ImageEnhance, ImageFilter

NAMES = ["cam_di_nguoc_chieu", "cam_re_trai", "cam_re_phai", "cam_quay_dau", "cam_xe_mo_to",
         "vong_xuyen", "toc_do_40", "toc_do_50", "toc_do_60", "di_cham", "background"]


def load(p: Path, size=128) -> np.ndarray:
    a = np.asarray(Image.open(p).convert("RGB").resize((size, size)), dtype=np.float32)
    return a / 127.5 - 1.0


def augment(p: Path, rng: np.random.Generator, n: int, size=128) -> list[np.ndarray]:
    """Biến đổi quang học/hình học nhẹ, KHÔNG lật ngang (rẽ trái/phải đổi nghĩa)."""
    base = Image.open(p).convert("RGB")
    out = []
    for _ in range(n):
        im = base
        w, h = im.size
        s = rng.uniform(0.75, 1.0)  # zoom/crop như ROI lệch tâm
        cw, ch = int(w * s), int(h * s)
        x0, y0 = int(rng.uniform(0, w - cw + 1)), int(rng.uniform(0, h - ch + 1))
        im = im.crop((x0, y0, x0 + cw, y0 + ch))
        im = ImageEnhance.Brightness(im).enhance(rng.uniform(0.5, 1.5))
        im = ImageEnhance.Contrast(im).enhance(rng.uniform(0.6, 1.4))
        im = ImageEnhance.Color(im).enhance(rng.uniform(0.6, 1.3))
        if rng.random() < 0.4:
            im = im.filter(ImageFilter.GaussianBlur(rng.uniform(0.3, 1.2)))
        a = np.asarray(im.resize((size, size)), dtype=np.float32) / 127.5 - 1.0
        out.append(a)
    return out


def convert(keras_path: Path, calib: np.ndarray) -> bytes:
    model = tf.keras.models.load_model(keras_path, compile=False)
    conv = tf.lite.TFLiteConverter.from_keras_model(model)
    conv.optimizations = [tf.lite.Optimize.DEFAULT]

    def rep():
        for i in range(len(calib)):
            yield [calib[i:i + 1]]

    conv.representative_dataset = rep
    conv.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
    conv.inference_input_type = tf.int8
    conv.inference_output_type = tf.int8
    return conv.convert()


def run_int8(tfl: bytes, x: np.ndarray) -> np.ndarray:
    it = tf.lite.Interpreter(model_content=tfl)
    it.allocate_tensors()
    i, o = it.get_input_details()[0], it.get_output_details()[0]
    si, zi = i["quantization"]
    so, zo = o["quantization"]
    res = []
    for k in range(len(x)):
        q = np.clip(np.round(x[k:k + 1] / si + zi), -128, 127).astype(np.int8)
        it.set_tensor(i["index"], q)
        it.invoke()
        res.append((it.get_tensor(o["index"]).astype(np.float32) - zo) * so)
    return np.concatenate(res)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--keras", type=Path, required=True)
    ap.add_argument("--calib", type=Path, action="append", required=True, help="thư mục calibration (lặp được)")
    ap.add_argument("--bench", type=Path, required=True, help="thư mục gói K5.3 (images/, demo_samples.csv)")
    ap.add_argument("--ref-tflite", type=Path, help="tflite S8 gốc để so")
    ap.add_argument("--variants", default="base,aug4")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(42)

    calib_paths = sorted({p for d in a.calib for p in d.rglob("*.jpg")}, key=lambda p: p.name)
    rows = list(csv.DictReader(open(a.bench / "demo_samples.csv", encoding="utf-8")))
    xb = np.stack([load(a.bench / "images" / r["image"]) for r in rows])
    yb = np.array([int(r["class_id"]) for r in rows])
    xc = np.stack([load(p) for p in calib_paths])

    model = tf.keras.models.load_model(a.keras, compile=False)
    fb = model.predict(xb, verbose=0)
    fc = model.predict(xc, verbose=0)

    results = {}

    def report(name, tfl):
        pb = run_int8(tfl, xb)
        pc = run_int8(tfl, xc)
        r = {
            "sha256": hashlib.sha256(tfl).hexdigest(),
            "bytes": len(tfl),
            "bench_acc_int8": int((pb.argmax(1) == yb).sum()),
            "bench_agree_fp32": int((pb.argmax(1) == fb.argmax(1)).sum()),
            "calib_agree_fp32": int((pc.argmax(1) == fc.argmax(1)).sum()),
            "bench_mean_abs_prob_err": float(np.abs(pb - fb).mean()),
            "per_sample": [NAMES[k] for k in pb.argmax(1)],
        }
        results[name] = r
        print(f"{name:10s} acc63={r['bench_acc_int8']:2d}/63 agree63={r['bench_agree_fp32']:2d}/63 "
              f"agree_calib={r['calib_agree_fp32']}/{len(xc)} |dp|={r['bench_mean_abs_prob_err']:.4f} "
              f"sha={r['sha256'][:10]}", flush=True)

    print(f"FP32       acc63={(fb.argmax(1) == yb).sum():2d}/63  calib={len(xc)} ảnh")
    results["fp32"] = {"bench_acc": int((fb.argmax(1) == yb).sum()), "per_sample": [NAMES[k] for k in fb.argmax(1)]}
    if a.ref_tflite:
        report("s8_ref", a.ref_tflite.read_bytes())
    for v in a.variants.split(","):
        if v == "base":
            cal = xc
        elif v.startswith("aug"):
            n = int(v[3:])
            cal = np.stack([x for p in calib_paths for x in augment(p, rng, n)] + list(xc))
        else:
            raise SystemExit(f"variant lạ: {v}")
        tfl = convert(a.keras, cal.astype(np.float32))
        (a.out / f"{v}.tflite").write_bytes(tfl)
        report(v, tfl)
    results["samples"] = [r["sample_id"] for r in rows]
    results["truth"] = [r["class_name"] for r in rows]
    (a.out / "summary.json").write_text(json.dumps(results, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
