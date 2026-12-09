"""Tìm ảnh val/test có thể trùng cảnh với ảnh train - hỗ trợ Issue #25 (phương án B: tập val/test sạch).

`remap_and_split.py` chỉ gộp các ảnh *liền kề* giống nhau (`scene_merge`). Ở `vn_dashcam`, số thứ tự ảnh xen kẽ
nhiều đoạn video, nên cùng một cảnh có thể nằm rải rác ở train, val và test. Độ giống toàn ảnh (`scene_feature`)
cũng bỏ sót khi góc quay lệch hoặc bị che một phần (ví dụ val `1388` / train `1389` chỉ giống khoảng 0,5).

Công cụ này so khớp điểm đặc trưng cục bộ, không dùng độ giống toàn ảnh:
  1. trích SIFT (RootSIFT) cho mọi ảnh trong `processed/images/<split>/`, lưu cache `.npz` NGOÀI repo;
  2. với từng ảnh val/test, bỏ phiếu bằng FLANN trên toàn bộ descriptor ảnh train *cùng nguồn* để lấy
     `--top-k` ảnh train ứng viên (không giới hạn theo số thứ tự ảnh);
  3. kiểm tra hình học từng cặp ứng viên (ma trận cơ bản, RANSAC/MAGSAC) và đếm điểm khớp hợp lệ (`inliers`);
  4. gom theo nhóm cảnh của `remap_and_split.py` (chạy lại `collect()` với `sources.yaml` hiện tại) và xuất
     `candidates.csv` (từng cặp ảnh) + `groups.csv` (từng nhóm val/test, cặp mạnh nhất);
  5. (tùy chọn `--sheets`) xuất ảnh ghép "ảnh val/test | ảnh train khớp nhất" cho từng nhóm để kiểm tra bằng mắt.

`inliers` chỉ dùng để xếp thứ tự và chọn cặp cần xem. Kết luận trùng / không trùng ghi tay vào `review.csv`
sau khi xem ảnh (xem `build_clean_split.py`); không suy ra kết luận từ ngưỡng.

Ví dụ (từ thư mục gốc repo):
    python 01_dataset/tools/scene_leak_candidates.py --out 01_dataset/audit/issue25 \
        --cache <thư mục tạm>/sift_cache --sheets <thư mục tạm>/issue25_sheets
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import cv2
import numpy as np

DATASET_DIR = Path(__file__).resolve().parents[1]
SPLITS = ("train", "val", "test")
EVAL_SPLITS = ("val", "test")
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp"}
CANDIDATE_FIELDS = ["split", "source", "image", "scene_group", "rank", "votes", "inliers",
                    "train_image", "train_group"]
GROUP_FIELDS = ["split", "source", "scene_group", "n_images", "n_bbox", "classes", "best_inliers",
                "best_votes", "query_image", "train_image", "train_group", "sheet"]


def load_remap_module() -> Any:
    path = DATASET_DIR / "remap_and_split.py"
    spec = importlib.util.spec_from_file_location("remap_and_split", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules.setdefault("remap_and_split", module)
    spec.loader.exec_module(module)
    return module


def processed_images(processed: Path) -> dict[str, tuple[str, Path]]:
    """Tên ảnh (không đuôi) -> (split, đường dẫn) cho mọi ảnh trong processed/images/<split>/."""
    index: dict[str, tuple[str, Path]] = {}
    for split in SPLITS:
        for path in sorted((processed / "images" / split).iterdir()):
            if path.suffix.lower() not in IMAGE_EXTS:
                continue
            if path.stem in index:
                raise ValueError(f"Ảnh '{path.stem}' nằm ở nhiều split ({index[path.stem][0]}, {split})")
            index[path.stem] = (split, path)
    return index


def scene_groups(rs: Any, sources_yaml: Path, classes_yaml: Path) -> tuple[dict[str, str], dict[str, Counter]]:
    """Chạy lại `collect()` -> (tên ảnh đã xuất -> nhóm cảnh, tên ảnh -> số bbox theo class_id).

    Đặt tên giống `export()`: `<nguồn>__<stem>`, trùng tên thì thêm `__N`. Nhóm cảnh được ghi kèm tiền tố nguồn
    để nhóm của hai nguồn khác nhau không trùng tên."""
    class_names = rs.load_class_names(classes_yaml)
    sources = [s for s in (rs.load_yaml(sources_yaml) or {}).get("sources", []) if s.get("enabled", True)]
    samples, _ = rs.collect(sources, sources_yaml.parent, class_names, sources_yaml.parent)
    groups: dict[str, str] = {}
    boxes: dict[str, Counter] = {}
    used: Counter = Counter()
    for sample in sorted(samples, key=lambda s: (s.source, s.image_path.name)):
        stem = f"{sample.source}__{sample.image_path.stem}"
        used[stem] += 1
        if used[stem] > 1:
            stem = f"{stem}__{used[stem]}"
        groups[stem] = f"{sample.source}:{sample.group}"
        boxes[stem] = Counter(b.class_id for b in sample.boxes)
    return groups, boxes


def read_gray(path: Path, width: int) -> np.ndarray:
    image = cv2.imdecode(np.fromfile(str(path), dtype=np.uint8), cv2.IMREAD_GRAYSCALE)
    if image is None:
        raise ValueError(f"Không đọc được ảnh: {path}")
    if image.shape[1] > width:
        image = cv2.resize(image, (width, round(image.shape[0] * width / image.shape[1])), interpolation=cv2.INTER_AREA)
    return image


def root_sift(descriptors: np.ndarray) -> np.ndarray:
    descriptors = descriptors / (np.abs(descriptors).sum(axis=1, keepdims=True) + 1e-7)
    return np.sqrt(descriptors).astype(np.float32)


def extract_features(path: Path, width: int, n_features: int) -> tuple[np.ndarray, np.ndarray]:
    """(toạ độ điểm N×2 theo ảnh đã thu nhỏ, RootSIFT N×128). Ảnh không có điểm nào -> mảng rỗng."""
    sift = cv2.SIFT_create(nfeatures=n_features)
    keypoints, descriptors = sift.detectAndCompute(read_gray(path, width), None)
    if descriptors is None or not keypoints:
        return np.zeros((0, 2), np.float32), np.zeros((0, 128), np.float32)
    points = np.array([k.pt for k in keypoints], np.float32)
    return points, root_sift(descriptors)


def load_features(
    images: dict[str, tuple[str, Path]], cache: Path | None, width: int, n_features: int
) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    features: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    if cache is not None:
        cache.mkdir(parents=True, exist_ok=True)
    for i, (stem, (_, path)) in enumerate(sorted(images.items()), 1):
        cached = cache / f"{stem}_w{width}_n{n_features}.npz" if cache is not None else None
        if cached is not None and cached.exists():
            with np.load(cached) as data:
                features[stem] = (data["points"], data["descriptors"])
        else:
            features[stem] = extract_features(path, width, n_features)
            if cached is not None:
                np.savez_compressed(cached, points=features[stem][0], descriptors=features[stem][1])
        if i % 500 == 0:
            print(f"  đặc trưng: {i}/{len(images)}", flush=True)
    return features


def ratio_matches(query: np.ndarray, train: np.ndarray, ratio: float) -> list[tuple[int, int]]:
    if len(query) < 2 or len(train) < 2:
        return []
    pairs = cv2.BFMatcher(cv2.NORM_L2).knnMatch(query, train, k=2)
    return [(m.queryIdx, m.trainIdx) for m, n in (p for p in pairs if len(p) == 2) if m.distance < ratio * n.distance]


def geometric_inliers(
    query: tuple[np.ndarray, np.ndarray], train: tuple[np.ndarray, np.ndarray], ratio: float
) -> int:
    """Số cặp điểm khớp thoả ma trận cơ bản (cùng cảnh 3D, cho phép đổi góc nhìn)."""
    matches = ratio_matches(query[1], train[1], ratio)
    if len(matches) < 8:
        return 0
    a = query[0][[q for q, _ in matches]]
    b = train[0][[t for _, t in matches]]
    _, mask = cv2.findFundamentalMat(a, b, cv2.USAC_MAGSAC, 1.5, 0.999, 10000)
    return int(mask.sum()) if mask is not None else 0


def find_candidates(
    images: dict[str, tuple[str, Path]],
    groups: dict[str, str],
    features: dict[str, tuple[np.ndarray, np.ndarray]],
    top_k: int,
    ratio: float = 0.8,
) -> list[dict[str, Any]]:
    """Mọi cặp (ảnh val/test, ảnh train cùng nguồn) trong top-k phiếu, kèm số inliers."""
    rows: list[dict[str, Any]] = []
    sources = sorted({stem.split("__", 1)[0] for stem in images})
    for source in sources:
        train = [s for s, (sp, _) in sorted(images.items()) if sp == "train" and s.startswith(f"{source}__")]
        train = [s for s in train if len(features[s][1])]
        queries = [s for s, (sp, _) in sorted(images.items()) if sp in EVAL_SPLITS and s.startswith(f"{source}__")]
        if not train or not queries:
            continue
        matcher = cv2.FlannBasedMatcher({"algorithm": 1, "trees": 4}, {"checks": 64})
        matcher.add([features[s][1] for s in train])
        matcher.train()
        print(f"  {source}: {len(queries)} ảnh val/test, {len(train)} ảnh train", flush=True)
        for i, stem in enumerate(queries, 1):
            # Bỏ phiếu: mỗi descriptor qua ratio test bầu cho ảnh train chứa láng giềng gần nhất (imgIdx).
            votes = Counter()
            if len(features[stem][1]) >= 2:
                for pair in matcher.knnMatch(features[stem][1], k=2):
                    if len(pair) == 2 and pair[0].distance < ratio * pair[1].distance:
                        votes[pair[0].imgIdx] += 1
            for rank, (index, count) in enumerate(votes.most_common(top_k), 1):
                other = train[index]
                rows.append({
                    "split": images[stem][0], "source": source, "image": stem, "scene_group": groups.get(stem, ""),
                    "rank": rank, "votes": count, "inliers": geometric_inliers(features[stem], features[other], ratio),
                    "train_image": other, "train_group": groups.get(other, ""),
                })
            if i % 100 == 0:
                print(f"    {i}/{len(queries)}", flush=True)
    return rows


def summarize_groups(
    rows: list[dict[str, Any]], images: dict[str, tuple[str, Path]], groups: dict[str, str],
    boxes: dict[str, Counter],
) -> list[dict[str, Any]]:
    """Một dòng cho mỗi nhóm cảnh val/test: số ảnh, số bbox, lớp, và cặp (ảnh nhóm, ảnh train) mạnh nhất."""
    members: dict[tuple[str, str], list[str]] = defaultdict(list)
    for stem, (split, _) in images.items():
        if split in EVAL_SPLITS:
            members[(split, groups.get(stem, f"?:{stem}"))].append(stem)
    best: dict[tuple[str, str], dict[str, Any]] = {}
    for row in rows:
        key = (row["split"], row["scene_group"] or f"?:{row['image']}")
        if key not in best or (row["inliers"], row["votes"]) > (best[key]["inliers"], best[key]["votes"]):
            best[key] = row
    out = []
    for (split, group), stems in sorted(members.items()):
        classes: Counter = Counter()
        for stem in stems:
            classes.update(boxes.get(stem, Counter()))
        top = best.get((split, group), {})
        out.append({
            "split": split, "source": stems[0].split("__", 1)[0], "scene_group": group, "n_images": len(stems),
            "n_bbox": sum(classes.values()), "classes": " ".join(f"{c}x{n}" for c, n in sorted(classes.items())),
            "best_inliers": top.get("inliers", 0), "best_votes": top.get("votes", 0),
            "query_image": top.get("image", stems[0]), "train_image": top.get("train_image", ""),
            "train_group": top.get("train_group", ""), "sheet": "",
        })
    return out


def write_csv(path: Path, fields: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def _thumb(path: Path, height: int, title: str) -> np.ndarray:
    image = cv2.imdecode(np.fromfile(str(path), dtype=np.uint8), cv2.IMREAD_COLOR)
    image = cv2.resize(image, (round(image.shape[1] * height / image.shape[0]), height), interpolation=cv2.INTER_AREA)
    cv2.rectangle(image, (0, 0), (image.shape[1], 22), (0, 0, 0), -1)
    cv2.putText(image, title, (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
    return image


def write_sheets(
    group_rows: list[dict[str, Any]], candidates: list[dict[str, Any]], images: dict[str, tuple[str, Path]],
    out: Path, per_group: int = 3, height: int = 240,
) -> None:
    """Mỗi nhóm val/test một ảnh ghép: mỗi hàng = ảnh của nhóm | ảnh train khớp nhất của nó (tối đa `per_group`
    hàng, các cặp nhiều inliers nhất, ưu tiên ảnh train khác nhau). Ảnh dataset - lưu NGOÀI repo."""
    out.mkdir(parents=True, exist_ok=True)
    by_group: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in candidates:
        by_group[(row["split"], row["scene_group"])].append(row)
    for group_row in group_rows:
        pairs = sorted(by_group.get((group_row["split"], group_row["scene_group"]), []),
                       key=lambda r: (-r["inliers"], -r["votes"]))
        chosen, seen = [], set()
        for row in pairs:
            if row["train_image"] not in seen:
                chosen.append(row)
                seen.add(row["train_image"])
            if len(chosen) == per_group:
                break
        if not chosen:
            continue
        lines = []
        for row in chosen:
            left = _thumb(images[row["image"]][1], height, f"{row['split']} {row['image'].split('__', 1)[1]}")
            right = _thumb(images[row["train_image"]][1], height,
                           f"train {row['train_image'].split('__', 1)[1]}  inl={row['inliers']} v={row['votes']}")
            lines.append(np.hstack([left, np.full((height, 6, 3), 255, np.uint8), right]))
        width = max(line.shape[1] for line in lines)
        lines = [np.pad(line, ((0, 4), (0, width - line.shape[1]), (0, 0)), constant_values=255) for line in lines]
        name = re.sub(r"[^\w.-]+", "_", f"{group_row['split']}_{group_row['scene_group']}") + ".jpg"
        cv2.imencode(".jpg", np.vstack(lines), [cv2.IMWRITE_JPEG_QUALITY, 80])[1].tofile(str(out / name))
        group_row["sheet"] = name


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--processed", type=Path, default=DATASET_DIR / "processed")
    parser.add_argument("--sources", type=Path, default=DATASET_DIR / "sources.yaml")
    parser.add_argument("--classes", type=Path, default=DATASET_DIR / "classes.yaml")
    parser.add_argument("--out", type=Path, required=True, help="thư mục ghi candidates.csv, groups.csv")
    parser.add_argument("--cache", type=Path, help="thư mục cache đặc trưng SIFT (.npz) - nên để ngoài repo")
    parser.add_argument("--sheets", type=Path, help="thư mục ghi ảnh ghép để kiểm tra bằng mắt - để ngoài repo")
    parser.add_argument("--top-k", type=int, default=8, help="số ảnh train ứng viên cho mỗi ảnh val/test")
    parser.add_argument("--width", type=int, default=640, help="thu nhỏ ảnh về chiều rộng này trước khi trích SIFT")
    parser.add_argument("--features", type=int, default=600, help="số điểm SIFT tối đa mỗi ảnh")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    rs = load_remap_module()
    images = processed_images(args.processed)
    groups, boxes = scene_groups(rs, args.sources, args.classes)
    missing = sorted(stem for stem in images if stem not in groups)
    if missing:
        print(f"CẢNH BÁO: {len(missing)} ảnh trong processed/ không có trong collect() hiện tại, ví dụ {missing[:3]}")
    print(f"Trích đặc trưng {len(images)} ảnh...", flush=True)
    features = load_features(images, args.cache, args.width, args.features)
    print("So khớp val/test với train...", flush=True)
    candidates = find_candidates(images, groups, features, args.top_k)
    group_rows = summarize_groups(candidates, images, groups, boxes)
    write_csv(args.out / "candidates.csv", CANDIDATE_FIELDS, candidates)
    if args.sheets:
        write_sheets(group_rows, candidates, images, args.sheets)
    write_csv(args.out / "groups.csv", GROUP_FIELDS, group_rows)
    print(f"Đã ghi {len(candidates)} cặp ứng viên, {len(group_rows)} nhóm val/test vào {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
