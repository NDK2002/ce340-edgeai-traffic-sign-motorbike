"""Audit the exact YOLO splits used for a real-model run before training."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

from mobilenetv2_ssd import _label_path, _split_images, load_data_config, read_yolo_annotation


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def audit_dataset(data: Path, *, allow_overlap: bool = False) -> dict:
    config, root, names = load_data_config(data)
    records, owners, overlaps, warnings = {}, {}, [], []
    for split in ("train", "val", "test"):
        if not config.get(split):
            raise ValueError(f"Missing required dataset split: {split}")
        images = _split_images(config[split], root)
        if not images:
            raise ValueError(f"Empty dataset split: {split}")
        counts = np.zeros(len(names), dtype=int)
        background = 0
        fingerprints = []
        for path in images:
            label = _label_path(path)
            if not label.is_file():
                raise ValueError(f"Missing annotation (backgrounds need an empty .txt): {label}")
            with Image.open(path) as image:
                image.load()
                # Also catch re-encoded exact pixels, rather than just duplicate filenames.
                pixels = image.convert("RGB")
                pixel_hash = hashlib.sha256(str(pixels.size).encode() + pixels.tobytes()).hexdigest()
            annotation = read_yolo_annotation(path, len(names))
            if len(annotation):
                counts += np.bincount(annotation[:, 0].astype(int), minlength=len(names))
            else:
                background += 1
            if pixel_hash in owners and owners[pixel_hash][0] != split:
                overlaps.append({"first_split": owners[pixel_hash][0], "second_split": split,
                                 "first_image": owners[pixel_hash][1], "second_image": str(path)})
            owners.setdefault(pixel_hash, (split, str(path)))
            fingerprints.append({"image": str(path), "pixels_sha256": pixel_hash,
                                 "image_sha256": sha256(path), "label_sha256": sha256(label)})
        absent = [names[i] for i in range(len(names)) if counts[i] == 0]
        if absent:
            warnings.append(f"{split}: classes with no ground truth: {', '.join(absent)}")
        records[split] = {"num_images": len(images), "num_objects": int(counts.sum()),
                          "background_images": background, "class_instances": counts.tolist(),
                          "missing_classes": absent, "files": fingerprints}
    report = {"data_yaml": str(data.resolve()), "class_names": names, "splits": records,
              "cross_split_duplicates": overlaps, "warnings": warnings,
              "group_split_verified": False,
              "group_split_note": "Pixel hashes catch exact duplicates; source/video group provenance is still required.",
              "smoke_only": bool(allow_overlap)}
    if overlaps and not allow_overlap:
        raise ValueError(f"Detected {len(overlaps)} duplicate image(s) across splits. Refusing real training.")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--allow-overlap", action="store_true", help="Only for mock smoke checks.")
    args = parser.parse_args()
    report = audit_dataset(args.data, allow_overlap=args.allow_overlap)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: {x: v for x, v in s.items() if x != "files"}
                      for k, s in report["splits"].items()}, ensure_ascii=False, indent=2))
    for warning in report["warnings"]:
        print("WARNING:", warning)


if __name__ == "__main__":
    main()
