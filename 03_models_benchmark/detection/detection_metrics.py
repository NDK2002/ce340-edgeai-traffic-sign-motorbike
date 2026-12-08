"""Common detection metrics for PyTorch, Keras, and quantized TFLite predictions."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

from mobilenetv2_ssd import _corners, _iou_xyxy


def _overlap_candidates(detections, ground_truths, class_id):
    gt = {}
    for image_id, annotations in enumerate(ground_truths):
        ids = np.flatnonzero(annotations[:, 0].astype(int) == class_id)
        gt[image_id] = (ids, _corners(annotations[ids, 1:]))
    cache = []
    for _, image_id, box in detections:
        ids, boxes = gt[image_id]
        overlaps = _iou_xyxy(np.asarray(box), boxes)
        order = np.argsort(-overlaps, kind="stable")
        cache.append((image_id, [(int(ids[i]), float(overlaps[i])) for i in order]))
    return cache


def _match_cached(cache, iou):
    used, matched = {}, []
    for image_id, candidates in cache:
        taken = used.setdefault(image_id, set())
        target = next((idx for idx, overlap in candidates if overlap >= iou and idx not in taken), None)
        matched.append(target is not None)
        if target is not None:
            taken.add(target)
    return np.asarray(matched, dtype=bool)


def match_class(detections, ground_truths, class_id: int, iou: float):
    return _match_cached(_overlap_candidates(detections, ground_truths, class_id), iou)


def ap101(true_positive: np.ndarray, count: int) -> float:
    if not len(true_positive) or count == 0:
        return 0.0
    cumulative = np.cumsum(true_positive)
    recall = cumulative / count
    precision = cumulative / np.arange(1, len(cumulative) + 1)
    envelope = np.maximum.accumulate(precision[::-1])[::-1]
    indices = np.searchsorted(recall, np.linspace(0, 1, 101), side="left")
    values = np.zeros(101)
    valid = indices < len(precision)
    values[valid] = envelope[indices[valid]]
    return float(values.mean())


def calculate_metrics(ground_truths, predictions, names, confidence=None) -> tuple[dict, np.ndarray]:
    if len(ground_truths) != len(predictions):
        raise ValueError("Image counts differ for predictions and ground truth")
    curves, classes = [], []
    grid = np.linspace(0.001, 1.0, 1000) if confidence is None else np.asarray([confidence])
    for class_id, name in enumerate(names):
        count = sum(int(np.sum(a[:, 0].astype(int) == class_id)) for a in ground_truths)
        if not count:
            classes.append({"class_id": class_id, "name": name, "support": 0,
                            "precision": None, "recall": None, "f1": None, "map50": None, "map50_95": None})
            continue
        detections = sorted([(float(score), image_id, box)
                             for image_id, image in enumerate(predictions)
                             for pred_cls, score, box in image if pred_cls == class_id],
                            key=lambda d: d[0], reverse=True)
        overlaps = _overlap_candidates(detections, ground_truths, class_id)
        matches = [_match_cached(overlaps, float(iou))
                   for iou in np.linspace(0.5, 0.95, 10)]
        scores = np.asarray([d[0] for d in detections])
        selected = np.searchsorted(-scores, -grid, side="right")
        tp = np.r_[0, np.cumsum(matches[0])][selected]
        precision = tp / np.maximum(selected, 1)
        recall = tp / count
        f1 = 2 * precision * recall / np.maximum(precision + recall, 1e-12)
        curves.append((class_id, precision, recall, f1))
        aps = [ap101(match, count) for match in matches]
        classes.append({"class_id": class_id, "name": name, "support": count,
                        "map50": aps[0], "map50_95": float(np.mean(aps))})
    if not curves:
        raise ValueError("Evaluation split has no ground-truth objects")
    mean_f1 = np.mean([row[3] for row in curves], axis=0)
    index = int(np.argmax(mean_f1))
    threshold = float(grid[index])
    for class_id, precision, recall, f1 in curves:
        classes[class_id].update(precision=float(precision[index]), recall=float(recall[index]), f1=float(f1[index]))
    supported = [row for row in classes if row["support"]]
    metrics = {key: float(np.mean([row[key] for row in supported]))
               for key in ("precision", "recall", "f1", "map50", "map50_95")}
    metrics.update(confidence=threshold, confidence_source="validation_max_macro_f1" if confidence is None else "fixed",
                   num_images=len(predictions), class_metrics=classes,
                   missing_classes=[row["name"] for row in classes if not row["support"]],
                   metric_averaging="macro over classes with ground truth; absent classes reported as null",
                   ap_method="101-point interpolated precision envelope, IoU 0.50:0.05:0.95",
                   iou_threshold_pr=0.5)
    confusion = np.zeros((len(names) + 1, len(names) + 1), dtype=np.int64)
    for annotations, image_predictions in zip(ground_truths, predictions):
        used = set()
        for pred_class, score, box in sorted(image_predictions, key=lambda d: d[1], reverse=True):
            if score < threshold:
                continue
            available = [i for i in range(len(annotations)) if i not in used]
            overlaps = _iou_xyxy(np.asarray(box), _corners(annotations[available, 1:])) if available else []
            best = int(np.argmax(overlaps)) if len(overlaps) else -1
            if best >= 0 and overlaps[best] >= 0.5:
                target = available[best]
                confusion[int(annotations[target, 0]), pred_class] += 1
                used.add(target)
            else:
                confusion[-1, pred_class] += 1
        for i, row in enumerate(annotations):
            if i not in used:
                confusion[int(row[0]), -1] += 1
    return metrics, confusion


def save_metrics(metrics: dict, confusion: np.ndarray, names: list[str], output: Path) -> dict:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    output.mkdir(parents=True, exist_ok=True)
    metrics.update(confusion_matrix=str((output / "confusion_matrix.png").resolve()), results_dir=str(output.resolve()))
    labels = [*names, "background"]
    with (output / "confusion_matrix.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["true/predicted", *labels])
        writer.writerows([name, *row.tolist()] for name, row in zip(labels, confusion))
    fig, ax = plt.subplots(figsize=(11, 9))
    ax.imshow(confusion, cmap="Blues")
    for (row, col), value in np.ndenumerate(confusion):
        ax.text(col, row, str(value), ha="center", va="center", fontsize=6,
                color="white" if value > confusion.max() / 2 else "black")
    ax.set_xticks(range(len(labels)), labels, rotation=90, fontsize=7)
    ax.set_yticks(range(len(labels)), labels, fontsize=7)
    ax.set(xlabel="Predicted", ylabel="Ground truth",
           title=f"{metrics['model']} ({metrics['split']}, conf={metrics['confidence']:.4f}, IoU=0.5)")
    fig.tight_layout()
    fig.savefig(output / "confusion_matrix.png", dpi=150)
    plt.close(fig)
    (output / "benchmark_metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
    return metrics
