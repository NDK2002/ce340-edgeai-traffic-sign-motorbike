"""T6: compare the same SSD checkpoint before/after INT8 on clean/weather tests."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import shutil

from inference_benchmark import evaluate_checkpoint
from mobilenetv2_ssd import _label_path, _split_images, load_data_config


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fp32", type=Path, required=True, help="Original trained SSD .keras")
    parser.add_argument("--int8", type=Path, required=True, help="Sơn's SSD .tflite with full int8 I/O")
    parser.add_argument("--int8-metadata", type=Path, help="Defaults to the .json beside the INT8 model")
    parser.add_argument("--validation-metrics", type=Path, required=True, help="Frozen FP32 validation operating point")
    parser.add_argument("--data", type=Path, required=True, help="Dataset clean data.yaml")
    parser.add_argument("--weather", action="append", default=[], metavar="NAME=DATA_YAML")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    validation = json.loads(args.validation_metrics.read_text(encoding="utf-8"))
    from dataset_audit import sha256
    if args.fp32.suffix != ".keras" or args.int8.suffix != ".tflite":
        raise ValueError("Use the SSD .keras and its corresponding .tflite export")
    if validation["split"] != "val" or validation.get("weights_sha256") != sha256(args.fp32):
        raise ValueError("Validation metrics must come from exactly this FP32 checkpoint on validation")
    metadata = args.int8_metadata or args.int8.with_suffix(".json")
    quantization = json.loads(metadata.read_text(encoding="utf-8"))
    if quantization.get("source_model_sha256") != sha256(args.fp32) or quantization.get("quantized_sha256") != sha256(args.int8):
        raise ValueError("INT8 metadata must identify this exact FP32 checkpoint and this TFLite SHA-256")
    confidence, imgsz = float(validation["confidence"]), int(validation["imgsz"])
    cases = {"clean": args.data}
    clean_config, clean_root, clean_names = load_data_config(args.data)
    # Verify clean split disjointness before evaluating. Weather is allowed to derive from clean test only.
    from dataset_audit import audit_dataset
    audit_dataset(args.data)
    for item in args.weather:
        name, yaml_path = item.split("=", 1)
        if name in cases or not name.replace("_", "").isalnum():
            raise ValueError(f"Invalid/duplicate weather name: {name}")
        config, root, names = load_data_config(Path(yaml_path))
        if names != clean_names:
            raise ValueError("Weather class contract differs from clean data")
        paths = set(_split_images(config["test"], root))
        forbidden = set(_split_images(clean_config["train"], clean_root) + _split_images(clean_config["val"], clean_root))
        if paths & forbidden:
            raise ValueError("Weather YAML points to train/val images")
        manifest = config.get("source_manifest")
        if config.get("source_split") != "test" or not manifest:
            raise ValueError("Weather YAML needs source_split=test and source_manifest provenance JSON")
        manifest_path = Path(manifest)
        if not manifest_path.is_absolute():
            manifest_path = Path(yaml_path).resolve().parent / manifest_path
        provenance = json.loads(manifest_path.read_text(encoding="utf-8"))
        test_sources = {sha256(p) for p in _split_images(clean_config["test"], clean_root)}
        actual = {p.name: p for p in paths}
        if len(actual) != len(paths) or {row["image"] for row in provenance} != set(actual):
            raise ValueError("Weather provenance image list differs from test split")
        for row in provenance:
            if row["source_sha256"] not in test_sources or sha256(actual[row["image"]]) != row["image_sha256"]:
                raise ValueError("Weather input is not a verified derivative of clean test")
            if sha256(_label_path(actual[row["image"]])) != row["label_sha256"]:
                raise ValueError("Weather annotation differs from its provenance manifest")
        cases[name] = Path(yaml_path)
    rows = []
    for scenario, yaml_path in cases.items():
        scenario_rows = {}
        for variant, weights in (("fp32", args.fp32), ("int8", args.int8)):
            output = args.output / scenario / variant
            metric = evaluate_checkpoint(weights, yaml_path, output, imgsz=imgsz, split="test", confidence=confidence,
                                         require_int8=variant == "int8")
            if variant == "int8" and (metric["input_dtype"] != "int8" or any(d != "int8" for d in metric["output_dtypes"])):
                raise ValueError("TFLite input and all outputs must be int8")
            row = {"scenario": scenario, "variant": variant, "weights": str(weights), "confidence": confidence,
                   **{k: metric[k] for k in ("num_images", "precision", "recall", "f1", "map50", "map50_95", "latency_ms_host_pipeline")}}
            row.update(model_size_kb=weights.stat().st_size / 1024, map_05=100 * row["map50"],
                       quantized=variant == "int8", timing_source="host pipeline, not ESP32")
            row["map50_drop_int8_pp"] = 0.0 if variant == "fp32" else 100 * (scenario_rows["fp32"]["map50"] - row["map50"])
            scenario_rows[variant] = row
            rows.append(row)
            shutil.copy2(output / "confusion_matrix.png", args.output / f"confusion_matrix_{scenario}_{variant}.png")
    for row in rows:
        clean = next(x for x in rows if x["scenario"] == "clean" and x["variant"] == row["variant"])
        row["map50_drop_weather_pp"] = 100 * (clean["map50"] - row["map50"])
    target = args.output / "benchmark_comparison_report.csv"
    with target.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(target)
    if not args.weather:
        print("Weather comparison PENDING: supply --weather rain=path/to/data.yaml etc. No weather values fabricated.")


if __name__ == "__main__":
    main()
