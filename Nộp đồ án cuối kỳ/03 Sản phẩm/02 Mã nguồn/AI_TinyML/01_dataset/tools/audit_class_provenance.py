"""Truy vết nhãn gốc của một lớp đích trong Dataset đã xuất (processed/) và ROI Crop - phục vụ rà soát phân tách nhãn gốc P.104 / P.111.

Dataset `processed/` chỉ lưu class_id 0..9, nên không biết một biển lớp 4 (`cam_xe_mo_to`) vốn là
P.104 hay P.111. Công cụ này chạy lại đúng hàm `collect()` của `remap_and_split.py` (cùng sources.yaml,
label_overrides, loại trùng, gộp cảnh) để lấy nhãn gốc và nhóm cảnh của từng bbox, rồi:

  1. đối chiếu từng bbox với file nhãn thật trong processed/labels/<split>/ (bảo đảm processed/ đúng là
     bản sinh từ cấu hình hiện tại - nếu lệch thì báo, không tự sửa);
  2. nối với manifest.csv của ROI Crop (theo ảnh nguồn + IoU bbox) để biết crop nào thuộc nhãn gốc nào;
  3. xuất CSV từng bbox + bảng tổng hợp theo nguồn / nhãn gốc / split (số bbox, số ảnh, số nhóm cảnh);
  4. (tùy chọn) xuất bảng ảnh crop để rà nhãn bằng mắt - ảnh dataset, lưu NGOÀI repo.

Ví dụ (từ thư mục gốc repo):
    python 01_dataset/tools/audit_class_provenance.py --class-id 4 --out 01_dataset/audit/class4 \
        --sheets <thư mục tạm>/class4_sheets
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

import cv2
import numpy as np

DATASET_DIR = Path(__file__).resolve().parents[1]
SPLITS = ("train", "val", "test")
COORD_TOL = 2e-6  # processed/labels ghi 6 chữ số thập phân
CSV_FIELDS = [
    "bbox_id", "split", "source", "source_image", "source_label", "scene_group",
    "cx", "cy", "w", "h", "img_w", "img_h", "box_w_px", "box_h_px", "roi_crop",
]


def load_remap_module() -> Any:
    path = DATASET_DIR / "remap_and_split.py"
    spec = importlib.util.spec_from_file_location("remap_and_split", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules.setdefault("remap_and_split", module)
    spec.loader.exec_module(module)
    return module


def read_label_file(path: Path) -> list[tuple[int, float, float, float, float]]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) == 5:
            rows.append((int(parts[0]), *map(float, parts[1:])))
    return rows


def index_processed(processed: Path) -> dict[str, tuple[str, Path]]:
    """Tên file nhãn (không đuôi) -> (split, đường dẫn)."""
    index: dict[str, tuple[str, Path]] = {}
    for split in SPLITS:
        for path in sorted((processed / "labels" / split).glob("*.txt")):
            if path.stem in index:
                raise ValueError(f"Ảnh '{path.stem}' nằm ở nhiều split ({index[path.stem][0]}, {split})")
            index[path.stem] = (split, path)
    return index


def iou(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> float:
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union > 0 else 0.0


def load_roi_manifest(path: Path, class_id: int) -> dict[str, list[dict[str, str]]]:
    by_image: dict[str, list[dict[str, str]]] = defaultdict(list)
    if not path.is_file():
        return by_image
    with path.open("r", encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["kind"] == "sign" and int(row["class_id"]) == class_id:
                by_image[row["source_image"]].append(row)
    return by_image


def collect_rows(
    rs: Any, sources_yaml: Path, classes_yaml: Path, processed: Path, roi_manifest: Path, class_id: int
) -> tuple[list[dict[str, Any]], list[str]]:
    """Trả về (dòng CSV cho mọi bbox của lớp đích, danh sách cảnh báo đối chiếu)."""
    class_names = rs.load_class_names(classes_yaml)
    sources = [s for s in (rs.load_yaml(sources_yaml) or {}).get("sources", []) if s.get("enabled", True)]
    samples, _ = rs.collect(sources, sources_yaml.parent, class_names, sources_yaml.parent)
    labels = index_processed(processed)
    roi = load_roi_manifest(roi_manifest, class_id)
    used_crops: set[str] = set()
    issues: list[str] = []
    rows: list[dict[str, Any]] = []
    used_names: dict[str, int] = defaultdict(int)

    for sample in sorted(samples, key=lambda s: (s.source, s.image_path.name)):
        if not sample.boxes:
            continue  # ảnh nền: không chứa bbox lớp đích
        stem = f"{sample.source}__{sample.image_path.stem}"
        used_names[stem] += 1
        if used_names[stem] > 1:
            stem = f"{stem}__{used_names[stem]}"  # cùng quy tắc đặt tên với export()
        targets = [i for i, b in enumerate(sample.boxes) if b.class_id == class_id]
        if not targets:
            continue
        if stem not in labels:
            issues.append(f"{stem}: có {len(targets)} bbox lớp {class_id} nhưng không có trong processed/")
            continue
        split, label_path = labels[stem]
        written = read_label_file(label_path)
        expected = [(b.class_id, b.cx, b.cy, b.w, b.h) for b in sample.boxes]
        if len(written) != len(expected) or any(
            w[0] != e[0] or max(abs(x - y) for x, y in zip(w[1:], e[1:])) > COORD_TOL
            for w, e in zip(written, expected)
        ):
            issues.append(f"{stem}: nhãn trong processed/ khác kết quả collect() hiện tại")
            continue
        image_name = f"{stem}{sample.image_path.suffix.lower()}"
        height, width = cv2.imdecode(np.fromfile(str(sample.image_path), dtype=np.uint8), cv2.IMREAD_GRAYSCALE).shape
        for index in targets:
            box = sample.boxes[index]
            px = ((box.cx - box.w / 2) * width, (box.cy - box.h / 2) * height,
                  (box.cx + box.w / 2) * width, (box.cy + box.h / 2) * height)
            crop, best = "", 0.0
            for row in roi.get(image_name, []):
                score = iou(px, tuple(float(row[k]) for k in ("box_x1", "box_y1", "box_x2", "box_y2")))
                if score > best and row["file"] not in used_crops:
                    crop, best = row["file"], score
            if best < 0.9:
                crop = ""
            else:
                used_crops.add(crop)
                if roi and split != crop.split("/", 1)[0]:
                    issues.append(f"{stem}#{index}: crop '{crop}' khác split với ảnh nguồn ({split})")
            rows.append({
                "bbox_id": f"{stem}#{index}", "split": split, "source": sample.source,
                "source_image": sample.image_path.relative_to(sources_yaml.parent).as_posix(),
                "source_label": box.source_class, "scene_group": sample.group,
                "cx": f"{box.cx:.6f}", "cy": f"{box.cy:.6f}", "w": f"{box.w:.6f}", "h": f"{box.h:.6f}",
                "img_w": width, "img_h": height,
                "box_w_px": round(box.w * width, 1), "box_h_px": round(box.h * height, 1),
                "roi_crop": crop,
            })
    unmatched = sum(len(v) for v in roi.values()) - len(used_crops)
    if roi and unmatched:
        issues.append(f"{unmatched} crop lớp {class_id} trong manifest không khớp bbox nào")
    return rows, issues


def summary_markdown(rows: list[dict[str, Any]], class_id: int, class_name: str, issues: list[str]) -> str:
    keyed: dict[tuple[str, str], dict[str, dict[str, set | int]]] = defaultdict(
        lambda: {sp: {"bbox": 0, "images": set(), "groups": set(), "crops": 0} for sp in SPLITS})
    for row in rows:
        cell = keyed[(row["source"], row["source_label"])][row["split"]]
        cell["bbox"] += 1
        cell["images"].add(row["source_image"])
        cell["groups"].add(row["scene_group"])
        cell["crops"] += bool(row["roi_crop"])

    lines = [
        f"# Truy vết nhãn gốc lớp {class_id} `{class_name}`",
        "",
        "> Sinh tự động bởi `01_dataset/tools/audit_class_provenance.py`. "
        "`nhóm` = nhóm chống rò rỉ của `remap_and_split.py` (sau `scene_merge`), "
        "không phải số biển vật lý độc lập.",
        "",
        "## 1. Theo nguồn và nhãn gốc",
        "",
        "Mỗi ô: `bbox / ảnh / nhóm`; cột ROI là số crop có trong `ce340_roi_cls` (biển cạnh < 12 px bị bỏ).",
        "",
        "| Nguồn | Nhãn gốc | Train | Val | Test | Tổng bbox | Crop ROI (train/val/test) |",
        "| :--- | :--- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for (source, label), cells in sorted(keyed.items()):
        fmt = [f"{c['bbox']} / {len(c['images'])} / {len(c['groups'])}" for c in cells.values()]
        total = sum(c["bbox"] for c in cells.values())
        crops = "/".join(str(c["crops"]) for c in cells.values())
        lines.append(f"| `{source}` | `{label}` | {' | '.join(fmt)} | {total} | {crops} |")

    by_label: dict[str, dict[str, list]] = defaultdict(lambda: {sp: [0, set(), set()] for sp in SPLITS})
    for row in rows:
        cell = by_label[row["source_label"]][row["split"]]
        cell[0] += 1
        cell[1].add(row["source_image"])
        cell[2].add(row["scene_group"])
    lines += ["", "## 2. Gộp theo nhãn gốc (mọi nguồn)", "",
              "| Nhãn gốc | Train | Val | Test | Tổng bbox |", "| :--- | ---: | ---: | ---: | ---: |"]
    for label, cells in sorted(by_label.items()):
        fmt = [f"{c[0]} / {len(c[1])} / {len(c[2])}" for c in cells.values()]
        lines.append(f"| `{label}` | {' | '.join(fmt)} | {sum(c[0] for c in cells.values())} |")

    lines += ["", "## 3. Đối chiếu processed/ và manifest ROI", ""]
    lines += [f"* {msg}" for msg in issues] if issues else ["* Khớp toàn bộ: mọi bbox trùng nhãn trong "
                                                          "`processed/labels`, không có crop thừa/thiếu ngoài "
                                                          "các biển bị bỏ vì quá nhỏ."]
    return "\n".join(lines) + "\n"


def write_sheets(rows: list[dict[str, Any]], dataset_dir: Path, out: Path, cell: int = 112, cols: int = 10) -> None:
    """Bảng ảnh crop (margin 40%) theo nhãn gốc để rà bằng mắt; kèm sheet_index.csv: ô -> bbox_id."""
    out.mkdir(parents=True, exist_ok=True)
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups[f"{row['source']}_{row['source_label']}"].append(row)
    index_rows = []
    for key, items in sorted(groups.items()):
        safe = "".join(ch if ch.isalnum() or ch in "._-" else "_" for ch in key)
        per_sheet = cols * 8
        for start in range(0, len(items), per_sheet):
            chunk = items[start:start + per_sheet]
            rows_n = (len(chunk) + cols - 1) // cols
            sheet = np.full((rows_n * (cell + 16), cols * cell, 3), 255, np.uint8)
            for k, row in enumerate(chunk):
                image = cv2.imdecode(np.fromfile(str(dataset_dir / row["source_image"]), np.uint8), cv2.IMREAD_COLOR)
                h, w = image.shape[:2]
                cx, cy = float(row["cx"]) * w, float(row["cy"]) * h
                side = max(float(row["w"]) * w, float(row["h"]) * h) * 1.4
                x1, y1 = int(max(0, cx - side / 2)), int(max(0, cy - side / 2))
                x2, y2 = int(min(w, cx + side / 2)), int(min(h, cy + side / 2))
                crop = cv2.resize(image[y1:max(y2, y1 + 1), x1:max(x2, x1 + 1)], (cell, cell),
                                  interpolation=cv2.INTER_CUBIC)
                r, c = divmod(k, cols)
                y0 = r * (cell + 16)
                sheet[y0:y0 + cell, c * cell:(c + 1) * cell] = crop
                cv2.putText(sheet, f"{start + k} {row['split'][:2]}", (c * cell + 2, y0 + cell + 12),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 1, cv2.LINE_AA)
                index_rows.append({"sheet": f"sheet_{safe}_{start // per_sheet:02d}.jpg",
                                   "cell": start + k, "bbox_id": row["bbox_id"], "split": row["split"]})
            cv2.imencode(".jpg", sheet)[1].tofile(str(out / f"sheet_{safe}_{start // per_sheet:02d}.jpg"))
    with (out / "sheet_index.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["sheet", "cell", "bbox_id", "split"])
        writer.writeheader()
        writer.writerows(index_rows)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--class-id", type=int, required=True, help="Lớp đích cần truy vết (0..9).")
    parser.add_argument("--sources", type=Path, default=DATASET_DIR / "sources.yaml")
    parser.add_argument("--classes", type=Path, default=DATASET_DIR / "classes.yaml")
    parser.add_argument("--processed", type=Path, default=DATASET_DIR / "processed")
    parser.add_argument("--roi-manifest", type=Path, default=DATASET_DIR / "roi_cls" / "manifest.csv")
    parser.add_argument("--out", type=Path, required=True, help="Thư mục ghi CSV + summary.md.")
    parser.add_argument("--sheets", type=Path, help="Thư mục ghi bảng ảnh crop (đặt ngoài repo).")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):  # console Windows cp1252 không in được tiếng Việt
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = parse_args(argv)
    rs = load_remap_module()
    class_names = rs.load_class_names(args.classes)
    if args.class_id not in class_names:
        raise SystemExit(f"class_id {args.class_id} không có trong {args.classes}")
    rows, issues = collect_rows(rs, args.sources.resolve(), args.classes, args.processed, args.roi_manifest,
                                args.class_id)
    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out / "bbox_provenance.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    summary = summary_markdown(rows, args.class_id, class_names[args.class_id], issues)
    (args.out / "summary.md").write_text(summary, encoding="utf-8")
    if args.sheets:
        write_sheets(rows, args.sources.resolve().parent, args.sheets)
    print(summary)
    return 1 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
