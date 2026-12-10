"""Kiểm thử tools/scene_leak_candidates.py và tools/build_clean_split.py (Issue #25) trên dữ liệu tổng hợp."""

from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

import cv2
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build_clean_split as bcs  # noqa: E402
import scene_leak_candidates as slc  # noqa: E402


def _scene(seed: int, size: tuple[int, int] = (360, 640)) -> np.ndarray:
    """Ảnh 'đường phố' tổng hợp: nhiều hình học ngẫu nhiên đủ góc cạnh cho SIFT."""
    rng = np.random.default_rng(seed)
    image = np.full((*size, 3), 90, np.uint8)
    for _ in range(160):
        x, y = int(rng.integers(0, size[1])), int(rng.integers(0, size[0]))
        color = tuple(int(c) for c in rng.integers(0, 255, 3))
        if rng.random() < 0.5:
            cv2.rectangle(image, (x, y), (x + int(rng.integers(8, 60)), y + int(rng.integers(8, 60))), color, -1)
        else:
            cv2.circle(image, (x, y), int(rng.integers(4, 30)), color, -1)
    return image


def _write(path: Path, image: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, 95])[1].tofile(str(path))


def test_matches_shifted_view_of_same_scene_not_other_scene(tmp_path: Path) -> None:
    processed = tmp_path / "processed"
    base = _scene(1)
    # Cùng cảnh, góc nhìn lệch: cắt dịch 40 px và phóng nhẹ - như hai frame cách nhau của cùng một đoạn đường.
    shifted = cv2.resize(base[20:340, 40:600], (640, 360))
    _write(processed / "images/train/cam__0001.jpg", base)
    _write(processed / "images/train/cam__0002.jpg", _scene(2))
    _write(processed / "images/train/cam__0003.jpg", _scene(3))
    _write(processed / "images/val/cam__0050.jpg", shifted)
    _write(processed / "images/test/cam__0060.jpg", _scene(4))
    images = slc.processed_images(processed)
    groups = {"cam__0001": "cam:a", "cam__0002": "cam:b", "cam__0003": "cam:c", "cam__0050": "cam:v",
              "cam__0060": "cam:t"}
    features = slc.load_features(images, tmp_path / "cache", width=640, n_features=600)
    rows = slc.find_candidates(images, groups, features, top_k=3)

    val_top = max((r for r in rows if r["image"] == "cam__0050"), key=lambda r: r["inliers"])
    assert val_top["train_image"] == "cam__0001" and val_top["train_group"] == "cam:a"
    assert val_top["inliers"] >= 50
    test_best = max((r["inliers"] for r in rows if r["image"] == "cam__0060"), default=0)
    assert test_best < 15

    group_rows = slc.summarize_groups(rows, images, groups, {"cam__0050": Counter({4: 2})})
    by_group = {r["scene_group"]: r for r in group_rows}
    assert set(by_group) == {"cam:v", "cam:t"}
    assert by_group["cam:v"]["classes"] == "4x2" and by_group["cam:v"]["train_group"] == "cam:a"
    # Cache dùng lại được: lần hai đọc từ .npz, kết quả giống hệt.
    again = slc.load_features(images, tmp_path / "cache", width=640, n_features=600)
    assert np.array_equal(again["cam__0050"][1], features["cam__0050"][1])


def _clean_fixture(tmp_path: Path) -> tuple[dict, dict, Path, dict]:
    processed = tmp_path / "processed"
    layout = {  # tên ảnh -> (split, nhóm, nhãn)
        "src__0001": ("train", "src:1", "0 0.5 0.5 0.1 0.1\n"),
        "src__0010": ("val", "src:10", "0 0.5 0.5 0.1 0.1\n4 0.2 0.2 0.1 0.1\n"),
        "src__0011": ("val", "src:10", "4 0.2 0.2 0.1 0.1\n"),
        "src__0020": ("val", "src:20", "0 0.5 0.5 0.1 0.1\n"),
        "src__0030": ("test", "src:30", "4 0.5 0.5 0.1 0.1\n"),
        "src__0040": ("test", "src:40", ""),
    }
    images = {}
    for stem, (split, _, label) in layout.items():
        path = processed / "images" / split / f"{stem}.jpg"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"")
        (processed / "labels" / split).mkdir(parents=True, exist_ok=True)
        (processed / "labels" / split / f"{stem}.txt").write_text(label, encoding="utf-8")
        images[stem] = (split, path)
    groups = {stem: group for stem, (_, group, _) in layout.items()}
    crops: dict[str, list[dict[str, str]]] = {}
    for stem, (split, _, label) in layout.items():
        rows = []
        for i, line in enumerate(label.splitlines()):
            cid = int(line.split()[0])
            rows.append({"file": f"{split}/{cid:02d}_x/{stem}__{i}.jpg", "split": split, "class_id": str(cid),
                         "class_name": f"c{cid}", "kind": "sign", "source_image": f"{stem}.jpg"})
        rows.append({"file": f"{split}/10_bg/{stem}__bg.jpg", "split": split, "class_id": "10",
                     "class_name": "background", "kind": "scene", "source_image": f"{stem}.jpg"})
        crops[f"{stem}.jpg"] = rows
    return images, groups, processed, crops


def _review(path: Path, rows: list[tuple[str, str, str, str]]) -> Path:
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["split", "scene_group", "verdict", "train_group", "note"])
        writer.writerows([(*r, "") for r in rows])
    return path


def test_build_keeps_only_clean_groups_with_their_roi_crops(tmp_path: Path) -> None:
    images, groups, processed, crops = _clean_fixture(tmp_path)
    review = bcs.load_review(_review(tmp_path / "review.csv", [
        ("val", "src:10", "leak", "src:1"), ("val", "src:20", "clean", ""),
        ("test", "src:30", "unsure", ""), ("test", "src:40", "clean", ""),
    ]))
    rows, stats = bcs.build(images, groups, review, processed, crops, {0: "c0", 4: "c4"})

    assert [r["path"] for r in rows["val"]] == [
        "images/val/src__0020.jpg", "val/00_x/src__0020__0.jpg", "val/10_bg/src__0020__bg.jpg"]
    assert [r["path"] for r in rows["test"] if r["type"] == "image"] == ["images/test/src__0040.jpg"]
    val_full, val_clean = stats["count"][("val", "full")], stats["count"][("val", "clean")]
    assert (val_full["n_images"], val_clean["n_images"]) == (3, 1)
    assert val_full["bbox"] == Counter({0: 2, 4: 2}) and val_clean["bbox"] == Counter({0: 1})
    assert val_full["images"][4] == 2 and val_clean["roi"][4] == 0
    assert stats["count"][("test", "clean")]["background"] == Counter({"scene": 1})
    text = bcs.summary_markdown(stats, "review.csv")
    assert "| val | `src:10` | leak | 2 | `src:1` |" in text
    assert "| test | `src:30` | unsure | 1 |" in text


def test_build_refuses_unreviewed_group_and_bad_rows(tmp_path: Path) -> None:
    images, groups, processed, crops = _clean_fixture(tmp_path)
    partial = bcs.load_review(_review(tmp_path / "partial.csv", [("val", "src:10", "clean", "")]))
    with pytest.raises(ValueError, match="chưa có kết luận"):
        bcs.build(images, groups, partial, processed, crops, {0: "c0"})
    with pytest.raises(ValueError, match="train_group"):
        bcs.load_review(_review(tmp_path / "leak.csv", [("val", "src:10", "leak", "")]))
    with pytest.raises(ValueError, match="không hợp lệ"):
        bcs.load_review(_review(tmp_path / "bad.csv", [("val", "src:10", "maybe", "")]))
