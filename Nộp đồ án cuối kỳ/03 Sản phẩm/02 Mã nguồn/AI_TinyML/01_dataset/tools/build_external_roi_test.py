"""Cắt crop ROI 128x128 từ một bộ YOLO bên ngoài để làm TẬP KIỂM TRA NGOÀI cho ROI Classifier.

Dùng để đo model đã đóng băng trên ảnh độc lập với Dataset v3 (không train, không chọn ngưỡng).

    python 01_dataset/tools/build_external_roi_test.py \
        --raw 01_dataset/raw/jbfbz --out 01_dataset/external_roi/jbfbz \
        --map "No going opposite=cam_di_nguoc_chieu" "Roundabout ahead=vong_xuyen" \
              "Speed limit 60kmh=toc_do_60" "No stopping=background" "No waiting=background"

Lớp nguồn không có trong --map bị bỏ (drop). Đích là tên lớp trong classes.yaml hoặc 'background'.

Xử lý bản export Roboflow:
    * Gom các bản của cùng ảnh gốc ('<gốc>_jpg.rf.<hash>', '<gốc> - Copy') thành 1 ảnh gốc, kể cả khi
      chúng rơi vào các split khác nhau -> mỗi biển vật lý trong 1 ảnh chỉ đếm 1 lần.
    * Ưu tiên bản ở valid/test (Roboflow chỉ augment train). Nếu ảnh gốc chỉ có ở train, chọn bản ít
      nhiễu muối tiêu nhất và ghi `augmented=1` để báo cáo tách riêng.
    * `group` = mã clip ('v26-068' -> 'v26') để đếm số cảnh độc lập.

Cách cắt giống build_roi_classifier_dataset.py nhưng margin cố định (mặc định 0,20 - giữa khoảng
0,15-0,25 lúc train) để kết quả tái lập được.
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import yaml

DATASET_DIR = Path(__file__).resolve().parents[1]
SPLIT_DIRS = ("valid", "test", "train")  # thứ tự ưu tiên khi ảnh gốc có ở nhiều split
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
MANIFEST_FIELDS = ["file", "class_id", "class_name", "source_class", "source_image", "picked_file",
                   "split", "augmented", "noise_frac", "group", "box_w", "box_h"]


def _load_builder():
    name = "build_roi_classifier_dataset"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, DATASET_DIR / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def source_key(stem: str) -> str:
    """Tên ảnh gốc: bỏ hậu tố Roboflow '_jpg.rf.<hash>' và ' - Copy'."""
    stem = re.split(r"_(?:jpe?g|png|bmp|webp)\.rf\.", stem, flags=re.IGNORECASE)[0]
    stem = re.sub(r"(?:\s*-\s*Copy(?:\s*\(\d+\))?)+$", "", stem, flags=re.IGNORECASE)
    return stem.strip()


def clip_group(key: str) -> str:
    """'v26-068' -> 'v26'; tên khác giữ nguyên (coi như 1 cảnh riêng)."""
    match = re.match(r"^(v\d+)-\d+", key)
    return match.group(1) if match else key


def noise_fraction(image: np.ndarray) -> float:
    """Tỉ lệ điểm ảnh đen tuyền/trắng tuyền ở cả 3 kênh (dấu hiệu nhiễu muối tiêu của augment)."""
    pure = np.all(image <= 2, axis=2) | np.all(image >= 253, axis=2)
    return float(pure.mean())


def parse_map(items: list[str], class_names: list[str]) -> dict[str, int]:
    mapping: dict[str, int] = {}
    for item in items:
        if "=" not in item:
            raise SystemExit(f"--map cần dạng 'lớp nguồn=đích': {item!r}")
        src, dst = (part.strip() for part in item.rsplit("=", 1))
        if dst not in class_names:
            raise SystemExit(f"Đích {dst!r} không có trong {class_names}")
        mapping[src] = class_names.index(dst)
    return mapping


def collect(raw: Path) -> dict[str, list[tuple[str, Path, Path]]]:
    """key ảnh gốc -> [(split, ảnh, nhãn)] theo thứ tự ưu tiên split."""
    versions: dict[str, list[tuple[str, Path, Path]]] = defaultdict(list)
    for split in SPLIT_DIRS:
        image_dir = raw / split / "images"
        if not image_dir.is_dir():
            continue
        for image in sorted(image_dir.iterdir()):
            if image.suffix.lower() not in IMAGE_EXTS:
                continue
            label = raw / split / "labels" / f"{image.stem}.txt"
            if label.exists():
                versions[source_key(image.stem)].append((split, image, label))
    return versions


def build(raw: Path, out: Path, mapping: dict[str, int], size: int, margin: float,
          min_side: float, quality: int) -> Counter:
    builder = _load_builder()
    class_names = builder.CLASS_NAMES
    source_names = yaml.safe_load((raw / "data.yaml").read_text(encoding="utf-8"))["names"]
    if isinstance(source_names, dict):
        source_names = [source_names[k] for k in sorted(source_names, key=int)]
    unknown = set(mapping) - set(source_names)
    if unknown:
        raise SystemExit(f"Lớp trong --map không có ở nguồn: {sorted(unknown)}; nguồn có {source_names}")

    for class_id in range(len(class_names)):
        (out / builder.class_dir(class_id)).mkdir(parents=True, exist_ok=True)

    stats: Counter = Counter()
    rows = []
    for key, versions in sorted(collect(raw).items()):
        best_split = versions[0][0]
        candidates = [v for v in versions if v[0] == best_split]
        scored = []
        for split, image_path, label_path in candidates:
            image = builder.read_image(image_path)
            scored.append((noise_fraction(image), split, image_path, label_path, image))
        noise, split, image_path, label_path, image = min(scored, key=lambda item: item[0])
        augmented = int(split == "train")
        stats["source_images"] += 1
        stats[f"source_images_{'aug' if augmented else 'clean'}"] += 1

        img_h, img_w = image.shape[:2]
        lines = [line for line in label_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        for index, line in enumerate(lines):
            source_class = source_names[int(line.split()[0])]
            if source_class not in mapping:
                stats["dropped_unmapped"] += 1
                continue
            box = builder.yolo_to_xyxy(line, img_w, img_h)
            box_w, box_h = box[2] - box[0], box[3] - box[1]
            if max(box_w, box_h) < min_side:
                stats["dropped_small"] += 1
                continue
            class_id = mapping[source_class]
            crop = builder.square_crop(box, img_w, img_h, margin)
            safe_key = re.sub(r"[^\w.-]+", "_", key)
            name = f"{safe_key}_{index:02d}.jpg"
            builder.write_crop(image, crop, size, out / builder.class_dir(class_id) / name, quality)
            rows.append({
                "file": f"{builder.class_dir(class_id)}/{name}", "class_id": class_id,
                "class_name": class_names[class_id], "source_class": source_class,
                "source_image": key, "picked_file": image_path.name, "split": split,
                "augmented": augmented, "noise_frac": f"{noise:.5f}", "group": clip_group(key),
                "box_w": round(box_w, 1), "box_h": round(box_h, 1),
            })
            stats[f"crops_{class_names[class_id]}{'_aug' if augmented else ''}"] += 1

    with (out / "manifest.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=MANIFEST_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    (out / "classes.txt").write_text("\n".join(class_names) + "\n", encoding="utf-8")
    return stats


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--raw", type=Path, required=True, help="Thư mục export YOLO (data.yaml + train/valid/test).")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--map", nargs="+", required=True, metavar="NGUỒN=ĐÍCH")
    parser.add_argument("--size", type=int, default=128)
    parser.add_argument("--margin", type=float, default=0.20)
    parser.add_argument("--min-side", type=float, default=12, help="Bỏ biển có cạnh dài nhỏ hơn (px ảnh gốc).")
    parser.add_argument("--quality", type=int, default=95)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    mapping = parse_map(args.map, _load_builder().CLASS_NAMES)
    stats = build(args.raw, args.out, mapping, args.size, args.margin, args.min_side, args.quality)
    for key in sorted(stats):
        print(f"{key}: {stats[key]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
