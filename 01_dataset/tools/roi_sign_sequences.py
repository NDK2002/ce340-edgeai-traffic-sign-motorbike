"""Gom crop biển của ROI Crop (`manifest.csv`) thành chuỗi frame liên tiếp của cùng một biển - hỗ trợ [K5]-3.

Mỗi lớp ở val/test chỉ có vài biển thật, mỗi biển được cắt ở nhiều frame liên tiếp của cùng một video. Vì vậy
một lỗi của model thường lặp lại trên cả chuỗi, và recall theo lớp phản ánh vài biển chứ không phải hàng chục mẫu
độc lập. Công cụ này gán `sequence_id` cho từng crop biển để có thể tính độ chính xác theo chuỗi khi có file dự
đoán từng crop, và ghi lại các lớp khác cùng xuất hiện trong ảnh nguồn (cột, giá long môn nhiều biển).

Quy tắc gom (heuristic, kiểm tra lại bằng mắt trước khi báo số "biển vật lý"):
  * Nguồn có tên clip (`roboflow_vn`: `IMG_4166-MOV_out0058...`): cả clip là một chuỗi cho mỗi lớp.
  * Nguồn chỉ có số thứ tự ảnh (`vn_dashcam`: `0751`): ảnh liền nhau, cách nhau tối đa `--max-gap`, là một
    chuỗi. Số thứ tự `vn_dashcam` xen kẽ nhiều video (Issue #25), nên một biển có thể bị tách thành vài chuỗi.
  * Nhiều biển cùng lớp trong một ảnh (ví dụ 3 biển 60 ở `vn_dashcam__2487`) được tính là một chuỗi.

Ví dụ (từ thư mục gốc repo):
    python 01_dataset/tools/roi_sign_sequences.py --out 01_dataset/audit/roi_sequences
"""

from __future__ import annotations

import argparse
import csv
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CLIP_RE = re.compile(r"^(?P<clip>.+?)-MOV_out(?P<frame>\d+)")
CSV_FIELDS = ["file", "split", "class_id", "class_name", "source", "source_image", "clip", "frame",
              "sequence_id", "box_w_px", "cooccur_classes"]


def parse_source_image(name: str) -> tuple[str, str, int]:
    """`<nguồn>__<stem>.<ext>` -> (nguồn, clip, frame). Không có clip thì clip = ""; không đọc được số thì frame = -1."""
    source, _, stem = Path(name).stem.partition("__")
    match = CLIP_RE.match(stem)
    if match:
        return source, match["clip"], int(match["frame"])
    if stem.isdigit():
        return source, "", int(stem)
    return source, stem, -1


def load_sign_rows(manifest: Path, splits: list[str]) -> list[dict[str, Any]]:
    with manifest.open(encoding="utf-8", newline="") as stream:
        rows = [r for r in csv.DictReader(stream) if r["kind"] == "sign" and r["split"] in splits]
    for row in rows:
        row["source"], row["clip"], row["frame"] = parse_source_image(row["source_image"])
        row["class_id"] = int(row["class_id"])
        row["box_w_px"] = round(float(row["box_x2"]) - float(row["box_x1"]), 1)
    return rows


def assign_sequences(rows: list[dict[str, Any]], max_gap: int) -> None:
    """Gán `sequence_id` dạng `<class_id>-<split>-<k>` và `cooccur_classes` cho từng dòng (sửa tại chỗ)."""
    groups: dict[tuple[str, int], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups[(row["split"], row["class_id"])].append(row)
    for (split, class_id), members in groups.items():
        members.sort(key=lambda r: (r["source"], r["clip"], r["frame"], r["file"]))
        k, previous = 0, None
        for row in members:
            new = (previous is None or (row["source"], row["clip"]) != (previous["source"], previous["clip"])
                   or (not row["clip"] and (row["frame"] < 0 or row["frame"] - previous["frame"] > max_gap)))
            k += new
            row["sequence_id"] = f"{class_id:02d}-{split}-{k:02d}"
            previous = row

    classes_in_image: dict[tuple[str, str], set[str]] = defaultdict(set)
    for row in rows:
        classes_in_image[(row["split"], row["source_image"])].add(row["class_name"])
    for row in rows:
        others = classes_in_image[(row["split"], row["source_image"])] - {row["class_name"]}
        row["cooccur_classes"] = ";".join(sorted(others))


def summarize(rows: list[dict[str, Any]], splits: list[str]) -> str:
    by_class: dict[tuple[str, int], list[dict[str, Any]]] = defaultdict(list)
    by_sequence: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        by_class[(row["split"], row["class_id"])].append(row)
        by_sequence[row["sequence_id"]].append(row)

    lines = [
        "# Chuỗi biển trong ROI Crop theo lớp và split ([K5]-3)",
        "",
        "> Sinh tự động bởi `01_dataset/tools/roi_sign_sequences.py`. `chuỗi` = các crop cùng lớp từ cùng một clip"
        " (`roboflow_vn`) hoặc từ các ảnh có số thứ tự liền nhau (`vn_dashcam`). Đây là heuristic, không phải số"
        " biển vật lý đã kiểm tra bằng mắt.",
        "",
        "## 1. Theo lớp",
        "",
        "Cột `chuỗi lớn nhất` = tỷ lệ crop của lớp nằm trong chuỗi đông nhất. `có lớp khác` = số crop mà ảnh nguồn"
        " còn chứa biển thuộc lớp khác trong 10 lớp.",
        "",
        "| Split | ID | Lớp | Crop | Chuỗi | Chuỗi lớn nhất | Trung vị rộng (px) | Có lớp khác |",
        "| :--- | ---: | :--- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for split in splits:
        for (s, class_id), members in sorted(by_class.items(), key=lambda kv: kv[0][1]):
            if s != split:
                continue
            sizes = defaultdict(int)
            for row in members:
                sizes[row["sequence_id"]] += 1
            largest = max(sizes.values())
            median_w = statistics.median(r["box_w_px"] for r in members)
            with_others = sum(1 for r in members if r["cooccur_classes"])
            lines.append(f"| {split} | {class_id} | `{members[0]['class_name']}` | {len(members)} | {len(sizes)} | "
                         f"{largest}/{len(members)} ({100 * largest / len(members):.0f}%) | {median_w:.0f} | {with_others} |")

    lines += ["", "## 2. Danh sách chuỗi", "",
              "| Chuỗi | Lớp | Nguồn | Ảnh đầu → cuối | Crop | Rộng (px) min–max | Lớp khác trong ảnh |",
              "| :--- | :--- | :--- | :--- | ---: | :--- | :--- |"]
    for sequence_id in sorted(by_sequence, key=lambda s: (splits.index(s.split("-")[1]), s)):
        members = sorted(by_sequence[sequence_id], key=lambda r: (r["frame"], r["file"]))
        first, last = (Path(members[i]["source_image"]).stem.partition("__")[2].split("_png")[0] for i in (0, -1))
        widths = [r["box_w_px"] for r in members]
        others = sorted({c for r in members for c in r["cooccur_classes"].split(";") if c})
        lines.append(f"| `{sequence_id}` | `{members[0]['class_name']}` | `{members[0]['source']}` | "
                     f"`{first}` → `{last}` | {len(members)} | {min(widths):.0f}–{max(widths):.0f} | "
                     f"{', '.join(f'`{c}`' for c in others) or '—'} |")
    return "\n".join(lines) + "\n"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--manifest", type=Path, default=ROOT / "roi_cls" / "manifest.csv")
    parser.add_argument("--splits", nargs="+", default=["val", "test"])
    parser.add_argument("--max-gap", type=int, default=3,
                        help="Khoảng cách số thứ tự ảnh tối đa trong một chuỗi (nguồn không có tên clip).")
    parser.add_argument("--out", type=Path, required=True, help="Thư mục ghi sign_sequences.csv + summary.md.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):  # console Windows cp1252 không in được tiếng Việt
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = parse_args(argv)
    rows = load_sign_rows(args.manifest, args.splits)
    if not rows:
        raise SystemExit(f"Không có crop biển nào thuộc split {args.splits} trong {args.manifest}")
    assign_sequences(rows, args.max_gap)
    rows.sort(key=lambda r: (args.splits.index(r["split"]), r["sequence_id"], r["frame"], r["file"]))
    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out / "sign_sequences.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=CSV_FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    summary = summarize(rows, args.splits)
    (args.out / "summary.md").write_text(summary, encoding="utf-8")
    print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
