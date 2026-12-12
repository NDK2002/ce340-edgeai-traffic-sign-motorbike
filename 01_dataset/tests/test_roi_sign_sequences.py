"""Kiểm thử tools/roi_sign_sequences.py ([K5]-3) - chạy: python -m pytest 01_dataset/tests -q"""

from __future__ import annotations

import csv
import importlib.util
import sys
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "tools" / "roi_sign_sequences.py"
spec = importlib.util.spec_from_file_location("roi_sign_sequences", MODULE_PATH)
seq = importlib.util.module_from_spec(spec)
sys.modules["roi_sign_sequences"] = seq
spec.loader.exec_module(seq)

FIELDS = ["file", "split", "class_id", "class_name", "kind", "source_image",
          "box_x1", "box_y1", "box_x2", "box_y2", "crop_x1", "crop_y1", "crop_x2", "crop_y2"]


def manifest_row(split: str, class_id: int, class_name: str, source_image: str, index: int = 0,
                 kind: str = "sign", width: float = 20.0) -> dict[str, str]:
    stem = Path(source_image).stem
    return {"file": f"{split}/{class_id:02d}_{class_name}/{stem}__{index}.jpg", "split": split,
            "class_id": str(class_id), "class_name": class_name, "kind": kind, "source_image": source_image,
            "box_x1": "10", "box_y1": "10", "box_x2": str(10 + width), "box_y2": "30",
            "crop_x1": "0", "crop_y1": "0", "crop_x2": "40", "crop_y2": "40"}


def test_parse_source_image() -> None:
    assert seq.parse_source_image("roboflow_vn__IMG_4166-MOV_out0058_png.rf.ab12.jpg") == ("roboflow_vn", "IMG_4166", 58)
    assert seq.parse_source_image("vn_dashcam__0751.jpg") == ("vn_dashcam", "", 751)
    assert seq.parse_source_image("other__photo_a.jpg") == ("other", "photo_a", -1)


def test_sequences_gap_clip_and_cooccurrence(tmp_path: Path) -> None:
    rows = [
        # vn_dashcam lớp 6: 0751-0753 liền nhau (gap 1), 0757 cách 4 > max_gap 3 -> chuỗi mới
        manifest_row("test", 6, "toc_do_40", "vn_dashcam__0751.jpg"),
        manifest_row("test", 6, "toc_do_40", "vn_dashcam__0753.jpg"),
        manifest_row("test", 6, "toc_do_40", "vn_dashcam__0757.jpg"),
        # cùng ảnh 0751 có thêm biển lớp 8 (giá long môn nhiều biển)
        manifest_row("test", 8, "toc_do_60", "vn_dashcam__0751.jpg"),
        # roboflow: cả clip IMG_4166 là một chuỗi dù frame cách xa; clip khác -> chuỗi khác
        manifest_row("test", 6, "toc_do_40", "roboflow_vn__IMG_4166-MOV_out0010_png.rf.a.jpg"),
        manifest_row("test", 6, "toc_do_40", "roboflow_vn__IMG_4166-MOV_out0090_png.rf.b.jpg"),
        manifest_row("test", 6, "toc_do_40", "roboflow_vn__IMG_4170-MOV_out0001_png.rf.c.jpg"),
        # cùng ảnh ở split khác không được tính là cùng xuất hiện; crop nền bị bỏ qua
        manifest_row("val", 6, "toc_do_40", "vn_dashcam__0751.jpg"),
        manifest_row("test", 10, "background", "vn_dashcam__0751.jpg", index=5, kind="scene"),
    ]
    manifest = tmp_path / "manifest.csv"
    with manifest.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    out = tmp_path / "out"
    assert seq.main(["--manifest", str(manifest), "--out", str(out)]) == 0
    with (out / "sign_sequences.csv").open(encoding="utf-8") as stream:
        result = {(r["split"], r["source_image"], r["class_name"]): r for r in csv.DictReader(stream)}

    assert len(result) == 8  # bỏ crop nền
    seq_of = {key: r["sequence_id"] for key, r in result.items()}
    t40 = lambda image: seq_of[("test", image, "toc_do_40")]  # noqa: E731
    clip_a = "roboflow_vn__IMG_4166-MOV_out0010_png.rf.a.jpg"
    clip_b = "roboflow_vn__IMG_4166-MOV_out0090_png.rf.b.jpg"
    assert t40(clip_a) == t40(clip_b)
    assert t40("roboflow_vn__IMG_4170-MOV_out0001_png.rf.c.jpg") != t40(clip_a)
    assert t40("vn_dashcam__0751.jpg") == t40("vn_dashcam__0753.jpg")
    assert t40("vn_dashcam__0757.jpg") != t40("vn_dashcam__0753.jpg")
    assert len({t40(r[1]) for r in result if r[0] == "test" and r[2] == "toc_do_40"}) == 4

    assert result[("test", "vn_dashcam__0751.jpg", "toc_do_40")]["cooccur_classes"] == "toc_do_60"
    assert result[("test", "vn_dashcam__0753.jpg", "toc_do_40")]["cooccur_classes"] == ""
    assert result[("val", "vn_dashcam__0751.jpg", "toc_do_40")]["cooccur_classes"] == ""

    summary = (out / "summary.md").read_text(encoding="utf-8")
    assert "| test | 6 | `toc_do_40` | 6 | 4 | 2/6 (33%) | 20 | 1 |" in summary
