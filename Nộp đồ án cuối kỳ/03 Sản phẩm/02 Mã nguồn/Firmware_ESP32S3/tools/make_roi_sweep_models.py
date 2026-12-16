"""Sinh 4 model ROI Classifier INT8 (trọng số ngẫu nhiên) để đo arena và Invoke() trên bo.

Kiến trúc giống build_model() trong 03_models_benchmark/train_roi_classifier.py: MobileNetV2 (không top)
+ GlobalAveragePooling + Dropout + Dense softmax, batch cố định = 1, full INT8. Trọng số ngẫu nhiên nên
kết quả phân loại vô nghĩa: chỉ dùng cho số đo bộ nhớ và tốc độ (env "roi_sweep" của mock_inference_test).

Chạy từ gốc repo (cần tensorflow):
    python3 05_firmware_esp32s3/tools/make_roi_sweep_models.py
"""

from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path

import numpy as np

CONFIGS = (("roi_a050_128", 0.5, 128), ("roi_a035_128", 0.35, 128), ("roi_a050_96", 0.5, 96), ("roi_a035_96", 0.35, 96))


def build(alpha: float, size: int, num_classes: int, seed: int):
    import tensorflow as tf

    tf.keras.utils.set_random_seed(seed)
    backbone = tf.keras.applications.MobileNetV2(input_shape=(size, size, 3), alpha=alpha, include_top=False, weights=None)
    inputs = tf.keras.Input(shape=(size, size, 3), name="images")
    features = tf.keras.layers.GlobalAveragePooling2D()(backbone(inputs, training=False))
    dropped = tf.keras.layers.Dropout(0.25)(features)
    outputs = tf.keras.layers.Dense(num_classes, activation="softmax")(dropped)
    model = tf.keras.Model(inputs, outputs)
    # Trọng số ngẫu nhiên cho logits rất lớn, làm scale đầu vào SOFTMAX INT8 vượt giới hạn của TFLite Micro.
    # Thu nhỏ lớp Dense để logits cỡ ±4 như model đã huấn luyện.
    probe = tf.keras.Model(inputs, features)(np.random.default_rng(seed + 1).uniform(-1, 1, (8, size, size, 3)).astype(np.float32))
    dense = model.layers[-1]
    kernel, bias = dense.get_weights()
    scale = 4.0 / (np.abs(probe.numpy() @ kernel).max() + 1e-6)
    dense.set_weights([kernel * scale, bias])
    return model


def to_int8(model, size: int, seed: int) -> bytes:
    import tensorflow as tf

    calib = np.random.default_rng(seed).uniform(-1, 1, (64, size, size, 3)).astype(np.float32)
    with tempfile.TemporaryDirectory() as tmp:
        model.export(tmp, input_signature=[tf.TensorSpec([1, size, size, 3], tf.float32)], verbose=False)
        conv = tf.lite.TFLiteConverter.from_saved_model(tmp)
        conv.optimizations = [tf.lite.Optimize.DEFAULT]
        conv.representative_dataset = lambda: ([calib[i : i + 1]] for i in range(len(calib)))
        conv.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
        conv.inference_input_type = tf.int8
        conv.inference_output_type = tf.int8
        return conv.convert()


def inspect(blob: bytes) -> dict:
    import tensorflow as tf

    ip = tf.lite.Interpreter(model_content=blob)
    tensors = {t["index"]: t for t in ip.get_tensor_details()}
    macs = 0
    ops = set()
    for op in ip._get_ops_details():
        name = op["op_name"]
        ops.add(name)
        out = tensors[op["outputs"][0]]["shape"]
        if name in ("CONV_2D", "DEPTHWISE_CONV_2D", "FULLY_CONNECTED"):
            w = tensors[op["inputs"][1]]["shape"]
            if name == "CONV_2D":
                k = w[1] * w[2] * w[3]
            elif name == "DEPTHWISE_CONV_2D":
                k = w[1] * w[2]
            else:
                k = w[1]
            macs += int(np.prod(out)) * int(k)
    return {"tflite_bytes": len(blob), "mmac": round(macs / 1e6, 1), "ops": sorted(ops)}


def write_header(path: Path, symbol: str, blob: bytes) -> None:
    rows = [", ".join(f"0x{b:02x}" for b in blob[i : i + 16]) for i in range(0, len(blob), 16)]
    path.write_text(
        f"// Sinh bởi 05_firmware_esp32s3/tools/make_roi_sweep_models.py - trọng số ngẫu nhiên, chỉ để đo.\n"
        f"#pragma once\n\n"
        f"alignas(16) static const unsigned char {symbol}[] = {{\n  " + ",\n  ".join(rows) + "\n};\n"
        f"static const unsigned int {symbol}_len = {len(blob)};\n",
        encoding="utf-8",
    )


def main() -> None:
    repo = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=repo / "AI_TinyML" / "04_tinyml_optimization" / "roi_sweep")
    parser.add_argument("--classes", type=int, default=11, help="10 lớp biển + 1 lớp nền")
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    summary = {}
    for name, alpha, size in CONFIGS:
        blob = to_int8(build(alpha, size, args.classes, args.seed), size, args.seed)
        (args.out / f"{name}.tflite").write_bytes(blob)
        write_header(args.out / f"{name}.h", f"g_{name}", blob)
        summary[name] = {"alpha": alpha, "imgsz": size, "classes": args.classes, **inspect(blob)}
        print(name, json.dumps(summary[name], ensure_ascii=False))
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
