"""Run raw detections through the same metric engine, including Full INT8 I/O."""

from __future__ import annotations

import json
from pathlib import Path
import time

import numpy as np
from PIL import Image

from detection_metrics import calculate_metrics, save_metrics
from mobilenetv2_ssd import (_decode_predictions, _split_images, build_anchors,
                             load_data_config, read_yolo_annotation)


def ssd_feature_shapes(imgsz: int):
    sizes = [(imgsz + 7) // 8, (imgsz + 7) // 8, (imgsz + 15) // 16]
    for _ in range(3):
        sizes.append((sizes[-1] + 1) // 2)
    return [(x, x) for x in sizes]


def quantize_tensor(values: np.ndarray, detail: dict) -> np.ndarray:
    dtype = detail["dtype"]
    if not np.issubdtype(dtype, np.integer):
        return values.astype(dtype)
    scale, zero = detail["quantization"]
    if scale <= 0:
        raise ValueError("Missing/invalid input quantization scale")
    limits = np.iinfo(dtype)
    scaled = values.astype(np.float32) / np.float32(scale)
    # Match firmware build_lut(): lroundf(x / scale) + zero_point (ties away from zero).
    rounded = np.copysign(np.floor(np.abs(scaled) + np.float32(.5)), scaled)
    return np.clip(rounded + zero, limits.min, limits.max).astype(dtype)


def dequantize_tensor(values: np.ndarray, detail: dict) -> np.ndarray:
    if not np.issubdtype(detail["dtype"], np.integer):
        return values.astype(np.float32)
    scale, zero = detail["quantization"]
    if scale <= 0:
        raise ValueError("Missing/invalid output quantization scale")
    return (values.astype(np.float32) - zero) * scale


def _runtime_device(variable) -> str:
    device = getattr(variable, "device", None)
    if device is None:
        device = getattr(getattr(variable, "value", None), "device", "unknown")
    return str(device)


def _tflite_predictor(weights: Path, imgsz: int, num_classes: int):
    import tensorflow as tf
    interpreter = tf.lite.Interpreter(model_path=str(weights), num_threads=2)
    interpreter.allocate_tensors()
    inputs, outputs = interpreter.get_input_details(), interpreter.get_output_details()
    if len(inputs) != 1:
        raise ValueError("Expected one image input")
    inp = inputs[0]
    if list(inp["shape"]) != [1, imgsz, imgsz, 3] or list(inp.get("shape_signature", inp["shape"])) != [1, imgsz, imgsz, 3]:
        raise ValueError(f"TFLite requires a fixed NHWC batch-one export, got {inp['shape_signature']}")
    class_out = [d for d in outputs if len(d["shape"]) == 3 and d["shape"][-1] == num_classes + 1]
    box_out = [d for d in outputs if len(d["shape"]) == 3 and d["shape"][-1] == 4]
    if len(outputs) != 2 or len(class_out) != 1 or len(box_out) != 1:
        raise ValueError("INT8 comparison currently supports the firmware SSD contract [1,A,C+1]+[1,A,4].")
    anchors = build_anchors(ssd_feature_shapes(imgsz))
    if int(class_out[0]["shape"][1]) != len(anchors) or int(box_out[0]["shape"][1]) != len(anchors):
        raise ValueError("SSD output/anchor shapes do not match")

    def predict(path: Path):
        with Image.open(path) as image:
            pixels = np.asarray(image.convert("RGB").resize((imgsz, imgsz)), dtype=np.float32) / 127.5 - 1.
        interpreter.set_tensor(inp["index"], quantize_tensor(pixels[None], inp))
        interpreter.invoke()
        logits = dequantize_tensor(interpreter.get_tensor(class_out[0]["index"]), class_out[0])[0]
        boxes = dequantize_tensor(interpreter.get_tensor(box_out[0]["index"]), box_out[0])[0]
        return _decode_predictions(logits, boxes, anchors, num_classes)

    io = {"input_dtype": np.dtype(inp["dtype"]).name,
          "output_dtypes": [np.dtype(d["dtype"]).name for d in outputs],
          "input_shape": inp["shape"].tolist()}
    return predict, io


def evaluate_checkpoint(weights: Path, data: Path, output: Path, *, imgsz=160, split="val", confidence=None, device=None,
                        require_int8=False):
    config, root, names = load_data_config(data)
    if split not in ("val", "test") or not config.get(split):
        raise ValueError(f"Missing/invalid split: {split}")
    if split == "test" and confidence is None:
        raise ValueError("Select --conf on validation before evaluating test")
    if confidence is not None and not 0.001 <= confidence <= 1:
        raise ValueError("Confidence must be in [0.001,1] (prediction score floor is 0.001)")
    images = _split_images(config[split], root)
    if not images:
        raise ValueError("Empty evaluation split")
    io = {}
    if weights.suffix == ".keras":
        import tensorflow as tf
        model = tf.keras.models.load_model(weights, compile=False)
        if tuple(model.input_shape[1:]) != (imgsz, imgsz, 3) or model.output_shape[0][-1] != len(names) + 1:
            raise ValueError("Keras shape/classes do not match dataset/imgsz")
        anchors = build_anchors(ssd_feature_shapes(imgsz))
        if model.output_shape[0][1] != len(anchors):
            raise ValueError("Keras anchor contract mismatch")

        @tf.function(input_signature=[tf.TensorSpec((1, imgsz, imgsz, 3), tf.float32)])
        def infer(pixels):
            return model(pixels, training=False)

        def predict(path):
            with Image.open(path) as image:
                pixels = np.asarray(image.convert("RGB").resize((imgsz, imgsz)), dtype=np.float32) / 127.5 - 1.
            logits, boxes = infer(pixels[None])
            return _decode_predictions(logits[0], boxes[0], anchors, len(names))
        io.update(input_dtype="float32", runtime_device=_runtime_device(model.weights[0]))
    elif weights.suffix == ".tflite":
        predict, io = _tflite_predictor(weights, imgsz, len(names))
        if require_int8 and (io["input_dtype"] != "int8" or any(d != "int8" for d in io["output_dtypes"])):
            raise ValueError("TFlite input and all outputs must be int8")
        io["runtime_device"] = "CPU TFLite interpreter"
    elif weights.suffix in (".pt", ".onnx"):
        from ultralytics import YOLO
        model = YOLO(str(weights), task="detect")

        def predict(path):
            result = model.predict(str(path), imgsz=imgsz, batch=1, rect=False, conf=0.001,
                                   iou=0.7, max_det=300, device=device, verbose=False)[0]
            if [result.names[i] for i in range(len(result.names))] != names:
                raise ValueError("Model class names/order differ from dataset contract")
            return [(int(cls), float(score), box.tolist()) for cls, score, box in
                    zip(result.boxes.cls.cpu().numpy(), result.boxes.conf.cpu().numpy(), result.boxes.xyxyn.cpu().numpy())]
        io["input_dtype"] = "float32"
    else:
        raise ValueError("Supported checkpoints: .pt/.onnx/.keras/.tflite")

    # Warm up separately; host timing includes image preprocessing + inference + postprocessing.
    predict(images[0])
    predictions, ground_truths, elapsed = [], [], []
    for index, path in enumerate(images, 1):
        start = time.perf_counter()
        predictions.append(predict(path))
        elapsed.append(time.perf_counter() - start)
        ground_truths.append(read_yolo_annotation(path, len(names)))
        if index % 100 == 0:
            print(f"{weights.name}: {index}/{len(images)} images", flush=True)
    metrics, confusion = calculate_metrics(ground_truths, predictions, names, confidence)
    from dataset_audit import sha256
    metrics.update(model=weights.parent.parent.name if weights.parent.name == "weights" else weights.parent.name,
                   weights=str(weights.resolve()), data_yaml=str(data.resolve()), split=split, imgsz=imgsz,
                   weights_sha256=sha256(weights),
                   latency_ms_host_pipeline=float(np.mean(elapsed) * 1000), timing_device=device or "runtime default",
                   timing_note="host image loading/preprocessing/inference/postprocessing, batch 1, one warmup; not ESP32 latency",
                   nms_iou=0.7, score_floor=0.001, max_det=300, **io)
    return save_metrics(metrics, confusion, names, output)
