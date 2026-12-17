"""Lập tập val/test sạch (không trùng cảnh với train) từ kết luận kiểm tra bằng mắt - phương án B (tập val/test sạch).

Đầu vào:
  * `review.csv`: một dòng cho MỖI nhóm cảnh val/test (`split, scene_group, verdict, train_group, note`).
    `verdict` là `leak` (đã thấy cùng cảnh với ảnh train), `clean` (đã xem, không thấy trùng) hoặc `unsure`.
    Kết luận ghi tay sau khi xem ảnh ghép của `scene_leak_candidates.py`.
  * `processed/` (Dataset v3) và `roi_cls/manifest.csv` (ROI Crop v2).

Quy tắc: chỉ nhóm `clean` vào tập sạch. Nhóm `leak` và `unsure` bị loại cả nhóm (mọi ảnh, mọi bbox, mọi crop ROI kể
cả crop nền), vì trong một nhóm cảnh các ảnh là các frame của cùng một đoạn đường. Nhóm val/test không có trong
`review.csv` là lỗi, công cụ dừng thay vì tự coi là sạch.

Đầu ra (`--out`):
  * `clean_val.csv`, `clean_test.csv`: mỗi dòng một ảnh (`type=image`, `path` tính từ `processed/`) hoặc một crop
    ROI (`type=roi`, `path` tính từ `roi_cls/`, giống cột `file` của manifest).
  * `summary.md`: số ảnh / bbox / crop theo lớp, tập đầy đủ so với tập sạch, và danh sách nhóm bị loại.

Ví dụ (từ thư mục gốc repo):
    python 01_dataset/tools/build_clean_split.py --review 01_dataset/audit/issue25/review.csv \
        --out 01_dataset/audit/issue25
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scene_leak_candidates as slc  # noqa: E402

DATASET_DIR = slc.DATASET_DIR
EVAL_SPLITS = slc.EVAL_SPLITS
VERDICTS = ("leak", "clean", "unsure")
OUT_FIELDS = ["type", "path", "source_image", "scene_group", "class_id", "class_name", "kind"]


def load_review(path: Path) -> dict[tuple[str, str], dict[str, str]]:
    review: dict[tuple[str, str], dict[str, str]] = {}
    with path.open(encoding="utf-8", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            key = (row["split"], row["scene_group"])
            if row["verdict"] not in VERDICTS:
                raise ValueError(f"{path}:{line}: verdict '{row['verdict']}' không hợp lệ (dùng {'/'.join(VERDICTS)})")
            if row["verdict"] == "leak" and not row.get("train_group"):
                raise ValueError(f"{path}:{line}: nhóm leak phải ghi train_group đã đối chiếu")
            if key in review:
                raise ValueError(f"{path}:{line}: nhóm {key} bị ghi hai lần")
            review[key] = row
    return review


def load_manifest(path: Path) -> dict[str, list[dict[str, str]]]:
    """Ảnh nguồn (tên file) -> các dòng crop của ảnh đó."""
    crops: dict[str, list[dict[str, str]]] = defaultdict(list)
    with path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            crops[row["source_image"]].append(row)
    return crops


def read_labels(path: Path) -> Counter:
    counts: Counter = Counter()
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.split():
                counts[int(line.split()[0])] += 1
    return counts


def build(
    images: dict[str, tuple[str, Path]],
    groups: dict[str, str],
    review: dict[tuple[str, str], dict[str, str]],
    processed: Path,
    crops: dict[str, list[dict[str, str]]],
    class_names: dict[int, str],
) -> tuple[dict[str, list[dict[str, Any]]], dict[str, Any]]:
    """Trả về (split -> dòng CSV tập sạch, số liệu cho summary)."""
    members: dict[tuple[str, str], list[str]] = defaultdict(list)
    for stem, (split, _) in sorted(images.items()):
        if split in EVAL_SPLITS:
            if stem not in groups:
                raise ValueError(f"Ảnh {split}/{stem} không có nhóm cảnh trong collect() hiện tại")
            members[(split, groups[stem])].append(stem)
    missing = sorted(set(members) - set(review))
    if missing:
        raise ValueError(f"{len(missing)} nhóm val/test chưa có kết luận trong review.csv, ví dụ {missing[:3]}")
    extra = sorted(set(review) - set(members))
    if extra:
        raise ValueError(f"review.csv có {len(extra)} nhóm không tồn tại trong val/test, ví dụ {extra[:3]}")

    rows: dict[str, list[dict[str, Any]]] = {split: [] for split in EVAL_SPLITS}
    stats: dict[str, Any] = {
        "count": {(split, subset): {"images": Counter(), "bbox": Counter(), "roi": Counter(), "n_images": 0,
                                    "n_groups": 0, "background": Counter(), "groups": defaultdict(set)}
                  for split in EVAL_SPLITS for subset in ("full", "clean")},
        "verdicts": Counter(), "excluded": [],
    }
    for (split, group), stems in sorted(members.items()):
        verdict = review[(split, group)]["verdict"]
        stats["verdicts"][(split, stems[0].split("__", 1)[0], verdict)] += 1
        subsets = ("full", "clean") if verdict == "clean" else ("full",)
        if verdict != "clean":
            stats["excluded"].append((split, group, verdict, len(stems), review[(split, group)]))
        for subset in subsets:
            stats["count"][(split, subset)]["n_groups"] += 1
        for stem in stems:
            path = images[stem][1]
            labels = read_labels(processed / "labels" / split / f"{stem}.txt")
            image_crops = crops.get(path.name, [])
            for subset in subsets:
                cell = stats["count"][(split, subset)]
                cell["n_images"] += 1
                cell["images"].update(labels.keys())
                cell["bbox"].update(labels)
                for class_id in labels:
                    cell["groups"][class_id].add(group)
                for crop in image_crops:
                    if crop["kind"] == "sign":
                        cell["roi"][int(crop["class_id"])] += 1
                    else:
                        cell["background"][crop["kind"]] += 1
            if verdict != "clean":
                continue
            rows[split].append({"type": "image", "path": f"images/{split}/{path.name}", "source_image": path.name,
                                "scene_group": group, "class_id": "", "class_name": "", "kind": ""})
            for crop in sorted(image_crops, key=lambda c: c["file"]):
                if crop["split"] != split:
                    raise ValueError(f"Crop {crop['file']} ghi split {crop['split']} nhưng ảnh nguồn ở {split}")
                rows[split].append({"type": "roi", "path": crop["file"], "source_image": path.name,
                                    "scene_group": group, "class_id": crop["class_id"],
                                    "class_name": crop["class_name"], "kind": crop["kind"]})
    stats["class_names"] = class_names
    return rows, stats


def _pct(part: int, whole: int) -> str:
    return f"{100 * part / whole:.0f}%" if whole else "-"


def summary_markdown(stats: dict[str, Any], review_path: str) -> str:
    names = stats["class_names"]
    lines = [
        "# Tập val/test sạch - Kiểm định rò rỉ cảnh (phương án B)", "",
        "> Sinh tự động bởi `01_dataset/tools/build_clean_split.py` từ kết luận kiểm tra bằng mắt trong "
        f"`{review_path}`. Tập sạch = các nhóm cảnh val/test có `verdict = clean`; nhóm `leak` và `unsure` bị loại cả nhóm.",
        "",
        "## 1. Kết luận theo nhóm cảnh", "",
        "| Split | Nguồn | Nhóm | `clean` | `leak` | `unsure` |",
        "| :--- | :--- | ---: | ---: | ---: | ---: |",
    ]
    verdicts = stats["verdicts"]
    for split in EVAL_SPLITS:
        for source in sorted({s for (sp, s, _) in verdicts if sp == split}):
            counts = [verdicts[(split, source, v)] for v in VERDICTS]
            lines.append(f"| {split} | `{source}` | {sum(counts)} | {counts[1]} | {counts[0]} | {counts[2]} |")
    lines += ["", "## 2. Quy mô tập đầy đủ và tập sạch", "",
              "| Split | Ảnh | Nhóm cảnh | Bbox | Crop biển ROI | Crop nền ROI |",
              "| :--- | ---: | ---: | ---: | ---: | ---: |"]
    for split in EVAL_SPLITS:
        full, clean = stats["count"][(split, "full")], stats["count"][(split, "clean")]
        cells = []
        for key in ("n_images", "n_groups"):
            cells.append(f"{clean[key]} / {full[key]} ({_pct(clean[key], full[key])})")
        for key in ("bbox", "roi", "background"):
            a, b = sum(clean[key].values()), sum(full[key].values())
            cells.append(f"{a} / {b} ({_pct(a, b)})")
        lines.append(f"| {split} | " + " | ".join(cells) + " |")
    lines += ["", "Ô ghi `sạch / đầy đủ (tỷ lệ giữ lại)`. Ở mục 3, `Nhóm cảnh` = số nhóm cảnh có chứa lớp đó, xấp xỉ số "
              "biển vật lý độc lập (một nhóm thường là một biển chụp qua nhiều frame).", ""]
    for split in EVAL_SPLITS:
        full, clean = stats["count"][(split, "full")], stats["count"][(split, "clean")]
        lines += [f"## 3.{EVAL_SPLITS.index(split) + 1}. Theo lớp - {split}", "",
                  "| ID | Lớp | Nhóm cảnh | Ảnh | Bbox | Crop biển ROI |", "| ---: | :--- | ---: | ---: | ---: | ---: |"]
        for class_id, name in sorted(names.items()):
            cells = [f"{len(clean['groups'][class_id])} / {len(full['groups'][class_id])}"]
            cells += [f"{clean[k][class_id]} / {full[k][class_id]} ({_pct(clean[k][class_id], full[k][class_id])})"
                      for k in ("images", "bbox", "roi")]
            flag = " **(< 10 crop)**" if clean["roi"][class_id] < 10 else ""
            lines.append(f"| {class_id} | `{name}`{flag} | " + " | ".join(cells) + " |")
        background = ", ".join(f"`{k}` {clean['background'][k]} / {full['background'][k]}"
                               for k in sorted(full["background"]))
        lines += ["", f"Crop nền ROI (sạch / đầy đủ): {background or '-'}.", ""]
    lines += ["## 4. Nhóm bị loại", "",
              "| Split | Nhóm cảnh | Kết luận | Ảnh | Nhóm train trùng | Ghi chú |",
              "| :--- | :--- | :--- | ---: | :--- | :--- |"]
    for split, group, verdict, n_images, row in stats["excluded"]:
        lines.append(f"| {split} | `{group}` | {verdict} | {n_images} | `{row.get('train_group', '') or '-'}` | "
                     f"{row.get('note', '') or '-'} |")
    return "\n".join(lines) + "\n"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--review", type=Path, required=True)
    parser.add_argument("--processed", type=Path, default=DATASET_DIR / "processed")
    parser.add_argument("--sources", type=Path, default=DATASET_DIR / "sources.yaml")
    parser.add_argument("--classes", type=Path, default=DATASET_DIR / "classes.yaml")
    parser.add_argument("--roi-manifest", type=Path, default=DATASET_DIR / "roi_cls" / "manifest.csv")
    parser.add_argument("--out", type=Path, required=True)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    rs = slc.load_remap_module()
    images = slc.processed_images(args.processed)
    groups, _ = slc.scene_groups(rs, args.sources, args.classes)
    review = load_review(args.review)
    rows, stats = build(images, groups, review, args.processed, load_manifest(args.roi_manifest),
                        rs.load_class_names(args.classes))
    for split in EVAL_SPLITS:
        slc.write_csv(args.out / f"clean_{split}.csv", OUT_FIELDS, rows[split])
    review_path = args.review.as_posix()
    if "01_dataset/" in review_path:
        review_path = "01_dataset/" + review_path.split("01_dataset/", 1)[1]
    (args.out / "summary.md").write_text(summary_markdown(stats, review_path), encoding="utf-8")
    for split in EVAL_SPLITS:
        clean = stats["count"][(split, "clean")]
        print(f"{split}: {clean['n_images']} ảnh sạch, {sum(clean['roi'].values())} crop biển ROI")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
