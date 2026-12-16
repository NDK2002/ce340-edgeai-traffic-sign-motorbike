#!/usr/bin/env python3
"""Đổi checkpoint S8 (export batch 1) thành checkpoint batch động để --warm-start train_roi_classifier.py.

Gói `ROI_MobileNetV2_11classes_v2.zip` có `mobilenetv2_roi_cls.keras` (SHA cd93e2b5…) với input (1,128,128,3)
và được lưu bằng Keras mới (3.16): Keras 3.5 của môi trường train (TF 2.17 + numpy<2) không đọc được, còn
Keras 3.16 không ghi được .keras khi numpy<2. Vì vậy tách 2 bước, mỗi bước một venv:

  # venv Keras 3.16 (tensorflow==2.17.1 keras==3.16.0 "numpy<2"): đọc trọng số
  python s8_to_dynamic_batch.py dump  --src mobilenetv2_roi_cls.keras --npz s8_weights.npz
  # venv train (requirements.txt + keras==3.5.0): dựng lại build_model(128, 0.5), nạp trọng số, kiểm tra, lưu
  python s8_to_dynamic_batch.py build --npz s8_weights.npz --out s8_dynamic_batch.keras

Bước build so đầu ra với đầu ra mẫu lưu ở bước dump (lệch tối đa phải < 1e-5).
"""
from __future__ import annotations

import argparse
import importlib.util
from pathlib import Path

import numpy as np

PROBE = np.random.default_rng(0).uniform(-1, 1, (4, 128, 128, 3)).astype("float32")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["dump", "build"])
    ap.add_argument("--src", type=Path)
    ap.add_argument("--npz", type=Path, required=True)
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()

    if a.mode == "dump" and a.src is None:
        ap.error("--src is required when mode=dump")
    if a.mode == "dump" and not a.src.is_file():
        ap.error(f"--src does not exist: {a.src}")
    if a.mode == "build" and a.out is None:
        ap.error("--out is required when mode=build")
    if not a.npz.is_file():
        ap.error(f"--npz does not exist: {a.npz}")

    import keras

    if a.mode == "dump":
        src = keras.models.load_model(a.src, compile=False)
        ref = np.concatenate([src(PROBE[i:i + 1], training=False).numpy() for i in range(len(PROBE))])
        np.savez(a.npz, *src.get_weights(), probe_out=ref)
        print(f"keras {keras.__version__}: {len(src.get_weights())} mảng trọng số -> {a.npz}")
        return 0

    spec = importlib.util.spec_from_file_location("train_roi_classifier",
                                                  Path(__file__).with_name("train_roi_classifier.py"))
    t = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(t)
    t.NUM_CLASSES = 11
    z = np.load(a.npz)
    weights = [z[f"arr_{i}"] for i in range(len(z.files) - 1)]
    model, _ = t.build_model(128, 0.5)
    model.set_weights(weights)
    model.save(a.out)
    back = keras.models.load_model(a.out, compile=False)
    diff = float(np.abs(back(PROBE, training=False).numpy() - z["probe_out"]).max())
    print(f"keras {keras.__version__}: {back.input_shape} -> {a.out}; lệch tối đa so với S8 = {diff:.2e}")
    if diff > 1e-5:
        raise SystemExit("đầu ra lệch S8, không dùng checkpoint này")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
