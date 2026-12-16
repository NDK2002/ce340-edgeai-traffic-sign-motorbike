"""Small TensorFlow SSD detector with a MobileNetV2 backbone.

The module keeps dataset parsing, anchor matching, training, and evaluation
local to the project so the Keras model can be passed to the TensorFlow/TFLite
optimization branch.
"""

from __future__ import annotations

import json
import math
import os
import csv
from pathlib import Path
from typing import Any
from importlib.metadata import version as package_version

# TFMOT currently integrates with Keras 2. Set this before importing TensorFlow
# so the saved `.keras` model uses the same Keras API expected by the optimizer.
os.environ.setdefault("TF_USE_LEGACY_KERAS", "1")

import numpy as np
import yaml
from PIL import Image


ANCHORS_PER_CELL = 4
CENTER_VARIANCE = 0.1
SIZE_VARIANCE = 0.2


def load_data_config(data_yaml: Path) -> tuple[dict[str, Any], Path, list[str]]:
    data_yaml = data_yaml.expanduser().resolve()
    config = yaml.safe_load(data_yaml.read_text(encoding="utf-8"))
    if not isinstance(config, dict) or int(config.get("nc", 0)) < 1 or "names" not in config:
        raise ValueError(f"data.yaml phải khai báo nc và names hợp lệ: {data_yaml}")
    root = Path(config.get("path") or data_yaml.parent)
    if not root.is_absolute():
        root = (data_yaml.parent / root).resolve()
    names_config = config["names"]
    if isinstance(names_config, dict):
        names = [str(names_config[i]) for i in range(int(config["nc"]))]
    else:
        names = [str(name) for name in names_config]
    if len(names) != int(config["nc"]):
        raise ValueError("Số tên lớp trong data.yaml không khớp nc.")
    return config, root, names


def _split_images(split_value: Any, root: Path) -> list[Path]:
    if isinstance(split_value, list):
        entries = split_value
    else:
        entries = [split_value]
    paths: list[Path] = []
    image_suffixes = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
    for entry in entries:
        path = Path(str(entry))
        if not path.is_absolute():
            path = root / path
        if path.is_dir():
            paths.extend(p for p in path.rglob("*") if p.suffix.lower() in image_suffixes)
        elif path.is_file() and path.suffix.lower() in image_suffixes:
            paths.append(path)
        elif path.is_file():
            for line in path.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                item = Path(line.strip())
                paths.append(item if item.is_absolute() else (root / item).resolve())
        else:
            raise FileNotFoundError(f"Không tìm thấy split dữ liệu: {path}")
    return sorted(set(path.resolve() for path in paths))


def _label_path(image_path: Path) -> Path:
    parts = list(image_path.parts)
    image_index = next((i for i, part in enumerate(parts) if part.lower() == "images"), None)
    if image_index is not None:
        parts[image_index] = "labels"
        return Path(*parts).with_suffix(".txt")
    return image_path.parent.parent / "labels" / f"{image_path.stem}.txt"


def read_yolo_annotation(image_path: Path, num_classes: int) -> np.ndarray:
    label_path = _label_path(image_path)
    if not label_path.exists():
        return np.zeros((0, 5), dtype=np.float32)
    rows = []
    for line_number, line in enumerate(label_path.read_text(encoding="utf-8").splitlines(), start=1):
        fields = line.split()
        if len(fields) != 5:
            raise ValueError(f"Nhãn YOLO cần đúng 5 cột tại {label_path}:{line_number}")
        values = np.asarray([float(value) for value in fields], dtype=np.float64)
        if not np.isfinite(values).all():
            raise ValueError(f"Nhãn có giá trị không hữu hạn tại {label_path}:{line_number}")
        cls, cx, cy, width, height = values
        box_inside_image = (
            cx - width / 2 >= -1e-6
            and cy - height / 2 >= -1e-6
            and cx + width / 2 <= 1 + 1e-6
            and cy + height / 2 <= 1 + 1e-6
        )
        if (
            cls != int(cls)
            or not 0 <= int(cls) < num_classes
            or width <= 0
            or height <= 0
            or not box_inside_image
        ):
            raise ValueError(f"Nhãn YOLO ngoài phạm vi tại {label_path}:{line_number}: {line}")
        rows.append((int(cls), cx, cy, width, height))
    return np.asarray(rows, dtype=np.float32).reshape((-1, 5))


def _corners(boxes: np.ndarray) -> np.ndarray:
    center = boxes[:, :2]
    half = boxes[:, 2:] / 2
    return np.concatenate((center - half, center + half), axis=1)


def _iou_matrix(boxes_a: np.ndarray, boxes_b: np.ndarray) -> np.ndarray:
    if not len(boxes_a) or not len(boxes_b):
        return np.zeros((len(boxes_a), len(boxes_b)), dtype=np.float32)
    a, b = _corners(boxes_a), _corners(boxes_b)
    top_left = np.maximum(a[:, None, :2], b[None, :, :2])
    bottom_right = np.minimum(a[:, None, 2:], b[None, :, 2:])
    extent = np.maximum(bottom_right - top_left, 0)
    intersection = extent[..., 0] * extent[..., 1]
    area_a = np.prod(np.maximum(a[:, 2:] - a[:, :2], 0), axis=1)
    area_b = np.prod(np.maximum(b[:, 2:] - b[:, :2], 0), axis=1)
    return intersection / np.maximum(area_a[:, None] + area_b[None, :] - intersection, 1e-8)


def _iou_xyxy(box: np.ndarray, boxes: np.ndarray) -> np.ndarray:
    if not len(boxes):
        return np.zeros((0,), dtype=np.float32)
    top_left = np.maximum(box[None, :2], boxes[:, :2])
    bottom_right = np.minimum(box[None, 2:], boxes[:, 2:])
    extent = np.maximum(bottom_right - top_left, 0)
    intersection = extent[:, 0] * extent[:, 1]
    area_a = max(float(box[2] - box[0]), 0.0) * max(float(box[3] - box[1]), 0.0)
    area_b = np.maximum(boxes[:, 2] - boxes[:, 0], 0) * np.maximum(boxes[:, 3] - boxes[:, 1], 0)
    return intersection / np.maximum(area_a + area_b - intersection, 1e-8)


def build_anchors(feature_shapes: list[tuple[int, int]]) -> np.ndarray:
    scales = np.linspace(0.08, 0.90, len(feature_shapes) + 1, dtype=np.float32)
    anchors: list[tuple[float, float, float, float]] = []
    for level, (height, width) in enumerate(feature_shapes):
        scale = float(scales[level])
        next_scale = float(scales[level + 1])
        extra = math.sqrt(scale * next_scale)
        sizes = (
            (scale, scale),
            (extra, extra),
            (scale * math.sqrt(2), scale / math.sqrt(2)),
            (scale / math.sqrt(2), scale * math.sqrt(2)),
        )
        for row in range(height):
            for col in range(width):
                center_x, center_y = (col + 0.5) / width, (row + 0.5) / height
                anchors.extend((center_x, center_y, box_w, box_h) for box_w, box_h in sizes)
    return np.asarray(anchors, dtype=np.float32)


def build_model(num_classes: int, imgsz: int, backbone_weights: str | None = "imagenet", alpha: float = 1.0):
    import tensorflow as tf

    image = tf.keras.Input(shape=(imgsz, imgsz, 3), name="image_normalized_minus1_to_1")
    backbone = tf.keras.applications.MobileNetV2(
        input_shape=(imgsz, imgsz, 3), include_top=False, weights=backbone_weights, input_tensor=image, alpha=alpha
    )
    feature_names = ("block_4_expand_relu", "block_6_expand_relu", "block_13_expand_relu")
    features = [backbone.get_layer(name).output for name in feature_names]
    extra = features[-1]
    for i in range(3):
        extra = tf.keras.layers.Conv2D(128, 1, activation="relu", name=f"ssd_extra_{i}_reduce")(extra)
        extra = tf.keras.layers.Conv2D(
            256, 3, strides=2, padding="same", activation="relu", name=f"ssd_extra_{i}_down"
        )(extra)
        features.append(extra)

    class_outputs, box_outputs, feature_shapes = [], [], []
    for level, feature in enumerate(features):
        shape = feature.shape
        feature_shapes.append((int(shape[1]), int(shape[2])))
        classes = tf.keras.layers.Conv2D(
            ANCHORS_PER_CELL * (num_classes + 1), 3, padding="same", name=f"ssd_class_{level}"
        )(feature)
        boxes = tf.keras.layers.Conv2D(
            ANCHORS_PER_CELL * 4, 3, padding="same", name=f"ssd_box_{level}"
        )(feature)
        class_outputs.append(tf.keras.layers.Reshape((-1, num_classes + 1))(classes))
        box_outputs.append(tf.keras.layers.Reshape((-1, 4))(boxes))

    class_logits = tf.keras.layers.Concatenate(axis=1, name="class_logits")(class_outputs)
    box_offsets = tf.keras.layers.Concatenate(axis=1, name="box_offsets")(box_outputs)
    model = tf.keras.Model(image, (class_logits, box_offsets), name="mobilenetv2_ssd")
    anchors = build_anchors(feature_shapes)
    if model.output[0].shape[1] != len(anchors):
        raise RuntimeError("Số SSD anchors không khớp số đầu ra của model.")
    return model, anchors, backbone


def match_targets(annotations: np.ndarray, anchors: np.ndarray, num_classes: int) -> tuple[np.ndarray, np.ndarray]:
    target_classes = np.full((len(anchors),), num_classes, dtype=np.int32)  # last id is background
    target_offsets = np.zeros((len(anchors), 4), dtype=np.float32)
    if not len(annotations):
        return target_classes, target_offsets
    gt_classes = annotations[:, 0].astype(np.int32)
    gt_boxes = annotations[:, 1:5]
    overlaps = _iou_matrix(anchors, gt_boxes)
    matched_gt = np.argmax(overlaps, axis=1)
    positive = overlaps.max(axis=1) >= 0.5
    forced_anchors: set[int] = set()
    gt_order = np.argsort(overlaps.max(axis=0))[::-1]
    for gt_id in gt_order:
        for anchor_id in np.argsort(overlaps[:, gt_id])[::-1]:
            if int(anchor_id) not in forced_anchors:
                forced_anchors.add(int(anchor_id))
                positive[anchor_id] = True
                matched_gt[anchor_id] = gt_id
                break
    target_classes[positive] = gt_classes[matched_gt[positive]]
    matched = gt_boxes[matched_gt[positive]]
    prior = anchors[positive]
    target_offsets[positive, :2] = (matched[:, :2] - prior[:, :2]) / (prior[:, 2:] * CENTER_VARIANCE)
    target_offsets[positive, 2:] = np.log(np.maximum(matched[:, 2:] / prior[:, 2:], 1e-6)) / SIZE_VARIANCE
    return target_classes, target_offsets


def _dataset(data_yaml: Path, split: str, imgsz: int, num_classes: int, anchors: np.ndarray):
    import tensorflow as tf

    config, root, _ = load_data_config(data_yaml)
    if split not in config or not config[split]:
        raise ValueError(f"data.yaml không có split '{split}'.")
    image_paths = _split_images(config[split], root)
    if not image_paths:
        raise ValueError(f"Split '{split}' không có ảnh: {data_yaml}")

    def generate():
        for image_path in image_paths:
            with Image.open(image_path) as image:
                pixels = np.asarray(image.convert("RGB").resize((imgsz, imgsz)), dtype=np.float32)
            pixels = pixels / 127.5 - 1.0
            annotations = read_yolo_annotation(image_path, num_classes)
            classes, offsets = match_targets(annotations, anchors, num_classes)
            yield pixels, classes, offsets

    signature = (
        tf.TensorSpec((imgsz, imgsz, 3), tf.float32),
        tf.TensorSpec((len(anchors),), tf.int32),
        tf.TensorSpec((len(anchors), 4), tf.float32),
    )
    return tf.data.Dataset.from_generator(generate, output_signature=signature), image_paths


def train_model(
    data_yaml: Path,
    output_dir: Path,
    imgsz: int = 320,
    epochs: int = 100,
    batch: int = 16,
    seed: int = 42,
    learning_rate: float = 1e-4,
    backbone_weights: str | None = "imagenet",
    freeze_backbone: bool = False,
    initial_checkpoint: Path | None = None,
    alpha: float = 1.0,
    save_period: int = 5,
) -> Path:
    import tensorflow as tf

    tf.keras.utils.set_random_seed(seed)
    config, _, names = load_data_config(data_yaml)
    num_classes = int(config["nc"])
    model, anchors, backbone = build_model(num_classes, imgsz, backbone_weights, alpha=alpha)
    if initial_checkpoint is not None:
        initial = tf.keras.models.load_model(initial_checkpoint, compile=False)
        if (initial.input_shape[1:] != model.input_shape[1:]
                or [s[1:] for s in initial.output_shape] != [s[1:] for s in model.output_shape]):
            raise ValueError("Warm-start checkpoint input/classes/anchors do not match this run.")
        try:
            model.set_weights(initial.get_weights())
        except ValueError as exc:
            raise ValueError("Warm-start architecture differs; pass the checkpoint's original --alpha.") from exc
    backbone.trainable = not freeze_backbone
    optimizer = tf.keras.optimizers.Adam(learning_rate=learning_rate)
    train_data, image_paths = _dataset(data_yaml, "train", imgsz, num_classes, anchors)
    train_data = train_data.shuffle(
        min(len(image_paths), 256), seed=seed, reshuffle_each_iteration=True
    ).batch(batch).prefetch(1)
    val_data, _ = _dataset(data_yaml, "val", imgsz, num_classes, anchors)
    val_data = val_data.batch(batch).prefetch(1)

    def detection_loss(target_classes, target_offsets, class_logits, box_offsets):
        class_loss = tf.nn.sparse_softmax_cross_entropy_with_logits(labels=target_classes, logits=class_logits)
        positive = target_classes < num_classes
        negative = tf.logical_not(positive)
        num_positive = tf.reduce_sum(tf.cast(positive, tf.int32), axis=1)
        # Rank negatives only so positive anchors do not consume the hard-negative budget.
        negative_loss = tf.where(negative, class_loss, tf.constant(-float("inf"), tf.float32))
        rank = tf.argsort(tf.argsort(-negative_loss, axis=1), axis=1)
        selected_negative = tf.logical_and(negative, rank < tf.maximum(3 * num_positive, 32)[:, None])
        selected = tf.logical_or(positive, selected_negative)
        normalizer = tf.maximum(tf.cast(num_positive, tf.float32), 1.0)
        classification = tf.reduce_sum(tf.where(selected, class_loss, 0.0), axis=1) / normalizer
        delta = tf.abs(target_offsets - box_offsets)
        smooth_l1 = tf.where(delta < 1.0, 0.5 * tf.square(delta), delta - 0.5)
        localization = tf.reduce_sum(tf.reduce_sum(smooth_l1, axis=-1) * tf.cast(positive, tf.float32), axis=1)
        return tf.reduce_mean(classification + localization / normalizer)

    @tf.function
    def train_step(images, target_classes, target_offsets):
        with tf.GradientTape() as tape:
            class_logits, box_offsets = model(images, training=True)
            loss = detection_loss(target_classes, target_offsets, class_logits, box_offsets)
        gradients = tape.gradient(loss, model.trainable_variables)
        optimizer.apply_gradients((g, v) for g, v in zip(gradients, model.trainable_variables) if g is not None)
        return loss

    output_dir.mkdir(parents=True, exist_ok=True)
    epoch_losses, validation_losses = [], []
    best_loss = float("inf")
    best_epoch = 0
    keras_path = output_dir / "mobilenetv2_ssd.keras"
    for epoch in range(epochs):
        losses = [(float(train_step(images, classes, offsets).numpy()), int(images.shape[0]))
                  for images, classes, offsets in train_data]
        epoch_loss = float(np.average([x[0] for x in losses], weights=[x[1] for x in losses]))
        val_losses = []
        for images, classes, offsets in val_data:
            logits, boxes = model(images, training=False)
            val_losses.append((float(detection_loss(classes, offsets, logits, boxes).numpy()), int(images.shape[0])))
        val_loss = float(np.average([x[0] for x in val_losses], weights=[x[1] for x in val_losses]))
        if not np.isfinite([epoch_loss, val_loss]).all():
            raise FloatingPointError("Non-finite training/validation loss; preserving earlier checkpoints.")
        epoch_losses.append(epoch_loss)
        validation_losses.append(val_loss)
        model.save(output_dir / "last.keras")
        if val_loss < best_loss:
            best_loss, best_epoch = val_loss, epoch + 1
            model.save(keras_path)
        if (epoch + 1) % save_period == 0:
            model.save(output_dir / f"epoch_{epoch + 1:03d}.keras")
        with (output_dir / "train_log.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["epoch", "train_loss", "val_loss"])
            writer.writerows((i + 1, train, val) for i, (train, val) in enumerate(zip(epoch_losses, validation_losses)))
        print(f"Epoch {epoch + 1}/{epochs}: loss={epoch_loss:.5f}, val_loss={val_loss:.5f}", flush=True)

    saved_model_path = output_dir / "saved_model"
    if saved_model_path.exists():
        raise FileExistsError(f"SavedModel đã tồn tại, hãy đổi --name để giữ artifact cũ: {saved_model_path}")
    model = tf.keras.models.load_model(keras_path, compile=False)

    @tf.function(input_signature=[tf.TensorSpec((1, imgsz, imgsz, 3), tf.float32, name="image")])
    def serving(images):
        class_logits, box_offsets = model(images, training=False)
        return {"class_logits": class_logits, "box_offsets": box_offsets}

    tf.saved_model.save(model, str(saved_model_path), signatures={"serving_default": serving})
    (output_dir / "training_log.json").write_text(
        json.dumps(
            {
                "model": "MobileNetV2-SSD",
                "data_yaml": str(data_yaml.resolve()),
                "imgsz": imgsz,
                "epochs": epochs,
                "batch": batch,
                "seed": seed,
                "backbone_weights": backbone_weights,
                "freeze_backbone": freeze_backbone,
                "alpha": alpha,
                "initial_checkpoint": str(initial_checkpoint) if initial_checkpoint else None,
                "warm_start_note": "Optimizer restarts; this is a new run, not an exact training resume.",
                "checkpoint_selection": "minimum validation detection loss",
                "best_epoch": best_epoch,
                "validation_loss": validation_losses,
                "export_batch": 1,
                "epoch_loss": epoch_losses,
                "tensorflow_version": package_version("tensorflow"),
                "tf_keras_version": package_version("tf-keras"),
                "input_preprocessing": "RGB float32 scaled to [-1, 1]",
                "keras_model": str(keras_path.resolve()),
                "saved_model": str(saved_model_path.resolve()),
                "class_names": names,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    return keras_path


def _decode_predictions(
    class_logits,
    box_offsets,
    anchors,
    num_classes,
    threshold=0.001,
    top_k=100,
    nms_iou=0.7,
    max_det=300,
):
    import tensorflow as tf

    priors = tf.convert_to_tensor(anchors, dtype=tf.float32)
    centers = box_offsets[:, :2] * priors[:, 2:] * CENTER_VARIANCE + priors[:, :2]
    sizes = tf.exp(tf.clip_by_value(box_offsets[:, 2:] * SIZE_VARIANCE, -10.0, 10.0)) * priors[:, 2:]
    boxes = tf.concat((centers - sizes / 2, centers + sizes / 2), axis=-1)
    boxes = tf.clip_by_value(boxes, 0.0, 1.0)
    scores = tf.nn.softmax(class_logits, axis=-1)[:, :num_classes]
    detections = []
    for class_id in range(num_classes):
        class_scores = scores[:, class_id]
        candidates = tf.where(class_scores >= threshold)[:, 0]
        selected_scores = tf.gather(class_scores, candidates)
        selected_boxes = tf.gather(boxes, candidates)
        # TensorFlow NMS expects [y1, x1, y2, x2].
        yxyx = tf.gather(selected_boxes, [1, 0, 3, 2], axis=1)
        keep = tf.image.non_max_suppression(yxyx, selected_scores, top_k, iou_threshold=nms_iou)
        # One host transfer per array instead of two tensor copies per retained detection.
        score_values, box_values = selected_scores.numpy(), selected_boxes.numpy()
        for index in keep.numpy().tolist():
            detections.append(
                (class_id, float(score_values[index]), box_values[index].tolist())
            )
    return sorted(detections, key=lambda item: item[1], reverse=True)[:max_det]


def evaluate_model(
    model_path: Path,
    data_yaml: Path,
    output_dir: Path,
    imgsz: int = 320,
    split: str = "val",
    confidence: float | None = None,
) -> dict[str, Any]:
    """Compatibility entry point; all formats now share one detection metric engine."""
    from inference_benchmark import evaluate_checkpoint
    return evaluate_checkpoint(model_path, data_yaml, output_dir,
                               imgsz=imgsz, split=split, confidence=confidence)
