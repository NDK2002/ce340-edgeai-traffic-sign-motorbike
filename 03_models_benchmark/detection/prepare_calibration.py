"""Choose representative calibration images from train only, with class coverage."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import random
import shutil

from dataset_audit import sha256
from mobilenetv2_ssd import _split_images, load_data_config, read_yolo_annotation


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--samples", type=int, default=150)
    args = parser.parse_args()
    if args.samples < 1 or args.output.exists():
        raise ValueError("Use samples >= 1 and a new output directory")
    config, root, names = load_data_config(args.data)
    images = _split_images(config["train"], root)
    random.Random(42).shuffle(images)
    groups = {i: [] for i in range(len(names))}
    for path in images:
        for cls in set(read_yolo_annotation(path, len(names))[:, 0].astype(int)):
            groups[cls].append(path)
    # Rare classes first, then uniform seeded sampling fills remaining slots, including backgrounds.
    selected = []
    for cls in sorted(groups, key=lambda c: len(groups[c])):
        if groups[cls] and len(selected) < args.samples:
            candidate = next((p for p in groups[cls] if p not in selected), None)
            if candidate is not None:
                selected.append(candidate)
    selected += [p for p in images if p not in selected][:max(0, args.samples - len(selected))]
    if not selected:
        raise ValueError("Train split is empty")
    args.output.mkdir(parents=True)
    rows, coverage = [], set()
    for index, path in enumerate(selected):
        copied = args.output / f"calib_{index:04d}{path.suffix.lower()}"
        shutil.copy2(path, copied)
        classes = sorted(set(read_yolo_annotation(path, len(names))[:, 0].astype(int).tolist()))
        coverage.update(classes)
        rows.append({"file": copied.name, "source_image": str(path), "sha256": sha256(copied), "classes": classes})
    (args.output / "calibration_manifest.json").write_text(json.dumps(
        {"source_data_yaml": str(args.data.resolve()), "source_split": "train", "seed": 42,
         "num_images": len(rows), "covered_classes": sorted(coverage), "images": rows}, indent=2), encoding="utf-8")
    print(f"Calibration: {len(rows)} train images, classes {sorted(coverage)}, output={args.output}")


if __name__ == "__main__":
    main()
