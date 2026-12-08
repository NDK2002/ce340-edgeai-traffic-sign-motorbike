"""Create a self-contained batch-one handoff for the TinyML team."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import zipfile

os.environ.setdefault("TF_USE_LEGACY_KERAS", "1")

from dataset_audit import sha256


def export_keras(model, output: Path, imgsz: int) -> dict:
    import numpy as np
    import tensorflow as tf

    if tuple(model.input_shape[1:]) != (imgsz, imgsz, 3):
        raise ValueError(f"Keras input shape {model.input_shape} does not match imgsz={imgsz}")
    image = tf.keras.Input(batch_shape=(1, imgsz, imgsz, 3), name="image")
    fixed = tf.keras.models.clone_model(model, input_tensors=image)
    fixed.set_weights(model.get_weights())
    fixed.save(output / "mobilenetv2_ssd.keras")

    @tf.function(input_signature=[tf.TensorSpec((1, imgsz, imgsz, 3), tf.float32, name="image")])
    def serve(pixels):
        classes, boxes = fixed(pixels, training=False)
        return {"class_logits": classes, "box_offsets": boxes}

    saved = output / "saved_model"
    tf.saved_model.save(fixed, str(saved), signatures={"serving_default": serve})
    signature = tf.saved_model.load(str(saved)).signatures["serving_default"]
    spec = signature.structured_input_signature[1]["image"]
    if spec.shape.as_list() != [1, imgsz, imgsz, 3]:
        raise ValueError(f"Export did not freeze the batch: {spec}")
    sample = tf.random.stateless_uniform([1, imgsz, imgsz, 3], seed=[42, 1], minval=-1., maxval=1.)
    expected = model(sample, training=False)
    actual = signature(image=sample)
    for name, reference in zip(("class_logits", "box_offsets"), expected):
        np.testing.assert_allclose(actual[name].numpy(), reference.numpy(), atol=1e-5, rtol=1e-4)
    return {"input_shape": spec.shape.as_list(), "input_layout": "NHWC",
            "preprocessing": "RGB, PIL bicubic resize, float32 / 127.5 - 1.0",
            "output_shapes": {key: value.shape.as_list() for key, value in actual.items()},
            "output_semantics": "SSD raw class logits (background last) and encoded box offsets; host NMS",
            "numeric_parity": "passed", "tflm_device_verified": False}


def package_handoff(weights: Path, output: Path, imgsz: int, evidence: list[Path]) -> Path:
    weights, output = weights.resolve(), output.resolve()
    if output.with_suffix(".zip").exists():
        raise FileExistsError(output.with_suffix(".zip"))
    if output.exists():
        raise FileExistsError(f"Choose a new handoff directory: {output}")
    if not weights.is_file():
        raise FileNotFoundError(weights)
    for item in evidence:
        if not item.is_file():
            raise FileNotFoundError(item)
    output.mkdir(parents=True)
    if weights.suffix == ".keras":
        import tensorflow as tf
        model = tf.keras.models.load_model(weights, compile=False)
        details = export_keras(model, output, imgsz)
    elif weights.suffix == ".pt":
        import numpy as np
        import onnx
        import onnxruntime as ort
        from ultralytics import YOLO
        checkpoint = output / "best.pt"
        shutil.copy2(weights, checkpoint)
        trained = YOLO(str(checkpoint))
        artifact = Path(trained.export(format="onnx", imgsz=imgsz, batch=1, dynamic=False,
                                      simplify=False, nms=False, device="cpu"))
        onnx.checker.check_model(onnx.load(artifact))
        session = ort.InferenceSession(str(artifact), providers=["CPUExecutionProvider"])
        spec = session.get_inputs()[0]
        if spec.shape != [1, 3, imgsz, imgsz]:
            raise ValueError(f"ONNX shape is not fixed batch one: {spec.shape}")
        sample = np.random.default_rng(42).random(spec.shape, dtype=np.float32)
        actual = session.run(None, {spec.name: sample})[0]
        import torch
        with torch.no_grad():
            expected = trained.model(torch.from_numpy(sample))
        if isinstance(expected, (list, tuple)):
            expected = expected[0]
        np.testing.assert_allclose(actual, expected.cpu().numpy(), atol=1e-3, rtol=1e-3)
        details = {"input_shape": spec.shape, "input_layout": "NCHW",
                   "preprocessing": "RGB, Ultralytics letterbox, float32 / 255.0",
                   "class_names": trained.names, "output_shapes": [list(actual.shape)],
                   "numeric_parity": "passed", "tflm_device_verified": False}
    else:
        raise ValueError("Expected a trained .keras or .pt checkpoint")
    for index, item in enumerate(evidence):
        shutil.copy2(item, output / f"evidence_{index}_{item.name}")
    manifest = {"source_checkpoint": str(weights), "source_sha256": sha256(weights),
                "imgsz": imgsz, "export_batch": 1, **details,
                "files": {p.relative_to(output).as_posix(): sha256(p)
                          for p in sorted(output.rglob("*")) if p.is_file()}}
    (output / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    archive = output.with_suffix(".zip")
    with zipfile.ZipFile(archive, "x", zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(output.rglob("*")):
            if path.is_file():
                zf.write(path, Path(output.name) / path.relative_to(output))
    with zipfile.ZipFile(archive) as zf:
        if zf.testzip() is not None:
            raise RuntimeError("ZIP integrity check failed")
    return archive


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--weights", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--imgsz", type=int, choices=(160, 192, 320), default=160)
    parser.add_argument("--evidence", nargs="*", type=Path, default=[])
    args = parser.parse_args()
    print(package_handoff(args.weights, args.output, args.imgsz, args.evidence))


if __name__ == "__main__":
    main()
