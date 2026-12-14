import csv
import importlib.util
import sys
from pathlib import Path

import cv2
import numpy as np
import pytest

TOOL = Path(__file__).resolve().parents[1] / "tools" / "build_external_roi_test.py"
spec = importlib.util.spec_from_file_location("build_external_roi_test", TOOL)
ext = importlib.util.module_from_spec(spec)
sys.modules["build_external_roi_test"] = ext
spec.loader.exec_module(ext)


def test_source_key_strips_roboflow_and_copy_suffixes():
    assert ext.source_key("v26-068_jpeg.rf.abc123") == "v26-068"
    assert ext.source_key("v217-142 - Copy_jpeg.rf.ff00") == "v217-142"
    assert ext.source_key("0314-jpg_jpg.rf.6dfea5") == "0314-jpg"
    assert ext.source_key("IMG_1330_JPG.rf.1") == "IMG_1330"


def test_clip_group():
    assert ext.clip_group("v26-068") == "v26"
    assert ext.clip_group("IMG_1330") == "IMG_1330"


def test_noise_fraction_detects_salt_and_pepper():
    image = np.full((10, 10, 3), 128, np.uint8)
    assert ext.noise_fraction(image) == 0
    image[0, :5] = 255
    image[1, :5] = 0
    assert ext.noise_fraction(image) == pytest.approx(0.1)


def _write(path: Path, image: np.ndarray, label: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(path), image)
    label_path = path.parent.parent / "labels" / f"{path.stem}.txt"
    label_path.parent.mkdir(parents=True, exist_ok=True)
    label_path.write_text(label, encoding="utf-8")


def test_build_dedupes_versions_and_prefers_clean_split(tmp_path):
    raw = tmp_path / "raw"
    (raw).mkdir()
    (raw / "data.yaml").write_text("names: ['A', 'B', 'C']\n", encoding="utf-8")
    clean = np.full((100, 100, 3), 120, np.uint8)
    noisy = clean.copy()
    noisy[::7, ::7] = 255
    label = "0 0.5 0.5 0.3 0.3\n1 0.2 0.2 0.05 0.05\n2 0.8 0.8 0.2 0.2\n"
    # same source in train (2 augmented copies) and valid -> valid wins
    _write(raw / "train" / "images" / "v1-001_jpg.rf.a.jpg", noisy, label)
    _write(raw / "train" / "images" / "v1-001_jpg.rf.b.jpg", clean, label)
    _write(raw / "valid" / "images" / "v1-001 - Copy_jpg.rf.c.jpg", clean, label)
    # train-only source: pick least noisy copy, flag augmented
    _write(raw / "train" / "images" / "v2-005_jpg.rf.a.jpg", noisy, label)
    _write(raw / "train" / "images" / "v2-005_jpg.rf.b.jpg", clean, label)

    out = tmp_path / "out"
    mapping = ext.parse_map(["A=vong_xuyen", "B=toc_do_60", "C=background"], ext._load_builder().CLASS_NAMES)
    stats = ext.build(raw, out, mapping, size=32, margin=0.2, min_side=12, quality=90)

    rows = list(csv.DictReader((out / "manifest.csv").open(encoding="utf-8")))
    assert stats["source_images"] == 2
    assert stats["dropped_small"] == 2  # class B box is 5 px
    assert sorted((r["source_image"], r["split"], r["augmented"], r["class_name"]) for r in rows) == [
        ("v1-001", "valid", "0", "background"),
        ("v1-001", "valid", "0", "vong_xuyen"),
        ("v2-005", "train", "1", "background"),
        ("v2-005", "train", "1", "vong_xuyen"),
    ]
    picked = {r["source_image"]: r["picked_file"] for r in rows}
    assert picked["v2-005"] == "v2-005_jpg.rf.b.jpg"
    for row in rows:
        crop = cv2.imread(str(out / row["file"]))
        assert crop.shape == (32, 32, 3)


def test_parse_map_rejects_unknown_target():
    with pytest.raises(SystemExit):
        ext.parse_map(["A=not_a_class"], ext._load_builder().CLASS_NAMES)
