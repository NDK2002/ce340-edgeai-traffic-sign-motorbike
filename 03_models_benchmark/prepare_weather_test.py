"""Build reproducible synthetic T6 conditions from the held-out test split only."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys

import yaml

from dataset_audit import audit_dataset, sha256
from mobilenetv2_ssd import _label_path, _split_images, load_data_config


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--audit", type=Path, help="Existing dataset audit from this exact dataset")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(f"Choose a fresh weather directory: {args.output}")
    report = json.loads(args.audit.read_text(encoding="utf-8")) if args.audit else audit_dataset(args.data)
    if report["cross_split_duplicates"] or report["smoke_only"] or Path(report["data_yaml"]).resolve() != args.data.resolve():
        raise ValueError("Weather test requires a leakage-free real dataset audit from this data.yaml")
    config, root, names = load_data_config(args.data)
    sources = _split_images(config["test"], root)
    audited = {Path(row["image"]).resolve(): row for row in report["splits"]["test"]["files"]}
    if set(sources) != set(audited):
        raise ValueError("Audit and current test image list differ")
    for path in sources:
        if sha256(path) != audited[path]["image_sha256"] or sha256(_label_path(path)) != audited[path]["label_sha256"]:
            raise ValueError(f"Test image/label changed since audit: {path}")
    # augment_weather.py accepts one flat input directory; current dataset v2 follows this layout.
    if len({p.parent for p in sources}) != 1 or len({_label_path(p).parent for p in sources}) != 1:
        raise ValueError("Weather generation expects one flat test image/label directory")
    script = Path(__file__).resolve().parents[1] / "02_augmentation/augment_weather.py"
    for scenario in ("rain", "motion_blur", "occlusion", "night"):
        output = args.output.resolve() / scenario
        subprocess.run([sys.executable, str(script), "--images", str(sources[0].parent),
                        "--labels", str(_label_path(sources[0]).parent), "--out", str(output),
                        "--scenarios", scenario, "--copies", "1", "--seed", "42",
                        "--preview", "20", "--preview-dir", str(output / "preview")], check=True)
        provenance = []
        for source in sources:
            generated = output / "images" / f"{source.stem}__{scenario}0.jpg"
            if not generated.is_file():
                raise ValueError(f"Missing weather output: {generated}")
            provenance.append({"image": generated.name, "image_sha256": sha256(generated),
                               "label_sha256": sha256(_label_path(generated)),
                               "source": str(source), "source_sha256": sha256(source)})
        (output / "provenance.json").write_text(json.dumps(provenance, indent=2), encoding="utf-8")
        dataset = {"path": str(output), "test": "images", "nc": len(names), "names": names,
                   "source_split": "test", "source_data_yaml": str(args.data.resolve()),
                   "source_manifest": "provenance.json", "scenario": scenario, "seed": 42,
                   "synthetic_weather": True}
        (output / "data.yaml").write_text(yaml.safe_dump(dataset, sort_keys=False), encoding="utf-8")
        print(f"{scenario}: {len(provenance)} test images; provenance and preview saved to {output}", flush=True)


if __name__ == "__main__":
    main()
