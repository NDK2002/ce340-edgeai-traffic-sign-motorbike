"""Cắt bộ dữ liệu ROI Classifier 11 lớp từ Dataset v3 ([K4], nhánh B - kiến trúc P1 trên ESP32-S3).

Quy trình:
    python 01_dataset/build_roi_classifier_dataset.py --zip 01_dataset/ce340_roi_cls_v1.zip
    (mặc định đọc 01_dataset/processed, nhãn gốc ở 01_dataset/raw, ghi ra 01_dataset/roi_cls)

Đầu ra (đọc thẳng bằng keras.utils.image_dataset_from_directory(<out>/train, ...)):
    <out>/{train,val,test}/{00_cam_di_nguoc_chieu,...,09_di_cham,10_background}/*.jpg
    <out>/manifest.csv            mỗi crop 1 dòng: ảnh gốc, bbox, vùng cắt, loại crop
    <out>/classes.txt             11 tên lớp theo thứ tự class_id (lớp 10 = background)
    <out>/roi_dataset_summary.md  phân bố crop theo lớp/split, số biển bị bỏ vì quá nhỏ
    Tên thư mục lớp có tiền tố 2 chữ số nên Keras sắp xếp ra đúng chỉ số = class_id; mọi split luôn
    có đủ 11 thư mục (kể cả lớp chưa có mẫu) để chỉ số lớp không bị lệch.

Đặc điểm:
    * Chống rò rỉ: crop của ảnh nào nằm đúng split của ảnh đó trong Dataset v3 (đã chia theo nhóm video).
    * Crop biển: hình vuông bao bbox, nới margin ngẫu nhiên trong [--margin] (mặc định 15% - 25%) mỗi
      phía, đẩy vào trong khi chạm mép ảnh, resize về --size (mặc định 128, train 96 thì tự thu nhỏ).
    * Biển có cạnh dài < --min-side px (trên ảnh gốc) bị bỏ vì quá mờ khi phóng to, có đếm trong báo cáo.
    * Lớp 10 background gồm 2 loại:
        - other_sign: biển KHÔNG thuộc 10 lớp (P.130, P.131a, P.103a, P.127 80 km/h...) lấy từ nhãn gốc
          trong raw/ (processed/ đã bỏ nhãn này) -> mẫu âm khó, dạy model không báo nhầm biển khác.
        - scene: vùng vuông ngẫu nhiên (cỡ giống crop biển) không chạm vào bất kỳ biển nào, kể cả biển
          ngoài 10 lớp chỉ có trong raw/.
      Số crop nền mỗi split = --background-ratio x số crop biển; --hard-negative-share là phần dành cho
      other_sign (thiếu thì bù bằng scene).
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import math
import random
import shutil
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import cv2
import numpy as np
import yaml

SCRIPT_DIR = Path(__file__).resolve().parent
SPLITS = ("train", "val", "test")
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
BACKGROUND = "background"


def _load_class_names(path: Path) -> list[str]:
    names = yaml.safe_load(path.read_text(encoding="utf-8"))["names"]
    if isinstance(names, dict):
        names = [names[k] for k in sorted(names, key=int)]
    return [str(n) for n in names]


CLASS_NAMES: list[str] = _load_class_names(SCRIPT_DIR / "classes.yaml") + [BACKGROUND]
BACKGROUND_ID = len(CLASS_NAMES) - 1
MANIFEST_FIELDS = ["file", "split", "class_id", "class_name", "kind", "source_image",
                   "box_x1", "box_y1", "box_x2", "box_y2", "crop_x1", "crop_y1", "crop_x2", "crop_y2"]

Rect = tuple[float, float, float, float]  # x1, y1, x2, y2


def class_dir(class_id: int) -> str:
    return f"{class_id:02d}_{CLASS_NAMES[class_id]}"


# geometry


def square_crop(box: Rect, img_w: int, img_h: int, margin: float) -> tuple[int, int, int, int]:
    """Vùng vuông bao bbox, nới `margin` mỗi phía theo cạnh dài, đẩy vào trong ảnh nếu chạm mép."""
    x1, y1, x2, y2 = box
    side = max(x2 - x1, y2 - y1) * (1 + 2 * margin)
    side = int(round(min(side, img_w, img_h)))
    side = max(side, 1)
    left = int(round((x1 + x2) / 2 - side / 2))
    top = int(round((y1 + y2) / 2 - side / 2))
    left = min(max(left, 0), img_w - side)
    top = min(max(top, 0), img_h - side)
    return left, top, left + side, top + side


def yolo_to_xyxy(line: str, img_w: int, img_h: int) -> Rect:
    _, cx, cy, w, h = line.split()[:5]
    cx, cy, w, h = float(cx) * img_w, float(cy) * img_h, float(w) * img_w, float(h) * img_h
    return cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2


def intersects(a: Rect, b: Rect) -> bool:
    return min(a[2], b[2]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[1], b[1])


def iou(a: Rect, b: Rect) -> float:
    iw = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    ih = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = iw * ih
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union > 0 else 0.0


# raw labels


def _import_remap_and_split():
    name = "remap_and_split"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, SCRIPT_DIR / "remap_and_split.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def load_raw_boxes(sources_path: Path, raw_root: Path) -> dict[str, list[Rect]]:
    """Mọi bbox trong nhãn gốc (kể cả lớp bị bỏ) của các nguồn đang bật, khóa theo tên file trong
    processed/ ('<nguồn>__<tên ảnh gốc>'), toạ độ chuẩn hóa 0..1."""
    rs = _import_remap_and_split()
    sources = (yaml.safe_load(sources_path.read_text(encoding="utf-8")) or {}).get("sources") or []
    boxes: dict[str, list[Rect]] = {}
    for spec in sources:
        if not spec.get("enabled", True):
            continue
        for image_path, anns in rs.iter_source(spec, raw_root):
            boxes[f"{spec['name']}__{image_path.stem}"] = [
                (max(0.0, x1), max(0.0, y1), min(1.0, x2), min(1.0, y2)) for _, x1, y1, x2, y2 in anns]
    return boxes


# image IO (np.fromfile/tofile: đường dẫn tiếng Việt trên Windows)


def read_image(path: Path) -> np.ndarray:
    image = cv2.imdecode(np.fromfile(str(path), dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError(f"Không đọc được ảnh: {path}")
    return image


def write_crop(image: np.ndarray, crop: tuple[int, int, int, int], size: int, path: Path, quality: int) -> None:
    x1, y1, x2, y2 = crop
    patch = image[y1:y2, x1:x2]
    interp = cv2.INTER_AREA if patch.shape[0] > size else cv2.INTER_LINEAR
    patch = cv2.resize(patch, (size, size), interpolation=interp)
    ok, buf = cv2.imencode(".jpg", patch, [cv2.IMWRITE_JPEG_QUALITY, quality])
    if not ok:
        raise ValueError(f"Không mã hóa được crop {path}")
    buf.tofile(str(path))


# build


@dataclass
class Stats:
    counts: Counter = field(default_factory=Counter)          # (split, class_id) -> số crop
    kinds: Counter = field(default_factory=Counter)           # (split, kind) -> số crop
    skipped_small: Counter = field(default_factory=Counter)   # (split, class_id) -> số biển bị bỏ
    hard_available: Counter = field(default_factory=Counter)  # split -> số biển ngoài 10 lớp dùng được
    raw_missing: int = 0                                      # ảnh processed không tìm thấy nhãn gốc
    warnings: list[str] = field(default_factory=list)


@dataclass
class _ImageInfo:
    path: Path
    width: int
    height: int
    signs: list[Rect]   # biển thuộc 10 lớp (processed)
    others: list[Rect]  # biển ngoài 10 lớp (chỉ có trong raw)


def _list_images(directory: Path) -> list[Path]:
    if not directory.is_dir():
        return []
    return sorted(p for p in directory.iterdir() if p.suffix.lower() in IMAGE_EXTS)


def _reset_output(out: Path) -> None:
    for split in SPLITS:
        if (out / split).exists():
            shutil.rmtree(out / split)  # tránh lẫn crop cũ của lần chạy trước
        for class_id in range(len(CLASS_NAMES)):
            (out / split / class_dir(class_id)).mkdir(parents=True)


def _fmt(value: float) -> str:
    return f"{value:.1f}"


def build(
    dataset: Path,
    out: Path,
    raw_boxes: dict[str, list[Rect]] | None,
    *,
    size: int = 128,
    margin: tuple[float, float] = (0.15, 0.25),
    min_side: float = 12,
    background_ratio: float = 0.5,
    hard_negative_share: float = 0.5,
    seed: int = 42,
    jpeg_quality: int = 95,
    scene_attempts: int = 50,
) -> Stats:
    """Sinh crop 11 lớp vào `out`. `raw_boxes` = load_raw_boxes(...) hoặc None nếu không có raw/
    (khi đó lớp nền không có other_sign và crop scene có thể dính biển ngoài 10 lớp)."""
    rng = random.Random(seed)
    stats = Stats()
    _reset_output(out)
    rows: list[dict] = []

    def add_row(split: str, class_id: int, kind: str, name: str, source: Path,
                box: Rect | None, crop: tuple[int, int, int, int]) -> Path:
        rel = Path(split) / class_dir(class_id) / name
        rows.append({
            "file": rel.as_posix(), "split": split, "class_id": class_id, "class_name": CLASS_NAMES[class_id],
            "kind": kind, "source_image": source.name,
            **{k: (_fmt(v) if box else "") for k, v in zip(("box_x1", "box_y1", "box_x2", "box_y2"), box or (0,) * 4)},
            **dict(zip(("crop_x1", "crop_y1", "crop_x2", "crop_y2"), crop)),
        })
        stats.counts[(split, class_id)] += 1
        stats.kinds[(split, kind)] += 1
        return out / rel

    for split in SPLITS:
        infos: list[_ImageInfo] = []
        crop_fracs: list[float] = []  # cạnh crop biển / cạnh ngắn ảnh -> cỡ crop scene
        hard_candidates: list[tuple[int, Rect, tuple[int, int, int, int]]] = []

        # Lượt 1: crop biển 10 lớp, ghi nhận vị trí mọi biển để chọn nền
        for image_path in _list_images(dataset / "images" / split):
            image = read_image(image_path)
            height, width = image.shape[:2]
            label_path = dataset / "labels" / split / f"{image_path.stem}.txt"
            lines = label_path.read_text(encoding="utf-8").splitlines() if label_path.is_file() else []
            labelled = [(int(line.split()[0]), yolo_to_xyxy(line, width, height)) for line in lines if line.strip()]
            signs = [box for _, box in labelled]

            others: list[Rect] = []
            if raw_boxes is not None:
                if image_path.stem not in raw_boxes:
                    stats.raw_missing += 1
                for x1, y1, x2, y2 in raw_boxes.get(image_path.stem, []):
                    box = (x1 * width, y1 * height, x2 * width, y2 * height)
                    if not any(iou(box, s) >= 0.5 for s in signs):
                        others.append(box)
            infos.append(_ImageInfo(image_path, width, height, signs, others))

            for index, (class_id, box) in enumerate(labelled):
                if max(box[2] - box[0], box[3] - box[1]) < min_side:
                    stats.skipped_small[(split, class_id)] += 1
                    continue
                crop = square_crop(box, width, height, rng.uniform(*margin))
                crop_fracs.append((crop[2] - crop[0]) / min(width, height))
                path = add_row(split, class_id, "sign", f"{image_path.stem}__{index}.jpg", image_path, box, crop)
                write_crop(image, crop, size, path, jpeg_quality)

            for box in others:
                if max(box[2] - box[0], box[3] - box[1]) < min_side:
                    continue
                crop = square_crop(box, width, height, rng.uniform(*margin))
                # Biển treo chung cột: bỏ crop nếu dính vào biển thuộc 10 lớp (sẽ thành nhãn sai)
                if not any(intersects(crop, s) for s in signs):
                    hard_candidates.append((len(infos) - 1, box, crop))

        # Lượt 2: chọn và cắt crop nền
        positives = sum(n for (sp, _), n in stats.counts.items() if sp == split)
        n_background = math.floor(background_ratio * positives + 0.5)
        n_hard = min(math.floor(n_background * hard_negative_share + 0.5), len(hard_candidates))
        stats.hard_available[split] = len(hard_candidates)
        planned: dict[int, list[tuple[str, Rect | None, tuple[int, int, int, int]]]] = defaultdict(list)
        for info_index, box, crop in rng.sample(hard_candidates, n_hard):
            planned[info_index].append(("other_sign", box, crop))

        n_scene = n_background - n_hard
        fracs = crop_fracs or [0.1]
        attempts = 0
        while n_scene > 0 and infos and attempts < scene_attempts * (n_background + 1):
            attempts += 1
            info_index = rng.randrange(len(infos))
            info = infos[info_index]
            side = max(1, min(int(round(rng.choice(fracs) * min(info.width, info.height))), info.width, info.height))
            left, top = rng.randint(0, info.width - side), rng.randint(0, info.height - side)
            crop = (left, top, left + side, top + side)
            taken = [c for _, _, c in planned.get(info_index, [])]
            if any(intersects(crop, b) for b in info.signs + info.others + taken):
                continue
            planned[info_index].append(("scene", None, crop))
            n_scene -= 1
        if n_scene > 0:
            stats.warnings.append(f"{split}: chỉ đặt được {n_background - n_hard - n_scene}/"
                                  f"{n_background - n_hard} crop nền 'scene' không chạm biển")

        for info_index in sorted(planned):
            info = infos[info_index]
            image = read_image(info.path)
            for k, (kind, box, crop) in enumerate(planned[info_index]):
                tag = "neg" if kind == "other_sign" else "bg"
                path = add_row(split, BACKGROUND_ID, kind, f"{info.path.stem}__{tag}{k}.jpg", info.path, box, crop)
                write_crop(image, crop, size, path, jpeg_quality)

    rows.sort(key=lambda r: (SPLITS.index(r["split"]), r["class_id"], r["file"]))
    with (out / "manifest.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=MANIFEST_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    (out / "classes.txt").write_text("\n".join(CLASS_NAMES) + "\n", encoding="utf-8")

    if raw_boxes is None:
        stats.warnings.append("Không dùng nhãn gốc raw/: lớp nền không có mẫu other_sign và crop scene "
                              "có thể chứa biển ngoài 10 lớp")
    elif stats.raw_missing:
        stats.warnings.append(f"{stats.raw_missing} ảnh trong dataset không tìm thấy nhãn gốc trong raw/")
    for class_id, name in enumerate(CLASS_NAMES):
        for split in SPLITS:
            if stats.counts[(split, class_id)] == 0:
                stats.warnings.append(f"Lớp {class_id} '{name}' không có crop nào trong split {split}")
    write_summary(out / "roi_dataset_summary.md", stats, dataset, size, margin, min_side,
                  background_ratio, hard_negative_share, seed)
    return stats


def write_summary(path: Path, stats: Stats, dataset: Path, size: int, margin: tuple[float, float],
                  min_side: float, background_ratio: float, hard_negative_share: float, seed: int) -> None:
    lines = [
        f"# BÁO CÁO BỘ DỮ LIỆU ROI CLASSIFIER {len(CLASS_NAMES)} LỚP — CE340 ([K4])",
        "",
        "> Sinh tự động bởi `01_dataset/build_roi_classifier_dataset.py`. Ảnh lưu trên Drive, không đưa lên GitHub.",
        "",
        f"* **Dataset nguồn:** `{dataset.resolve()}` (giữ nguyên split chống rò rỉ frame)",
        f"* **Tham số:** crop vuông `{size}x{size}`, margin `{margin[0]:.0%} - {margin[1]:.0%}`, "
        f"bỏ biển cạnh < `{min_side:g}` px, nền = `{background_ratio:g}` x số crop biển "
        f"(`{hard_negative_share:.0%}` là biển ngoài {BACKGROUND_ID} lớp biển), seed `{seed}`",
        "",
        "## 1. Số crop theo lớp",
        "",
        "| ID | Thư mục | Train | Val | Test | Tổng | Bỏ vì quá nhỏ |",
        "| ---: | :--- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for class_id in range(len(CLASS_NAMES)):
        per = [stats.counts[(sp, class_id)] for sp in SPLITS]
        small = sum(stats.skipped_small[(sp, class_id)] for sp in SPLITS)
        lines.append(f"| {class_id} | `{class_dir(class_id)}` | {' | '.join(map(str, per))} | {sum(per)} | "
                     f"{small if class_id != BACKGROUND_ID else '—'} |")
    totals = [sum(n for (s, _), n in stats.counts.items() if s == sp) for sp in SPLITS]
    lines.append(f"| | **Tổng** | {' | '.join(map(str, totals))} | {sum(totals)} | "
                 f"{sum(stats.skipped_small.values())} |")
    lines += [
        "",
        f"## 2. Thành phần lớp `{class_dir(BACKGROUND_ID)}`",
        "",
        f"| Split | Biển ngoài {BACKGROUND_ID} lớp (`other_sign`) | Có sẵn | Vùng nền (`scene`) |",
        "| :--- | ---: | ---: | ---: |",
    ]
    for sp in SPLITS:
        lines.append(f"| {sp} | {stats.kinds[(sp, 'other_sign')]} | {stats.hard_available[sp]} | "
                     f"{stats.kinds[(sp, 'scene')]} |")
    lines += ["", "## 3. Cảnh báo", ""]
    lines += [f"* ⚠️ {w}" for w in stats.warnings] or ["* Không có"]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# CLI


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Cắt bộ ROI Classifier 11 lớp từ Dataset v3 ([K4]).")
    parser.add_argument("--dataset", type=Path, default=SCRIPT_DIR / "processed",
                        help="Dataset YOLO đã chia (images/labels/{train,val,test}).")
    parser.add_argument("--out", type=Path, default=SCRIPT_DIR / "roi_cls")
    parser.add_argument("--sources", type=Path, default=SCRIPT_DIR / "sources.yaml",
                        help="sources.yaml dùng để đọc nhãn gốc (biển ngoài 10 lớp).")
    parser.add_argument("--raw-root", type=Path,
                        help="Gốc của đường dẫn trong sources.yaml (mặc định: thư mục chứa sources.yaml).")
    parser.add_argument("--no-raw", action="store_true",
                        help="Không đọc raw/ (nền không có other_sign, có thể dính biển ngoài 10 lớp).")
    parser.add_argument("--size", type=int, default=128, help="Cạnh ảnh crop đầu ra (px).")
    parser.add_argument("--margin", type=float, nargs=2, default=(0.15, 0.25), metavar=("MIN", "MAX"))
    parser.add_argument("--min-side", type=float, default=12, help="Bỏ biển có cạnh dài nhỏ hơn (px ảnh gốc).")
    parser.add_argument("--background-ratio", type=float, default=0.5,
                        help="Số crop nền mỗi split = tỉ lệ này x số crop biển.")
    parser.add_argument("--hard-negative-share", type=float, default=0.5,
                        help="Phần crop nền lấy từ biển ngoài 10 lớp (0..1).")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--zip", type=Path, help="Đóng gói thư mục đầu ra thành file .zip (VD ce340_roi_cls_v1.zip).")
    args = parser.parse_args(argv)
    if not 0 <= args.margin[0] <= args.margin[1]:
        parser.error("--margin cần 0 <= MIN <= MAX")
    if not 0 <= args.hard_negative_share <= 1 or args.background_ratio < 0:
        parser.error("--hard-negative-share phải trong [0, 1] và --background-ratio >= 0")
    return args


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):  # console Windows cp1252 không in được tiếng Việt
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = parse_args(argv)
    if not (args.dataset / "images").is_dir():
        raise SystemExit(f"Không thấy {args.dataset / 'images'} - chạy remap_and_split.py hoặc giải nén dataset v3")
    raw_boxes = None
    if not args.no_raw:
        raw_root = (args.raw_root or args.sources.parent).resolve()
        try:
            raw_boxes = load_raw_boxes(args.sources, raw_root)
        except FileNotFoundError as error:
            raise SystemExit(f"Không đọc được nhãn gốc ({error}). Tải raw/ về hoặc chạy với --no-raw") from error

    stats = build(args.dataset, args.out, raw_boxes, size=args.size, margin=tuple(args.margin),
                  min_side=args.min_side, background_ratio=args.background_ratio,
                  hard_negative_share=args.hard_negative_share, seed=args.seed)
    print({sp: sum(n for (s, _), n in stats.counts.items() if s == sp) for sp in SPLITS}, "->", args.out.resolve())
    print(f"Báo cáo: {args.out / 'roi_dataset_summary.md'}")
    if args.zip:
        archive = shutil.make_archive(str(args.zip.with_suffix("")), "zip", args.out)
        print(f"Đã đóng gói: {archive}")
    for w in stats.warnings:
        print(f"CẢNH BÁO: {w}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
