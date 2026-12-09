"""Kiểm thử tools/audit_class_provenance.py - chạy: python -m pytest 01_dataset/tests -q"""

from __future__ import annotations

import csv
import importlib.util
import sys
from pathlib import Path

import cv2
import numpy as np
import pytest
import yaml

DATASET_DIR = Path(__file__).resolve().parents[1]
CLASSES = DATASET_DIR / "classes.yaml"
spec = importlib.util.spec_from_file_location("audit_class_provenance",
                                              DATASET_DIR / "tools" / "audit_class_provenance.py")
audit = importlib.util.module_from_spec(spec)
sys.modules["audit_class_provenance"] = audit
spec.loader.exec_module(audit)
rs = audit.load_remap_module()

NAMES = ["P.104", "P.111", "P.130"]
MAP = {"P.104": "cam_xe_mo_to", "P.111": "cam_xe_mo_to", "P.130": "drop"}
SIZE = (64, 48)
MANIFEST_HEADER = ["file", "split", "class_id", "class_name", "kind", "source_image",
                   "box_x1", "box_y1", "box_x2", "box_y2", "crop_x1", "crop_y1", "crop_x2", "crop_y2"]


def write_png(path: Path, seed: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    image = np.random.default_rng(seed).integers(0, 255, size=(SIZE[1], SIZE[0], 3), dtype=np.uint8)
    cv2.imwrite(str(path), image)


@pytest.fixture()
def workspace(tmp_path: Path) -> Path:
    """20 clip x 2 frame; clip chẵn: P.104, clip lẻ: P.111; mọi ảnh kèm 1 biển P.130 bị bỏ."""
    root = tmp_path / "raw" / "src"
    (root / "data.yaml").parent.mkdir(parents=True, exist_ok=True)
    (root / "data.yaml").write_text(yaml.safe_dump({"names": NAMES}), encoding="utf-8")
    seed = 0
    for clip in range(20):
        for frame in range(2):
            stem = f"clip{clip:02d}_mp4-{frame:04d}_jpg.rf.{seed:08x}"
            write_png(root / "train" / "images" / f"{stem}.jpg", seed)
            label = root / "train" / "labels" / f"{stem}.txt"
            label.parent.mkdir(parents=True, exist_ok=True)
            label.write_text(f"2 0.2 0.2 0.1 0.1\n{clip % 2} 0.5 0.5 0.2 0.3\n", encoding="utf-8")
            seed += 1
    sources = {"sources": [{"name": "src", "format": "yolo", "root": "raw/src", "group": "auto", "map": MAP}]}
    (tmp_path / "sources.yaml").write_text(yaml.safe_dump(sources), encoding="utf-8")
    assert rs.main(["--sources", str(tmp_path / "sources.yaml"), "--classes", str(CLASSES),
                    "--out", str(tmp_path / "processed"), "--data-yaml", str(tmp_path / "data.yaml"),
                    "--summary", str(tmp_path / "summary.md"), "--min-instances", "1"]) == 0
    return tmp_path


def write_manifest(ws: Path, crop_for: str) -> None:
    """1 crop khớp bbox lớp 4 của ảnh `crop_for` (bbox 0.5 0.5 0.2 0.3 trên ảnh 64x48)."""
    split = next(p.parent.name for p in (ws / "processed" / "labels").glob(f"*/{crop_for}.txt"))
    with (ws / "manifest.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(MANIFEST_HEADER)
        writer.writerow([f"{split}/04_cam_xe_mo_to/{crop_for}__0.jpg", split, 4, "cam_xe_mo_to", "sign",
                         f"{crop_for}.jpg", 25.6, 16.8, 38.4, 31.2, 20, 12, 44, 36])


def run(ws: Path) -> tuple[int, list[dict[str, str]], str]:
    code = audit.main(["--class-id", "4", "--sources", str(ws / "sources.yaml"), "--classes", str(CLASSES),
                       "--processed", str(ws / "processed"), "--roi-manifest", str(ws / "manifest.csv"),
                       "--out", str(ws / "audit")])
    with (ws / "audit" / "bbox_provenance.csv").open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    return code, rows, (ws / "audit" / "summary.md").read_text(encoding="utf-8")


def test_traces_source_label_split_group_and_roi_crop(workspace: Path) -> None:
    first = "src__clip00_mp4-0000_jpg.rf.00000000"
    write_manifest(workspace, first)
    code, rows, summary = run(workspace)

    assert code == 0
    assert len(rows) == 40  # mỗi ảnh 1 biển lớp 4; P.130 bị bỏ không xuất hiện
    for row in rows:
        clip = int(row["source_image"].split("clip")[1][:2])
        assert row["source_label"] == NAMES[clip % 2]
        assert row["scene_group"] == f"src/clip{clip:02d}"
        assert row["bbox_id"].endswith("#0")
        label = workspace / "processed" / "labels" / row["split"] / f"{row['bbox_id'][:-2]}.txt"
        assert label.read_text(encoding="utf-8").split()[0] == "4"
    matched = [r for r in rows if r["roi_crop"]]
    assert [r["bbox_id"] for r in matched] == [f"{first}#0"]
    assert "Khớp toàn bộ" in summary
    assert "`P.104`" in summary and "`P.111`" in summary


def test_reports_processed_labels_that_drift_from_config(workspace: Path) -> None:
    write_manifest(workspace, "src__clip00_mp4-0000_jpg.rf.00000000")
    label = next((workspace / "processed" / "labels").glob("*/src__clip01_mp4-0000_*.txt"))
    label.write_text("4 0.4 0.5 0.2 0.3\n", encoding="utf-8")  # lệch so với collect()

    code, rows, summary = run(workspace)

    assert code == 1
    assert label.stem in summary
    assert all(not r["bbox_id"].startswith(label.stem) for r in rows)
