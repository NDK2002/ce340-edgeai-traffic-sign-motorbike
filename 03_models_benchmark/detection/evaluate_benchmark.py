"""Evaluate one or more Ultralytics detection checkpoints and save comparable metrics.

Example:
    python 03_models_benchmark/detection/evaluate_benchmark.py \
        --weights 03_models_benchmark/runs/week4-yolov8n-160/weights/best.pt \
        --data 01_dataset/mock_assets/data_mock.yaml --imgsz 160
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any


BENCHMARK_DIR = Path(__file__).resolve().parents[1]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Benchmark detection models trên split validation.")
    parser.add_argument("--weights", nargs="+", required=True, help="Checkpoints .pt/.onnx/.keras hoặc SSD .tflite.")
    parser.add_argument("--data", type=Path, required=True, help="YOLO data.yaml.")
    parser.add_argument("--split", choices=("val", "test"), default="val")
    parser.add_argument(
        "--conf",
        type=float,
        default=None,
        help="Operating threshold. Mặc định chọn ngưỡng tối đa macro-F1 trên validation.",
    )
    parser.add_argument("--imgsz", type=int, choices=(160, 192, 320), default=320)
    parser.add_argument("--device", default=None, help="Ví dụ: 0 hoặc cpu; mặc định để Ultralytics tự chọn.")
    parser.add_argument("--batch", type=int, choices=(1,), default=1, help="Benchmark inference batch cố định 1.")
    parser.add_argument("--output", type=Path, default=BENCHMARK_DIR / "runs" / "benchmark")
    return parser.parse_args()


def artifact_name(weights: str) -> str:
    path = Path(weights).expanduser()
    if path.parent.name.lower() == "weights":
        return path.parent.parent.name
    if path.suffix.lower() == ".keras" and path.parent.name:
        return path.parent.name
    return path.stem


def main() -> None:
    args = parse_args()
    data_path = args.data.expanduser().resolve()
    if not data_path.is_file():
        raise SystemExit(f"Không tìm thấy data.yaml: {data_path}")
    if args.split == "test" and args.conf is None:
        raise SystemExit("Khi dùng --split test, truyền --conf đã chọn trên validation để tránh tune trên test.")
    if args.conf is not None and not 0.001 <= args.conf <= 1.0:
        raise SystemExit("--conf phải nằm trong khoảng [0.001, 1].")
    missing_weights = [weight for weight in args.weights if not Path(weight).expanduser().is_file()]
    if missing_weights:
        raise SystemExit("Không tìm thấy checkpoint: " + ", ".join(missing_weights))

    output_dir = args.output.expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, Any]] = []

    from inference_benchmark import evaluate_checkpoint
    for weights in args.weights:
        checkpoint = Path(weights).expanduser().resolve()
        row = evaluate_checkpoint(checkpoint, data_path, output_dir / artifact_name(weights),
                                  imgsz=args.imgsz, split=args.split, confidence=args.conf, device=args.device)
        rows.append(row)
        print(f"{checkpoint.name}: conf={row['confidence']:.6f}, P={row['precision']:.4f}, "
              f"R={row['recall']:.4f}, F1={row['f1']:.4f}, mAP50={row['map50']:.4f}, "
              f"mAP50:95={row['map50_95']:.4f}", flush=True)

    summary_json = output_dir / "benchmark_summary.json"
    summary_csv = output_dir / "benchmark_summary.csv"
    summary_json.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    columns = list(dict.fromkeys(key for row in rows for key in row))
    with summary_csv.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows({key: json.dumps(value, ensure_ascii=False) if isinstance(value, (dict, list)) else value
                          for key, value in row.items()} for row in rows)
    print(f"Đã lưu bảng benchmark: {summary_csv}")


if __name__ == "__main__":
    main()
