"""Train and evaluate the CE340 MobileNetV2 ROI classifier.

The class count comes from the dataset's classes.txt (sign classes followed by
`background` as the last id): 11 for ce340_roi_cls_v2, 13 for the older v1.

The exported SavedModel has a fixed batch-1 input and expects float32 pixels
normalized to [-1, 1]. INT8 conversion is intentionally handled separately by
the TinyML workstream.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import shutil
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import tensorflow as tf


NUM_CLASSES = 0  # set from classes.txt by load_manifest(); background is NUM_CLASSES - 1


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=Path("ce340_roi_cls_v2"))
    parser.add_argument("--output", type=Path, default=Path("runs/roi_classifier_a035_128"))
    parser.add_argument("--imgsz", type=int, choices=(96, 128), default=128)
    parser.add_argument("--alpha", type=float, choices=(0.35, 0.5), default=0.35)
    parser.add_argument("--batch", type=int, default=32)
    parser.add_argument("--head-epochs", type=int, default=15)
    parser.add_argument("--head-lr", type=float, default=1e-3)
    parser.add_argument("--fine-tune-epochs", type=int, default=12)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--no-zip", action="store_true", help="Do not create the handoff ZIP")
    parser.add_argument("--warm-start", type=Path, help="Resume a training best.keras (dynamic batch), not the batch-1 export")
    parser.add_argument("--fine-tune-layers", type=int, default=30)
    parser.add_argument("--fine-tune-lr", type=float, default=1e-5)
    parser.add_argument("--camera-augmentation", action="store_true")
    parser.add_argument("--grayscale-probability", type=float, default=0.0)
    parser.add_argument("--occlusion-probability", type=float, default=0.0,
                        help="Train only: chance to cover a random 8-30%% rectangle of the crop "
                             "(partly hidden signs were classified as background on the board, 12/12)")
    parser.add_argument("--backlight-probability", type=float, default=0.0,
                        help="Train only: chance to darken the crop and add a bright glare gradient "
                             "(backlit signs were classified as background on the board, 12/12)")
    parser.add_argument("--zoom-out-probability", type=float, default=0.0,
                        help="Train only: chance to shrink the crop to 55-95%% and reflect-pad back, so the sign "
                             "fills less of the ROI (on the board the sign filled 40-60%% of the ROI, 17/12)")
    parser.add_argument("--lowres-probability", type=float, default=0.0,
                        help="Train only: chance to downscale to 24-64 px and upscale back (camera/screen blur, 17/12)")
    parser.add_argument("--class-weight-power", type=float, default=0.5,
                        help="0 = uniform loss; 0.5 = square-root inverse-frequency")
    parser.add_argument("--class-weight-multipliers", default="",
                        help="Optional training loss factors, e.g. 7:1.5,10:1.5 (v2 ids: toc_do_50, background); selected from validation errors")
    parser.add_argument("--selection-confidence", type=float, default=0.0,
                        help="Checkpoint Macro-F1 after reject-to-background at this fixed threshold; 0=raw")
    return parser.parse_args()


def parse_class_multipliers(value: str) -> dict[int, float]:
    factors = {}
    if not value:
        return factors
    for item in value.split(','):
        class_text, factor_text = item.split(':')
        cid, factor = int(class_text), float(factor_text)
        if cid in factors or not 0 <= cid < NUM_CLASSES or not 0 < factor <= 3:
            raise ValueError(f'Class multipliers require unique IDs 0..{NUM_CLASSES - 1} and factors in (0,3]')
        factors[cid] = factor
    return factors


def adjust_class_weights(rows, weights, multipliers):
    weights = np.asarray(weights, dtype=np.float32).copy()
    for cid, factor in multipliers.items():
        weights[cid] *= factor
    counts = Counter(int(row['class_id']) for row in rows if row['split'] == 'train')
    mean = sum(count * weights[cid] for cid, count in counts.items()) / sum(counts.values())
    return (weights / mean).tolist()


def load_manifest(dataset_dir: Path) -> tuple[list[dict[str, Any]], list[str]]:
    manifest = dataset_dir / "manifest.csv"
    classes_file = dataset_dir / "classes.txt"
    if not manifest.is_file() or not classes_file.is_file():
        raise FileNotFoundError(f"Expected manifest.csv and classes.txt under {dataset_dir}")

    global NUM_CLASSES
    class_names = [line.strip() for line in classes_file.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    if len(class_names) < 2 or class_names[-1] != "background":
        raise ValueError(f"classes.txt must list sign classes then 'background' last; found {class_names}")
    NUM_CLASSES = len(class_names)

    with manifest.open("r", newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise ValueError("ROI manifest is empty")

    missing = [row["file"] for row in rows if not (dataset_dir / Path(row["file"])).is_file()]
    if missing:
        raise FileNotFoundError(f"Manifest references {len(missing)} missing files; first: {missing[0]}")

    observed = {(int(row["class_id"]), row["class_name"]) for row in rows}
    for class_id, class_name in observed:
        if not 0 <= class_id < NUM_CLASSES or class_names[class_id] != class_name:
            raise ValueError(f"Manifest/class list mismatch: id={class_id}, name={class_name!r}")

    source_splits: dict[str, set[str]] = defaultdict(set)
    for row in rows:
        source_splits[row["source_image"]].add(row["split"])
    leaked = [source for source, splits in source_splits.items() if len(splits) > 1]
    if leaked:
        raise ValueError(f"Source-frame leakage across splits: {len(leaked)} source images")
    return rows, class_names


def make_class_weights(rows: list[dict[str, Any]], power: float = 0.5) -> list[float]:
    counts = Counter(int(row["class_id"]) for row in rows if row["split"] == "train")
    present_counts = np.asarray(list(counts.values()), dtype=np.float32)
    median_count = float(np.median(present_counts))
    weights = np.zeros(NUM_CLASSES, dtype=np.float32)
    for class_id, count in counts.items():
        weights[class_id] = min(4.0, float((median_count / count) ** power))
    mean_weight = sum(count * weights[class_id] for class_id, count in counts.items()) / sum(counts.values())
    weights /= mean_weight
    return weights.tolist()


def occlude(image: tf.Tensor, image_size: int) -> tf.Tensor:
    """Cover one random rectangle (8-30% of the area) with a flat random colour; keeps label."""
    area = tf.random.uniform([], 0.08, 0.30) * float(image_size * image_size)
    aspect = tf.exp(tf.random.uniform([], -0.7, 0.7))
    h = tf.clip_by_value(tf.cast(tf.sqrt(area * aspect), tf.int32), 1, image_size)
    w = tf.clip_by_value(tf.cast(tf.sqrt(area / aspect), tf.int32), 1, image_size)
    y0 = tf.random.uniform([], 0, image_size - h + 1, dtype=tf.int32)
    x0 = tf.random.uniform([], 0, image_size - w + 1, dtype=tf.int32)
    ys = tf.range(image_size)[:, None]
    xs = tf.range(image_size)[None, :]
    mask = (ys >= y0) & (ys < y0 + h) & (xs >= x0) & (xs < x0 + w)
    colour = tf.random.uniform([3], 0.0, 255.0)
    return tf.where(mask[..., None], tf.broadcast_to(colour, tf.shape(image)), image)


def backlight(image: tf.Tensor, image_size: int) -> tf.Tensor:
    """Dark subject in front of a bright sky: scale down, then add a linear glare from a random side."""
    k = tf.random.uniform([], 0.25, 0.6)
    angle = tf.random.uniform([], 0.0, 2.0 * np.pi)
    coords = tf.linspace(-1.0, 1.0, image_size)
    grad = tf.cos(angle) * coords[None, :] + tf.sin(angle) * coords[:, None]
    grad = tf.clip_by_value((grad + 1.0) / 2.0, 0.0, 1.0) ** 2
    glare = tf.random.uniform([], 80.0, 220.0) * grad
    return image * k + glare[..., None]


def zoom_out(image: tf.Tensor, image_size: int) -> tf.Tensor:
    """Shrink to 55-95% and reflect-pad back to full size at a random offset; keeps label."""
    side = tf.cast(tf.cast(image_size, tf.float32) * tf.random.uniform([], 0.55, 0.95), tf.int32)
    small = tf.image.resize(image, tf.stack([side, side]), antialias=True)
    pad = image_size - side
    top = tf.random.uniform([], 0, pad + 1, dtype=tf.int32)
    left = tf.random.uniform([], 0, pad + 1, dtype=tf.int32)
    out = tf.pad(small, [[top, pad - top], [left, pad - left], [0, 0]], mode="REFLECT")
    return tf.reshape(out, [image_size, image_size, 3])


def lowres(image: tf.Tensor, image_size: int) -> tf.Tensor:
    """Downscale to 24-64 px then upscale back: soft, low-detail digits like the board camera sees."""
    r = tf.random.uniform([], 24, 65, dtype=tf.int32)
    small = tf.image.resize(image, tf.stack([r, r]), antialias=True)
    return tf.image.resize(small, [image_size, image_size], method="bilinear")


def build_dataset(
    rows: list[dict[str, Any]],
    dataset_dir: Path,
    split: str,
    image_size: int,
    batch_size: int,
    class_weights: list[float],
    seed: int,
    camera_augmentation: bool = False,
    grayscale_probability: float = 0.0,
    occlusion_probability: float = 0.0,
    backlight_probability: float = 0.0,
    zoom_out_probability: float = 0.0,
    lowres_probability: float = 0.0,
) -> tf.data.Dataset:
    selected = [row for row in rows if row["split"] == split]
    if not selected:
        raise ValueError(f"No rows for split={split}")
    paths = [str((dataset_dir / Path(row["file"])).resolve()) for row in selected]
    labels = [int(row["class_id"]) for row in selected]
    weights = [class_weights[label] for label in labels]

    dataset = tf.data.Dataset.from_tensor_slices((paths, labels, weights))
    if split == "train":
        dataset = dataset.shuffle(len(selected), seed=seed, reshuffle_each_iteration=True)

    def decode(path: tf.Tensor, label: tf.Tensor, sample_weight: tf.Tensor):
        image = tf.io.decode_jpeg(tf.io.read_file(path), channels=3)
        image = tf.image.resize(image, [image_size, image_size], antialias=True)
        image = tf.cast(image, tf.float32)
        if split == "train":
            # Mild crop and photometric changes; no flips because several signs are directional.
            scale = tf.random.uniform([], minval=0.88, maxval=1.0)
            crop_side = tf.maximum(1, tf.cast(tf.cast(image_size, tf.float32) * scale, tf.int32))
            image = tf.image.random_crop(image, tf.stack([crop_side, crop_side, 3]))
            image = tf.image.resize(image, [image_size, image_size], antialias=True)
            image = tf.image.random_brightness(image, max_delta=12.0)
            image = tf.image.random_contrast(image, lower=0.85, upper=1.15)
            if camera_augmentation:
                image = tf.image.random_saturation(image, 0.6, 1.4)
                image = tf.image.random_brightness(image, 32.0)
                image = tf.image.random_contrast(image, 0.65, 1.35)
                # Small shifts simulate imperfect proposals without reversing directional signs.
                pad = max(1, image_size // 12)
                image = tf.pad(image, [[pad, pad], [pad, pad], [0, 0]], mode="REFLECT")
                image = tf.image.random_crop(image, [image_size, image_size, 3])
                image = tf.cond(tf.random.uniform([]) < 0.25,
                                lambda: tf.nn.avg_pool2d(image[None], 3, 1, "SAME")[0],
                                lambda: image)
            if zoom_out_probability > 0:
                image = tf.cond(tf.random.uniform([]) < zoom_out_probability,
                                lambda: zoom_out(image, image_size), lambda: image)
            if lowres_probability > 0:
                image = tf.cond(tf.random.uniform([]) < lowres_probability,
                                lambda: lowres(image, image_size), lambda: image)
            if grayscale_probability > 0:
                image = tf.cond(tf.random.uniform([]) < grayscale_probability,
                                lambda: tf.image.grayscale_to_rgb(tf.image.rgb_to_grayscale(image)),
                                lambda: image)
            if backlight_probability > 0:
                image = tf.cond(tf.random.uniform([]) < backlight_probability,
                                lambda: backlight(image, image_size), lambda: image)
            if occlusion_probability > 0:
                image = tf.cond(tf.random.uniform([]) < occlusion_probability,
                                lambda: occlude(image, image_size), lambda: image)
            image = tf.clip_by_value(image, 0.0, 255.0)
        image = image / 127.5 - 1.0
        return image, label, sample_weight

    dataset = dataset.map(decode, num_parallel_calls=tf.data.AUTOTUNE)
    if split == "train":
        dataset = dataset.batch(batch_size, drop_remainder=False)
    else:
        dataset = dataset.batch(batch_size, drop_remainder=False)
    return dataset.prefetch(tf.data.AUTOTUNE)


def build_model(image_size: int, alpha: float) -> tuple[tf.keras.Model, tf.keras.Model]:
    backbone = tf.keras.applications.MobileNetV2(
        input_shape=(image_size, image_size, 3),
        alpha=alpha,
        include_top=False,
        weights="imagenet",
    )
    backbone.trainable = False

    inputs = tf.keras.Input(shape=(image_size, image_size, 3), dtype=tf.float32, name="images")
    features = backbone(inputs, training=False)
    features = tf.keras.layers.GlobalAveragePooling2D(name="global_average_pooling")(features)
    features = tf.keras.layers.Dropout(0.25, name="dropout")(features)
    outputs = tf.keras.layers.Dense(NUM_CLASSES, activation="softmax", name="probabilities")(features)
    model = tf.keras.Model(inputs, outputs, name="mobilenetv2_roi_classifier")
    return model, backbone


def collect_predictions(model: tf.keras.Model, dataset: tf.data.Dataset,
                        confidence_threshold: float = 0.0) -> tuple[np.ndarray, np.ndarray]:
    true_labels: list[np.ndarray] = []
    predicted_labels: list[np.ndarray] = []
    for batch in dataset:
        images, labels = batch[0], batch[1]
        probabilities = model(images, training=False).numpy()
        true_labels.append(labels.numpy())
        predicted = np.argmax(probabilities, axis=1)
        predicted_labels.append(np.where(probabilities.max(axis=1) >= confidence_threshold, predicted, NUM_CLASSES - 1))
    return np.concatenate(true_labels), np.concatenate(predicted_labels)


def calculate_metrics(
    true_labels: np.ndarray, predicted_labels: np.ndarray, class_names: list[str]
) -> tuple[dict[str, Any], list[list[int]], list[dict[str, Any]]]:
    matrix = np.zeros((NUM_CLASSES, NUM_CLASSES), dtype=np.int64)
    np.add.at(matrix, (true_labels, predicted_labels), 1)
    per_class: list[dict[str, Any]] = []
    supported_f1: list[float] = []
    for class_id, class_name in enumerate(class_names):
        tp = int(matrix[class_id, class_id])
        support = int(matrix[class_id, :].sum())
        predicted = int(matrix[:, class_id].sum())
        precision = tp / predicted if predicted else 0.0
        recall = tp / support if support else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        if support:
            supported_f1.append(f1)
        per_class.append(
            {
                "class_id": class_id,
                "class_name": class_name,
                "support": support,
                "precision": precision,
                "recall": recall,
                "f1": f1,
            }
        )

    background_id = NUM_CLASSES - 1
    background_count = int(matrix[background_id, :].sum())
    background_false_alarm = (
        float(matrix[background_id, :].sum() - matrix[background_id, background_id]) / background_count
        if background_count
        else None
    )
    sign_count = int(matrix[:background_id, :].sum())
    signs_missed_as_background = float(matrix[:background_id, background_id].sum() / sign_count) if sign_count else None
    metrics = {
        "samples": int(len(true_labels)),
        "top1_accuracy": float(np.mean(true_labels == predicted_labels)),
        "macro_f1_supported_classes": float(np.mean(supported_f1)) if supported_f1 else 0.0,
        "supported_class_count": len(supported_f1),
        "background_false_alarm_rate": background_false_alarm,
        "signs_missed_as_background_rate": signs_missed_as_background,
    }
    return metrics, matrix.tolist(), per_class


class ValidationMacroF1Checkpoint(tf.keras.callbacks.Callback):
    """Keep the checkpoint with the best validation Macro-F1 over both stages."""

    def __init__(self, validation_data: tf.data.Dataset, class_names: list[str], checkpoint: Path,
                 confidence_threshold: float = 0.0):
        super().__init__()
        self.validation_data = validation_data
        self.class_names = class_names
        self.checkpoint = checkpoint
        self.best_macro_f1 = -1.0
        self.confidence_threshold = confidence_threshold

    def on_epoch_end(self, epoch: int, logs: dict[str, Any] | None = None) -> None:
        y_true, y_pred = collect_predictions(self.model, self.validation_data, self.confidence_threshold)
        metrics, _, _ = calculate_metrics(y_true, y_pred, self.class_names)
        score = metrics["macro_f1_supported_classes"]
        if logs is not None:
            logs["val_macro_f1"] = score
        print(f" — val_macro_f1: {score:.4f} (best: {max(score, self.best_macro_f1):.4f})")
        if score > self.best_macro_f1:
            self.best_macro_f1 = score
            self.model.save(self.checkpoint)
            print(f"Saved best validation Macro-F1 checkpoint: {self.checkpoint}")


def write_csv(path: Path, rows: list[dict[str, Any]], fieldnames: list[str]) -> None:
    fieldnames = list(dict.fromkeys([*fieldnames, *(key for row in rows for key in row)]))
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def export_fixed_batch_saved_model(model: tf.keras.Model, output_dir: Path, image_size: int) -> None:
    class BatchOneExport(tf.Module):
        def __init__(self, wrapped_model: tf.keras.Model):
            super().__init__()
            self.model = wrapped_model

        @tf.function(input_signature=[tf.TensorSpec([1, image_size, image_size, 3], tf.float32, name="images")],
                     autograph=False)
        def serve(self, images: tf.Tensor) -> dict[str, tf.Tensor]:
            probabilities = self.model(images, training=False)
            return {"probabilities": tf.identity(probabilities, name="probabilities")}

    module = BatchOneExport(model)
    tf.saved_model.save(module, str(output_dir), signatures={"serving_default": module.serve})


def write_report(
    report_path: Path,
    config: dict[str, Any],
    dataset_counts: dict[str, dict[str, int]],
    metrics_by_split: dict[str, dict[str, Any]],
    per_class_by_split: dict[str, list[dict[str, Any]]],
) -> None:
    supported = [
        row["class_name"]
        for row in per_class_by_split["test"]
        if row["support"] > 0
    ]
    no_training_data = [
        name for name, count in dataset_counts["train"].items() if count == 0
    ]
    report = [
        "# Báo cáo train ROI Classifier MobileNetV2 (T8)",
        "",
        f"- Thời điểm: {config['created_utc']}",
        f"- Cấu hình: MobileNetV2 alpha={config['alpha']}, input {config['image_size']}×{config['image_size']}, {len(config['class_names'])} đầu ra.",
        "- Khởi tạo backbone từ ImageNet; fine-tune bằng train split, chọn checkpoint theo Macro-F1 trên validation.",
        f"- Đầu vào model: `float32` trong `[-1, 1]`; đầu ra: xác suất `[1, {len(config['class_names'])}]` khi dùng SavedModel.",
        "- Chọn checkpoint theo Macro-F1 validation; test không dùng để chọn checkpoint.",
    ]
    if config.get('selection_confidence', 0) > 0:
        report.extend(["", f"Tiêu chí chọn checkpoint tính sau ngưỡng confidence {config['selection_confidence']:g}; "
                       "bảng Accuracy/Macro-F1 chính bên dưới vẫn là raw argmax, chưa lọc confidence."])
    comparisons = config.get("candidate_comparison", [])
    if comparisons:
        report.extend(
            [
                "",
                "## So sánh cấu hình trên validation",
                "",
                "| Cấu hình | Val Top-1 | Val Macro-F1 | Test Top-1 | Test Macro-F1 |",
                "|---|---:|---:|---:|---:|",
            ]
        )
        for candidate in comparisons:
            test_top1 = candidate.get('test_top1_accuracy')
            test_f1 = candidate.get('test_macro_f1')
            report.append(
                f"| {candidate.get('label', 'MobileNetV2')} α={candidate['alpha']:.2f}, {candidate['image_size']}×{candidate['image_size']} "
                f"| {candidate['top1_accuracy']:.2%} | {candidate['macro_f1']:.2%} "
                f"| {'N/A' if test_top1 is None else f'{test_top1:.2%}'} "
                f"| {'N/A' if test_f1 is None else f'{test_f1:.2%}'} |"
            )
        report.extend(["", "Chọn cấu hình theo Macro-F1 validation cao nhất; không dùng test để chọn cấu hình."])
    if config.get('optimization_notes'):
        report.extend(["", config['optimization_notes']])
    report.extend(
        [
            "",
            "## Kết quả",
            "",
            "| Split | Số ảnh | Top-1 Accuracy | Macro-F1 (lớp có mẫu) | Báo nhầm nền | Bỏ sót biển thành nền |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for split in ("val", "test"):
        metric = metrics_by_split[split]
        bg = metric["background_false_alarm_rate"]
        miss = metric["signs_missed_as_background_rate"]
        report.append(
            f"| {split} | {metric['samples']} | {metric['top1_accuracy']:.2%} | "
            f"{metric['macro_f1_supported_classes']:.2%} | "
            f"{'N/A' if bg is None else f'{bg:.2%}'} | {'N/A' if miss is None else f'{miss:.2%}'} |"
        )
    report.extend(
        [
            "",
            "## Đối chiếu mục tiêu T8",
            "",
            "- Mục tiêu nhóm: Top-1 Accuracy và Macro-F1 ≥ 85% trên các lớp có mẫu.",
            f"- Kết quả test: Top-1 {metrics_by_split['test']['top1_accuracy']:.2%}, "
            f"Macro-F1 {metrics_by_split['test']['macro_f1_supported_classes']:.2%}; **chưa đạt mục tiêu**.",
            "",
            "## Phạm vi đánh giá và giới hạn dữ liệu",
            "",
            f"- Macro-F1 test tính trên {len(supported)} lớp có mẫu test: " + ", ".join(supported) + ".",
            *[
                f"- Lớp `{name}` không có ảnh ở bất kỳ split nào; model không thể học hoặc đánh giá lớp này."
                for name in config["class_names"]
                if not any(dataset_counts[split].get(name, 0) for split in ("train", "val", "test"))
            ],
            *[
                f"- Lớp `{name}` có ảnh train nhưng không có val/test; không có kết quả độc lập cho lớp này."
                for name in config["class_names"]
                if dataset_counts["train"].get(name, 0)
                and not dataset_counts["val"].get(name, 0)
                and not dataset_counts["test"].get(name, 0)
            ],
            "- Đánh giá này đo phân loại crop đã được cung cấp; không đo khả năng detector tìm đúng ROI trong khung hình.",
            "- Báo nhầm nền trong bảng là tỷ lệ crop nền bị argmax thành biển; chưa áp dụng ngưỡng và xác nhận 3 khung, không phải tỷ lệ cảnh báo nhầm trên thiết bị.",
            *([f"- Ghi chú tập test: {config['test_protocol_note']}"] if config.get("test_protocol_note") else []),
            "- Mô hình chưa lượng tử hóa INT8 và chưa được xác nhận chạy trên ESP32-S3; phần đó thuộc bước TinyML/phần cứng.",
            "",
            "## Phân bố dữ liệu",
            "",
            "| Lớp | Train | Val | Test |",
            "|---|---:|---:|---:|",
        ]
    )
    for class_name in config["class_names"]:
        report.append(
            f"| {class_name} | {dataset_counts['train'].get(class_name, 0)} | "
            f"{dataset_counts['val'].get(class_name, 0)} | {dataset_counts['test'].get(class_name, 0)} |"
        )
    report_path.write_text("\n".join(report) + "\n", encoding="utf-8")


def main() -> None:
    args = parse_args()
    if not 0 <= args.grayscale_probability <= 1:
        raise ValueError("--grayscale-probability must be between 0 and 1")
    for name in ("occlusion_probability", "backlight_probability", "zoom_out_probability", "lowres_probability"):
        if not 0 <= getattr(args, name) <= 1:
            raise ValueError(f"--{name.replace('_', '-')} must be between 0 and 1")
    if not 0 <= args.class_weight_power <= 1:
        raise ValueError("--class-weight-power must be between 0 and 1")
    if not 0 <= args.selection_confidence <= 1:
        raise ValueError("--selection-confidence must be between 0 and 1")
    random.seed(args.seed)
    np.random.seed(args.seed)
    tf.keras.utils.set_random_seed(args.seed)
    try:
        tf.config.threading.set_intra_op_parallelism_threads(args.threads)
        tf.config.threading.set_inter_op_parallelism_threads(max(1, args.threads // 2))
    except RuntimeError:
        pass

    dataset_dir = args.dataset.resolve()
    output_dir = args.output.resolve()
    if output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError(f"Choose a new output folder; refusing to overwrite {output_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)
    rows, class_names = load_manifest(dataset_dir)
    dataset_counts = {
        split: {
            class_names[class_id]: sum(
                1 for row in rows if row["split"] == split and int(row["class_id"]) == class_id
            )
            for class_id in range(NUM_CLASSES)
        }
        for split in ("train", "val", "test")
    }
    class_weights = make_class_weights(rows, args.class_weight_power)
    multipliers = parse_class_multipliers(args.class_weight_multipliers)
    class_weights = adjust_class_weights(rows, class_weights, multipliers)

    print(f"Dataset: {dataset_dir} ({len(rows)} manifest rows)")
    print(f"Output: {output_dir}")
    print(f"TensorFlow: {tf.__version__}; GPUs: {tf.config.list_physical_devices('GPU')}")
    print(f"Class weights: {class_weights}")

    train_data = build_dataset(rows, dataset_dir, "train", args.imgsz, args.batch, class_weights, args.seed,
                               args.camera_augmentation, args.grayscale_probability,
                               args.occlusion_probability, args.backlight_probability,
                               args.zoom_out_probability, args.lowres_probability)
    val_data = build_dataset(rows, dataset_dir, "val", args.imgsz, args.batch, class_weights, args.seed)
    test_data = build_dataset(rows, dataset_dir, "test", args.imgsz, args.batch, class_weights, args.seed)

    if args.warm_start:
        model = tf.keras.models.load_model(args.warm_start, compile=False)
        if model.input_shape != (None, args.imgsz, args.imgsz, 3):
            raise ValueError("Warm start requires a matching dynamic-batch training checkpoint")
        if model.output_shape[-1] != NUM_CLASSES:
            raise ValueError(f"Warm-start checkpoint has {model.output_shape[-1]} outputs but the dataset has "
                             f"{NUM_CLASSES} classes; a 13-class v1 checkpoint cannot seed the 11-class v2 model")
        backbone = next(layer for layer in model.layers if isinstance(layer, tf.keras.Model))
        if f"_{args.alpha:.2f}_" not in backbone.name:
            raise ValueError(f"Checkpoint backbone {backbone.name} does not match --alpha")
        backbone.trainable = False
    else:
        model, backbone = build_model(args.imgsz, args.alpha)
    checkpoint = output_dir / "best.keras"
    log_path = output_dir / "training_history.csv"
    history_rows: list[dict[str, Any]] = []

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=args.head_lr),
        loss=tf.keras.losses.SparseCategoricalCrossentropy(),
        metrics=[tf.keras.metrics.SparseCategoricalAccuracy(name="accuracy")],
    )
    validation_checkpoint = ValidationMacroF1Checkpoint(val_data, class_names, checkpoint, args.selection_confidence)
    # Preserve the starting point so fine-tuning can never replace it with a worse candidate.
    if args.warm_start:
        validation_checkpoint.set_model(model)
        validation_checkpoint.on_epoch_end(-1, {})
    # Flush each epoch to disk so an interrupted run does not lose its history.
    epoch_log = tf.keras.callbacks.CSVLogger(str(output_dir / "epochs_live.csv"), append=True)
    stage_callbacks = [
        validation_checkpoint,
        epoch_log,
        tf.keras.callbacks.EarlyStopping(
            monitor="val_macro_f1", mode="max", patience=5, restore_best_weights=False, verbose=1
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_macro_f1", mode="max", factor=0.3, patience=2, min_lr=1e-7, verbose=1
        ),
    ]

    print(f"Stage 1: train classifier head for up to {args.head_epochs} epochs")
    history = model.fit(
        train_data,
        validation_data=val_data,
        epochs=args.head_epochs,
        callbacks=stage_callbacks,
        shuffle=False,
        verbose=2,
    ) if args.head_epochs > 0 else None
    for epoch, values in enumerate(history.history.get("loss", []) if history else [], start=1):
        history_rows.append({"stage": "head", "epoch": epoch, **{key: float(val[epoch - 1]) for key, val in history.history.items()}})

    if args.fine_tune_epochs > 0:
        print(f"Stage 2: fine-tune top backbone layers for up to {args.fine_tune_epochs} epochs")
        if args.head_epochs > 0:
            model = tf.keras.models.load_model(checkpoint, compile=False)
            backbone = next(layer for layer in model.layers if isinstance(layer, tf.keras.Model))
        backbone.trainable = True
        fine_tune_from = max(0, len(backbone.layers) - args.fine_tune_layers)
        for layer in backbone.layers[:fine_tune_from]:
            layer.trainable = False
        for layer in backbone.layers:
            if isinstance(layer, tf.keras.layers.BatchNormalization):
                layer.trainable = False
        model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=args.fine_tune_lr),
            loss=tf.keras.losses.SparseCategoricalCrossentropy(),
            metrics=[tf.keras.metrics.SparseCategoricalAccuracy(name="accuracy")],
        )
        history = model.fit(
            train_data,
            validation_data=val_data,
            epochs=args.fine_tune_epochs,
            callbacks=stage_callbacks,
            shuffle=False,
            verbose=2,
        )
        offset = args.head_epochs
        for epoch, values in enumerate(history.history.get("loss", []), start=1):
            history_rows.append(
                {"stage": "fine_tune", "epoch": offset + epoch, **{key: float(val[epoch - 1]) for key, val in history.history.items()}}
            )

    if not checkpoint.is_file():
        raise RuntimeError("Training did not produce a best.keras checkpoint")
    best_model = tf.keras.models.load_model(checkpoint, compile=False)
    keras_path = output_dir / "mobilenetv2_roi_cls.keras"
    fixed_inputs = tf.keras.Input(batch_shape=(1, args.imgsz, args.imgsz, 3), dtype=tf.float32, name="images")
    fixed_outputs = best_model(fixed_inputs, training=False)
    handoff_model = tf.keras.Model(fixed_inputs, fixed_outputs, name="mobilenetv2_roi_classifier_batch1")
    handoff_model.save(keras_path)
    saved_model_dir = output_dir / "saved_model"
    if saved_model_dir.exists():
        shutil.rmtree(saved_model_dir)
    export_fixed_batch_saved_model(handoff_model, saved_model_dir, args.imgsz)

    metrics_by_split: dict[str, dict[str, Any]] = {}
    per_class_by_split: dict[str, list[dict[str, Any]]] = {}
    for split, data in (("val", val_data), ("test", test_data)):
        y_true, y_pred = collect_predictions(best_model, data)
        metrics, matrix, per_class = calculate_metrics(y_true, y_pred, class_names)
        metrics_by_split[split] = metrics
        per_class_by_split[split] = per_class
        with (output_dir / f"confusion_matrix_{split}.csv").open("w", newline="", encoding="utf-8-sig") as handle:
            writer = csv.writer(handle)
            writer.writerow(["true\\pred", *class_names])
            for class_name, matrix_row in zip(class_names, matrix):
                writer.writerow([class_name, *matrix_row])
        write_csv(
            output_dir / f"per_class_metrics_{split}.csv",
            per_class,
            ["class_id", "class_name", "support", "precision", "recall", "f1"],
        )

    write_csv(
        log_path,
        history_rows,
        ["stage", "epoch", "loss", "accuracy", "val_loss", "val_accuracy", "val_macro_f1"],
    )
    config = {
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "tensorflow_version": tf.__version__,
        "architecture": "MobileNetV2",
        "alpha": args.alpha,
        "image_size": args.imgsz,
        "batch_size": args.batch,
        "head_epochs_requested": args.head_epochs,
        "head_lr": args.head_lr,
        "seed": args.seed,
        "warm_start": str(args.warm_start) if args.warm_start else None,
        "fine_tune_layers": args.fine_tune_layers,
        "fine_tune_lr": args.fine_tune_lr,
        "camera_augmentation": args.camera_augmentation,
        "grayscale_probability": args.grayscale_probability,
        "occlusion_probability": args.occlusion_probability,
        "backlight_probability": args.backlight_probability,
        "zoom_out_probability": args.zoom_out_probability,
        "lowres_probability": args.lowres_probability,
        "input_dtype": "float32",
        "input_range": [-1.0, 1.0],
        "saved_model_batch_size": 1,
        "output_shape": [1, NUM_CLASSES],
        "class_names": class_names,
        "class_weights": class_weights,
        "class_weight_power": args.class_weight_power,
        "class_weight_multipliers": multipliers,
        "dataset": str(dataset_dir),
        "dataset_counts": dataset_counts,
        "selection_metric": f"maximum validation Macro-F1 across supported classes after confidence {args.selection_confidence:g}",
        "selection_confidence": args.selection_confidence,
        "metrics": metrics_by_split,
        "note": "Checkpoint selected by validation Macro-F1; test is a previously observed benchmark, not a fresh holdout.",
    }
    (output_dir / "roi_classifier_metrics.json").write_text(
        json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    write_report(
        output_dir / "roi_classifier_report.md", config, dataset_counts, metrics_by_split, per_class_by_split
    )

    if not args.no_zip:
        archive = output_dir / "week7_roi_classifier_handoff.zip"
        if archive.exists():
            archive.unlink()
        with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as bundle:
            for path in (
                keras_path,
                output_dir / "roi_classifier_report.md",
                output_dir / "roi_classifier_metrics.json",
                output_dir / "training_history.csv",
                output_dir / "confusion_matrix_val.csv",
                output_dir / "confusion_matrix_test.csv",
                output_dir / "per_class_metrics_val.csv",
                output_dir / "per_class_metrics_test.csv",
            ):
                bundle.write(path, path.relative_to(output_dir))
            for path in saved_model_dir.rglob("*"):
                if path.is_file():
                    bundle.write(path, path.relative_to(output_dir))
    print(json.dumps(metrics_by_split, ensure_ascii=False, indent=2))
    print(f"Handoff folder: {output_dir}")


if __name__ == "__main__":
    main()
