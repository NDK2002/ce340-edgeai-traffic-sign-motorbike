"""T5 entry point: audit, train, validate, export batch one, and package evidence."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys

from dataset_audit import audit_dataset
from export_handoff import package_handoff
from inference_benchmark import evaluate_checkpoint

SCRIPT_DIR = Path(__file__).resolve().parent


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--model", choices=("yolov8n", "yolov5-tiny", "mobilenetv2-ssd"), default="mobilenetv2-ssd")
    parser.add_argument("--imgsz", type=int, choices=(160, 192, 320), default=160)
    parser.add_argument("--epochs", type=int, help="Defaults to 30 for SSD, 50 for YOLO")
    parser.add_argument("--batch", type=int, default=16)
    parser.add_argument("--alpha", type=float, choices=(0.35, 0.5, 0.75, 1.), default=0.35)
    parser.add_argument("--device", default=None)
    parser.add_argument("--project", type=Path, required=True, help="Run parent, preferably on mounted Drive for Colab")
    parser.add_argument("--name", required=True)
    parser.add_argument("--weights", type=Path, help="Warm start a new run from this checkpoint")
    parser.add_argument("--allow-mock", action="store_true", help="Permit overlapping splits for code smoke checks only")
    args = parser.parse_args()
    run = args.project.resolve() / args.name
    if run.exists():
        raise FileExistsError(f"Choose a fresh run name: {run}")
    audit = audit_dataset(args.data, allow_overlap=args.allow_mock)
    run.mkdir(parents=True)
    audit_path = run / "dataset_audit.json"
    audit_path.write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    epochs = args.epochs or (30 if args.model == "mobilenetv2-ssd" else 50)
    train = run / "train"
    command = [sys.executable, "-u", str(SCRIPT_DIR / "train_baseline.py"),
               "--model", args.model, "--data", str(args.data.resolve()), "--imgsz", str(args.imgsz),
               "--epochs", str(epochs), "--batch", str(args.batch), "--alpha", str(args.alpha),
               "--seed", "42", "--save-period", "5", "--project", str(run), "--name", "train"]
    if args.device:
        command.extend(["--device", args.device])
    if args.weights:
        command.extend(["--weights", str(args.weights.resolve())])
    subprocess.run(command, check=True)
    keras = args.model == "mobilenetv2-ssd"
    weights = train / "mobilenetv2_ssd.keras" if keras else train / "weights/best.pt"
    metrics = evaluate_checkpoint(weights, args.data, run / "validation", imgsz=args.imgsz, device=args.device)
    evidence = [audit_path, run / "validation/benchmark_metrics.json", run / "validation/confusion_matrix.png"]
    evidence += [train / "training_log.json", train / "train_log.csv"] if keras else [train / "ce340_run_config.json", train / "results.csv"]
    archive = package_handoff(weights, run / "handoff_batch1", args.imgsz, evidence)
    status = {"smoke_only": args.allow_mock, "checkpoint": str(weights), "handoff_zip": str(archive),
              "validation_map50": metrics["map50"], "target_map50": 0.75,
              "target_met": metrics["map50"] >= .75 and not args.allow_mock,
              "evaluated_class_count": len(audit["class_names"]) - len(metrics["missing_classes"]),
              "missing_validation_classes": metrics["missing_classes"],
              "tflm_device_verified": False,
              "t6_status": "pending corresponding INT8 checkpoint and independent test_weather inputs"}
    (run / "handoff_status.json").write_text(json.dumps(status, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(status, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
