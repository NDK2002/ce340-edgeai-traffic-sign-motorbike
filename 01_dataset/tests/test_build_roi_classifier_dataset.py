"""Kiểm thử build_roi_classifier_dataset.py ([K4]) - chạy: python -m pytest 01_dataset/tests -q"""

from __future__ import annotations

import csv
import importlib.util
import sys
from pathlib import Path

import cv2
import numpy as np
import pytest
import yaml

MODULE_PATH = Path(__file__).resolve().parents[1] / "build_roi_classifier_dataset.py"
spec = importlib.util.spec_from_file_location("build_roi_classifier_dataset", MODULE_PATH)
roi = importlib.util.module_from_spec(spec)
sys.modules["build_roi_classifier_dataset"] = roi
spec.loader.exec_module(roi)

W, H = 320, 200


def write_image(path: Path, seed: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    image = np.random.default_rng(seed).integers(0, 255, size=(H, W, 3), dtype=np.uint8)
    cv2.imwrite(str(path), image)


def yolo_line(class_id: int, x1: float, y1: float, x2: float, y2: float) -> str:
    """Toạ độ pixel -> dòng YOLO chuẩn hoá."""
    return f"{class_id} {(x1 + x2) / 2 / W:.6f} {(y1 + y2) / 2 / H:.6f} {(x2 - x1) / W:.6f} {(y2 - y1) / H:.6f}"


def make_processed(root: Path, layout: dict[str, dict[str, list[str]]]) -> None:
    """layout = {split: {stem: [dòng nhãn YOLO]}} -> processed/images|labels/<split>/<stem>.*"""
    seed = 0
    for split, images in layout.items():
        for stem, lines in images.items():
            write_image(root / "images" / split / f"{stem}.jpg", seed)
            label = root / "labels" / split / f"{stem}.txt"
            label.parent.mkdir(parents=True, exist_ok=True)
            label.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
            seed += 1


def read_manifest(out: Path) -> list[dict]:
    with (out / "manifest.csv").open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def overlaps(a: tuple[float, ...], b: tuple[float, ...]) -> bool:
    return min(a[2], b[2]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[1], b[1])


# square_crop


def test_square_crop_centers_box_with_margin() -> None:
    # bbox 20x10 px ở giữa ảnh, margin 0.2 -> cạnh vuông = 20 * 1.4 = 28
    assert roi.square_crop((150, 95, 170, 105), W, H, 0.2) == (146, 86, 174, 114)


def test_square_crop_shifts_inside_image_at_border() -> None:
    x1, y1, x2, y2 = roi.square_crop((0, 0, 20, 20), W, H, 0.25)
    assert (x1, y1) == (0, 0)
    assert x2 - x1 == y2 - y1 == 30


def test_square_crop_clamps_to_short_image_side() -> None:
    x1, y1, x2, y2 = roi.square_crop((10, 0, 310, 200), W, H, 0.2)
    assert y2 - y1 == x2 - x1 == H
    assert 0 <= x1 and x2 <= W


# build


@pytest.fixture()
def processed(tmp_path: Path) -> Path:
    root = tmp_path / "processed"
    make_processed(root, {
        "train": {
            "src__a": [yolo_line(0, 20, 20, 60, 60), yolo_line(8, 200, 30, 240, 70)],
            "src__b": [yolo_line(3, 100, 100, 140, 140)],
            "src__bg": [],  # ảnh nền: không có biển nào thuộc 10 lớp
        },
        "val": {"src__c": [yolo_line(9, 50, 50, 90, 90)]},
        "test": {"src__d": [yolo_line(0, 150, 40, 190, 80), yolo_line(4, 10, 10, 14, 14)]},  # 4x4 px: quá nhỏ
    })
    return root


def test_positive_crops_go_to_class_folder_of_their_split(processed: Path, tmp_path: Path) -> None:
    out = tmp_path / "roi"
    roi.build(processed, out, raw_boxes={}, seed=0)
    rows = [r for r in read_manifest(out) if r["kind"] == "sign"]
    assert sorted((r["split"], int(r["class_id"])) for r in rows) == [
        ("test", 0), ("train", 0), ("train", 3), ("train", 8), ("val", 9)]
    for r in rows:
        path = out / r["file"]
        assert path.is_file()
        assert path.parts[-3] == r["split"]
        assert path.parent.name == f"{int(r['class_id']):02d}_{roi.CLASS_NAMES[int(r['class_id'])]}"
        image = cv2.imread(str(path))
        assert image.shape == (128, 128, 3)


def test_every_split_has_all_11_class_folders(processed: Path, tmp_path: Path) -> None:
    out = tmp_path / "roi"
    roi.build(processed, out, raw_boxes={}, seed=0)
    expected = [f"{i:02d}_{name}" for i, name in enumerate(roi.CLASS_NAMES)]
    assert expected[-1] == "10_background" and len(expected) == 11
    for split in roi.SPLITS:
        # Keras image_dataset_from_directory sắp xếp tên thư mục -> chỉ số lớp = class_id
        assert sorted(p.name for p in (out / split).iterdir() if p.is_dir()) == expected


def test_crops_come_only_from_images_of_the_same_split(processed: Path, tmp_path: Path) -> None:
    out = tmp_path / "roi"
    roi.build(processed, out, raw_boxes={}, seed=0, background_ratio=1.0)
    for r in read_manifest(out):
        assert (processed / "images" / r["split"] / r["source_image"]).is_file()


def test_tiny_boxes_are_skipped_and_counted(processed: Path, tmp_path: Path) -> None:
    out = tmp_path / "roi"
    stats = roi.build(processed, out, raw_boxes={}, seed=0, min_side=12)
    assert not any(r["class_id"] == "4" for r in read_manifest(out))
    assert stats.skipped_small[("test", 4)] == 1


def test_scene_backgrounds_avoid_all_signs_including_raw_only_ones(processed: Path, tmp_path: Path) -> None:
    out = tmp_path / "roi"
    # Biển ngoài 10 lớp (VD P.130) có trong nhãn gốc raw nhưng đã bị bỏ khỏi processed
    raw_only = (260 / W, 120 / H, 300 / W, 160 / H)
    raw_boxes = {"src__bg": [raw_only], "src__a": [(20 / W, 20 / H, 60 / W, 60 / H)]}
    roi.build(processed, out, raw_boxes=raw_boxes, seed=0, background_ratio=3.0, hard_negative_share=0.0)
    scenes = [r for r in read_manifest(out) if r["kind"] == "scene"]
    assert scenes, "phải sinh được crop nền"
    for r in scenes:
        crop = tuple(float(r[k]) for k in ("crop_x1", "crop_y1", "crop_x2", "crop_y2"))
        stem = Path(r["source_image"]).stem
        label = (processed / "labels" / r["split"] / f"{stem}.txt").read_text(encoding="utf-8").split("\n")
        boxes = [roi.yolo_to_xyxy(line, W, H) for line in label if line.strip()]
        boxes += [(x1 * W, y1 * H, x2 * W, y2 * H) for x1, y1, x2, y2 in raw_boxes.get(stem, [])]
        assert not any(overlaps(crop, b) for b in boxes), r


def test_raw_boxes_outside_the_sign_classes_become_hard_negatives(processed: Path, tmp_path: Path) -> None:
    out = tmp_path / "roi"
    other = (260 / W, 120 / H, 300 / W, 160 / H)
    # Box raw trùng biển lớp 0 của src__a -> KHÔNG được coi là mẫu âm
    same_as_positive = (20.5 / W, 20 / H, 60 / W, 59.5 / H)
    roi.build(processed, out, raw_boxes={"src__a": [same_as_positive, other]}, seed=0,
              background_ratio=1.0, hard_negative_share=1.0)
    hard = [r for r in read_manifest(out) if r["kind"] == "other_sign"]
    assert [(r["split"], r["source_image"], r["class_id"]) for r in hard] == [("train", "src__a.jpg", "10")]
    assert (out / hard[0]["file"]).parent.name == "10_background"
    crop = tuple(float(hard[0][k]) for k in ("crop_x1", "crop_y1", "crop_x2", "crop_y2"))
    assert crop[0] <= 260 and crop[1] <= 120 and crop[2] >= 300 and crop[3] >= 160


def test_background_count_follows_ratio_of_positives(processed: Path, tmp_path: Path) -> None:
    out = tmp_path / "roi"
    roi.build(processed, out, raw_boxes={}, seed=0, background_ratio=2.0)
    rows = read_manifest(out)
    train_pos = sum(r["split"] == "train" and r["kind"] == "sign" for r in rows)
    train_bg = sum(r["split"] == "train" and r["class_id"] == "10" for r in rows)
    assert train_pos == 3 and train_bg == 6


def test_build_is_deterministic_for_same_seed(processed: Path, tmp_path: Path) -> None:
    roi.build(processed, tmp_path / "r1", raw_boxes={}, seed=7, background_ratio=1.0)
    roi.build(processed, tmp_path / "r2", raw_boxes={}, seed=7, background_ratio=1.0)
    assert read_manifest(tmp_path / "r1") == read_manifest(tmp_path / "r2")


def test_rebuild_removes_stale_files(processed: Path, tmp_path: Path) -> None:
    out = tmp_path / "roi"
    roi.build(processed, out, raw_boxes={}, seed=0)
    stale = out / "train" / "00_cam_di_nguoc_chieu" / "stale.jpg"
    stale.write_bytes(b"x")
    roi.build(processed, out, raw_boxes={}, seed=0)
    assert not stale.exists()


def test_summary_and_classes_files_are_written(processed: Path, tmp_path: Path) -> None:
    out = tmp_path / "roi"
    roi.build(processed, out, raw_boxes={}, seed=0)
    assert (out / "classes.txt").read_text(encoding="utf-8").splitlines() == roi.CLASS_NAMES
    summary = (out / "roi_dataset_summary.md").read_text(encoding="utf-8")
    assert "10_background" in summary and "vong_xuyen" in summary  # lớp 0 mẫu vẫn có dòng


# raw boxes


def test_load_raw_boxes_keys_by_processed_stem_and_keeps_dropped_classes(tmp_path: Path) -> None:
    raw = tmp_path / "raw" / "src"
    (raw / "train" / "images").mkdir(parents=True)
    (raw / "train" / "labels").mkdir(parents=True)
    (raw / "data.yaml").write_text(yaml.safe_dump({"names": ["P.102", "P.130"]}), encoding="utf-8")
    write_image(raw / "train" / "images" / "a.jpg", 0)
    (raw / "train" / "labels" / "a.txt").write_text("0 0.5 0.5 0.2 0.2\n1 0.1 0.1 0.1 0.1\n", encoding="utf-8")
    sources = tmp_path / "sources.yaml"
    sources.write_text(yaml.safe_dump({"sources": [
        {"name": "src", "enabled": True, "format": "yolo", "root": "raw/src", "map": {"P.102": 0}},
        {"name": "off", "enabled": False, "format": "yolo", "root": "raw/missing", "map": {"P.102": 0}},
    ]}), encoding="utf-8")
    boxes = roi.load_raw_boxes(sources, tmp_path)
    assert list(boxes) == ["src__a"]
    flat = [v for box in boxes["src__a"] for v in box]
    assert flat == pytest.approx([0.4, 0.4, 0.6, 0.6, 0.05, 0.05, 0.15, 0.15])
