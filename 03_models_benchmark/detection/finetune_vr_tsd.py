"""Benchmark public VR-TSD weights, fine-tune on official v3, then compare.

Run from repository root. Validation selects checkpoints and confidence; test
never controls training. External pretraining overlap remains unverified.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import time
import traceback

os.environ.setdefault("OMP_NUM_THREADS", "4")
os.environ.setdefault("MKL_NUM_THREADS", "4")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

SOURCE_TO_TARGET = {0: 0, 4: 1, 5: 2, 6: 3, 11: 6, 12: 7, 13: 8, 31: 9, 35: 5}
EXPECTED_NAMES = ["cam_di_nguoc_chieu", "cam_re_trai", "cam_re_phai", "cam_quay_dau",
                  "cam_xe_mo_to", "vong_xuyen", "toc_do_40", "toc_do_50", "toc_do_60", "di_cham"]


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def select_best_epoch(history):
    """Select by validation only; ties prefer mAP50-95, then earlier epochs."""
    if not history:
        raise ValueError("No completed validation epochs")
    return max(history, key=lambda r: (float(r["metrics/mAP50(B)"]),
                                      float(r["metrics/mAP50-95(B)"]), -int(r["epoch"])))


def audit_dataset(root):
    import yaml
    config = yaml.safe_load((root / "data.yaml").read_text(encoding="utf-8"))
    assert list(config["names"].values()) == EXPECTED_NAMES and config["nc"] == 10
    counts, boxes, fingerprints = {}, {}, {}
    for split, expected in (("train", 2293), ("val", 655), ("test", 327)):
        images = sorted((root / "images" / split).glob("*"))
        assert len(images) == expected, (split, len(images))
        counts[split] = len(images)
        boxes[split] = [0] * 10
        for image in images:
            label = root / "labels" / split / (image.stem + ".txt")
            assert label.is_file(), label
            for line in label.read_text().splitlines():
                values = list(map(float, line.split()))
                assert len(values) == 5 and values[0].is_integer() and 0 <= values[0] < 10
                assert all(0 <= v <= 1 for v in values[1:])
                boxes[split][int(values[0])] += 1
            if split != "train":
                for path in (image, label):
                    fingerprints[path.relative_to(root).as_posix()] = sha(path)
    assert sum(sum(v) for v in boxes.values()) == 4177
    return dict(image_counts=counts, box_counts=boxes, val_test_sha256=fingerprints)


def make_target_model(source):
    """Preserve each supported class row, instead of assuming matching IDs."""
    import copy
    import torch
    from ultralytics import YOLO
    from ultralytics.nn.tasks import DetectionModel
    cfg = copy.deepcopy(source.model.yaml)
    target = YOLO("yolov8n.yaml", task="detect")
    target.model = DetectionModel(cfg, nc=10, ch=3, verbose=False)
    target.model.load(source.model, verbose=True)
    old_head, new_head = source.model.model[-1], target.model.model[-1]
    with torch.no_grad():
        for old, new in zip(old_head.cv3, new_head.cv3):
            for old_id, new_id in SOURCE_TO_TARGET.items():
                assert old[-1].weight[old_id].shape == new[-1].weight[new_id].shape
                new[-1].weight[new_id].copy_(old[-1].weight[old_id])
                new[-1].bias[new_id].copy_(old[-1].bias[old_id])
                assert torch.equal(new[-1].weight[new_id], old[-1].weight[old_id])
    target.model.names = dict(enumerate(EXPECTED_NAMES))
    target.model.yaml["nc"] = 10
    target.model.eval()
    with torch.no_grad():
        probe = target.model(torch.zeros(1, 3, 64, 64))
    assert probe[0].shape[1] == 14, probe[0].shape
    # Register an object checkpoint through the public API. Without this,
    # YOLO.train() rebuilds from the YAML and discards manually set weights.
    target.load(target.model)
    assert target.ckpt and target.ckpt["model"] is target.model
    return target


def evaluate(model, root, out, *, variant, split, imgsz, state, save_state,
             confidence=None, mapping=None):
    import cv2
    import numpy as np
    from detection_metrics import calculate_metrics, save_metrics
    from mobilenetv2_ssd import read_yolo_annotation
    summary = out / "benchmark_metrics.json"
    if summary.is_file():
        return json.loads(summary.read_text(encoding="utf-8"))
    out.mkdir(parents=True, exist_ok=True)
    images = sorted((root / "images" / split).glob("*"))
    predictions, truth, times = [], [], []
    kwargs = dict(imgsz=imgsz, batch=1, rect=False, conf=.001, iou=.7,
                  max_det=300, device="cpu", verbose=False)
    model.predict(np.zeros((imgsz, imgsz, 3), np.uint8), **kwargs)
    with (out / "predictions.jsonl").open("w", encoding="utf-8") as stream:
        for index, path in enumerate(images, 1):
            start = time.perf_counter()
            image = cv2.imdecode(np.frombuffer(path.read_bytes(), np.uint8), cv2.IMREAD_COLOR)
            if image is None:
                raise ValueError(f"Unreadable image: {path}")
            result = model.predict(image, **kwargs)[0]
            pred = []
            for cls, score, box in zip(result.boxes.cls.tolist(), result.boxes.conf.tolist(),
                                       result.boxes.xyxyn.tolist()):
                cid = int(cls)
                if mapping is not None:
                    if cid not in mapping:
                        continue
                    cid = mapping[cid]
                pred.append((cid, float(score), box))
            times.append(time.perf_counter() - start)
            predictions.append(pred)
            truth.append(read_yolo_annotation(path, 10))
            stream.write(json.dumps(dict(image=path.name, predictions=pred)) + "\n")
            if index % 50 == 0 or index == len(images):
                state["progress"] = dict(variant=variant, split=split, images=index, total=len(images))
                save_state()
                print(f"{variant}/{split}: {index}/{len(images)}", flush=True)
    metrics, confusion = calculate_metrics(truth, predictions, EXPECTED_NAMES, confidence)
    common = set(SOURCE_TO_TARGET.values())
    shared_truth = [a[np.isin(a[:, 0], list(common))] for a in truth]
    shared_pred = [[p for p in image if p[0] in common] for image in predictions]
    shared, _ = calculate_metrics(shared_truth, shared_pred, EXPECTED_NAMES, metrics["confidence"])
    fixed, _ = calculate_metrics(truth, predictions, EXPECTED_NAMES, .25)
    metrics.update(model=variant, split=split, imgsz=imgsz, images=len(images),
                   shared_9_map50=shared["map50"], shared_9_map50_95=shared["map50_95"],
                   fixed_025={key: fixed[key] for key in ("precision", "recall", "f1")},
                   latency_ms_host_pipeline=float(np.mean(times) * 1000),
                   timing_note="CPU batch=1 including image load/pre/postprocess; NOT ESP32 FPS",
                   confidence_source="validation_max_macro_f1" if split == "val" else "frozen_from_validation",
                   nms_iou=.7, score_floor=.001, max_det=300, rect=False,
                   external_pretraining_overlap_verified=False)
    return save_metrics(metrics, confusion, EXPECTED_NAMES, out)


def write_comparison(out, state):
    rows = []
    for variant, splits in state.get("benchmarks", {}).items():
        for split, result in splits.items():
            rows.append(dict(model=variant, split=split, imgsz=result["imgsz"],
                             **{key: result[key] for key in ("map50", "map50_95", "precision", "recall", "f1",
                                                            "confidence", "shared_9_map50", "latency_ms_host_pipeline")}))
    if rows:
        with (out / "before_after_benchmark.csv").open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    lines = ["# Fine-tune YOLOv8n VR-TSD và so sánh hướng triển khai", "",
             f"Trạng thái: `{state['state']}`. Dataset v3 chính thức: 10 lớp, 2293/655/327 ảnh train/val/test.", "",
             f"Checkpoint bàn giao: epoch **{state.get('selected_epoch', 'chưa chọn')}**, "
             f"`{state.get('selected_checkpoint', 'chưa chọn')}`. "
             f"Số epoch yêu cầu: {state.get('epochs', 20)}, patience={state.get('patience', 0)} (0 là tắt dừng sớm).", "",
             "## Benchmark trước/sau cùng quy trình", "",
             "Cùng kích thước ảnh, rect=False, NMS IoU=0,7, score floor=0,001, batch=1; "
             "AP nội suy 101 điểm theo metric chung của repo. P/R/F1 là macro trên lớp có nhãn. "
             "Confidence chọn bằng Macro-F1 trên val rồi đóng băng khi chạy test. "
             "Checkpoint bàn giao chọn theo validation mAP@0.5 cao nhất trong toàn bộ các epoch; "
             "nếu bằng điểm, ưu tiên mAP50–95 rồi epoch sớm hơn. best.pt mặc định của Ultralytics "
             "vẫn giữ riêng theo mAP50–95, không dùng test để chọn.", "",
             "| Model | Split | mAP50 toàn 10 lớp | mAP50 9 lớp chung | P | R | F1 | Conf |",
             "|---|---|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        lines.append(f"| {r['model']} | {r['split']} | {r['map50']:.2%} | {r['shared_9_map50']:.2%} | "
                     f"{r['precision']:.2%} | {r['recall']:.2%} | {r['f1']:.2%} | {r['confidence']:.3f} |")
    lines += ["", "Bản gốc không có lớp cấm xe mô tô: AP lớp này tính bằng 0 khi đánh giá đủ 10 lớp. "
              "Chưa xác minh trùng lặp dữ liệu pretrain bên ngoài; không gọi đây là benchmark độc lập. "
              "Test đã được nhóm quan sát trước đây, không dùng để chọn model/ngưỡng.", "",
              "## So sánh các hướng", "",
              "| Hướng | Tự tìm vị trí biển | Nhận diện | Bằng chứng và giới hạn |",
              "|---|---|---|---|",
              "| YOLOv8n VR-TSD → fine-tune | Có, bbox toàn ảnh | Trực tiếp, không bắt buộc ROI | "
              "Benchmark v3 ở trên; chưa đo tương thích/RAM/FPS ESP32-S3 |",
              "| YOLOv5u-nano 320ft cũ | Có | Trực tiếp | Test mAP50 34,90% trên Dataset v2 12 lớp; "
              "khác dữ liệu/quy trình nên không xếp hạng trực tiếp với bảng v3 |",
              "| ESPDet-Pico → ROI | Detector tìm bbox rồi crop | ROI phân loại crop | "
              "Detector cũ test AP50 18,71%, recall 31,21% trên dữ liệu cũ; "
              "chưa benchmark toàn pipeline hoặc chạy bo; điểm ROI không đại diện pipeline này |",
              "| ROI MobileNetV2 α=0,5 128 v2 | Không, cần crop vùng kiểm soát | 10 biển + nền | "
              "Test Top-1 81,89%, Macro-F1 77,37% trên 602 crop; chưa đo bo/INT8 |",
              "| Proposal màu → ROI | Thử nghiệm | ROI phân loại crop | "
              "Proposal recall IoU≥0,5 chỉ 6,69% trên validation cũ; chưa đạt cho tự định vị |",
              "| SSD035 INT8 | Có bbox về mặt kiến trúc | Trực tiếp | "
              "Bo thật khoảng 1,3 FPS, arena 657 KB PSRAM; soak30m ổn định, chưa đạt ≥5 FPS |", "",
              "Không so trực tiếp Top-1 crop với mAP detector. Nén INT8/fine-tune không tự bảo đảm "
              "tốc độ trên ESP32-S3. Giữ nhánh bàn giao ROI cho Sơn/Duy; chỉ đổi luồng demo "
              "khi có kiểm chứng detector và toàn pipeline trên bo.", "",
              "Weights/dataset/ZIP lưu local/Drive, không commit Git."]
    (out / "comparison_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--dataset", type=Path, default=Path("01_dataset/processed/dataset_v3_official"))
    p.add_argument("--weights", type=Path, default=Path("runs/pretrained_sign_models/vr_tsd.pt"))
    p.add_argument("--output", type=Path, default=Path("runs/vr_tsd_v3_finetune_640"))
    p.add_argument("--imgsz", type=int, choices=(320, 640), default=640)
    p.add_argument("--epochs", type=int, default=20)
    p.add_argument("--batch", type=int, default=4)
    p.add_argument("--patience", type=int, default=0, help="0 disables early stopping")
    p.add_argument("--resume", action="store_true")
    args = p.parse_args()
    root, out = args.dataset.resolve(), args.output.resolve()
    if out.exists() and any(out.iterdir()) and not args.resume:
        raise FileExistsError(f"Use --resume or a fresh output directory: {out}")
    out.mkdir(parents=True, exist_ok=True)
    state_path = out / "status.json"
    state = json.loads(state_path.read_text(encoding="utf-8")) if args.resume and state_path.exists() else {}
    if state:
        expected = dict(source_sha256=sha(args.weights), dataset=str(root), imgsz=args.imgsz,
                        epochs=args.epochs, batch=args.batch)
        changed = [key for key, value in expected.items() if state.get(key) != value]
        if changed:
            raise ValueError(f"Resume configuration differs for {changed}; use a new output folder")
    state.update(state="auditing_dataset", source_weights=str(args.weights.resolve()),
                 source_sha256=sha(args.weights), dataset=str(root), imgsz=args.imgsz,
                 epochs=args.epochs, batch=args.batch, patience=args.patience,
                 selection_metric="maximum validation mAP50; tie: mAP50-95 then earliest epoch",
                 device="cpu", source_to_target=SOURCE_TO_TARGET,
                 external_pretraining_overlap_verified=False, test_used_for_selection=False)
    state.pop("error", None)
    def save_state():
        write_json(state_path, state)
    save_state()
    try:
        import cv2
        import torch
        import yaml
        from ultralytics import YOLO
        from safe_pretrained_yolo import load_public_yolo
        torch.set_num_threads(4); cv2.setNumThreads(1)
        torch.manual_seed(42)
        audit = audit_dataset(root)
        audit_path = out / "dataset_audit.json"
        if audit_path.exists():
            assert json.loads(audit_path.read_text())["val_test_sha256"] == audit["val_test_sha256"]
        write_json(audit_path, audit)
        data_path = out / "data.yaml"
        data_path.write_text(yaml.safe_dump(dict(path=str(root), train="images/train", val="images/val",
                                                test="images/test", nc=10, names=dict(enumerate(EXPECTED_NAMES))),
                                            allow_unicode=True, sort_keys=False), encoding="utf-8")
        source = load_public_yolo(args.weights)
        assert source.names[11] == "127-toc-do-toi-da-40" and len(source.names) == 40
        state.setdefault("benchmarks", {})
        for variant, model, mapping in (("vr_tsd_original", source, SOURCE_TO_TARGET),):
            state["state"] = "benchmark_before_finetune"; save_state()
            state["benchmarks"].setdefault(variant, {})
            val = evaluate(model, root, out / variant / "val", variant=variant, split="val",
                           imgsz=args.imgsz, state=state, save_state=save_state, mapping=mapping)
            state["benchmarks"][variant]["val"] = val; save_state(); write_comparison(out, state)
            test = evaluate(model, root, out / variant / "test", variant=variant, split="test",
                            imgsz=args.imgsz, state=state, save_state=save_state,
                            mapping=mapping, confidence=val["confidence"])
            state["benchmarks"][variant]["test"] = test; save_state(); write_comparison(out, state)
        state["state"] = "fine_tuning"; state.pop("progress", None); save_state(); write_comparison(out, state)
        train_dir = out / "train"
        last = train_dir / "weights/last.pt"
        elapsed_before_resume = float(state.get("elapsed_training_seconds", 0)) if args.resume else 0.
        def record_epoch(trainer):
            state["epoch"] = min(int(trainer.epoch) + 1, args.epochs)
            state["training_validation_metrics"] = {k: float(v) for k, v in trainer.metrics.items()}
            state["elapsed_training_seconds"] = elapsed_before_resume + float(time.time() - trainer.train_time_start)
            state["effective_patience"] = trainer.args.patience
            save_state()
        if args.resume and last.is_file() and not state.get("training_complete"):
            model = YOLO(str(last))
            model.add_callback("on_fit_epoch_end", record_epoch)
            model.train(resume=True, device="cpu", patience=args.patience)
        elif not state.get("training_complete"):
            # predict() may fuse Conv/BN in-place. Reload unfused pretrained
            # weights before transferring into a trainable Conv+BN backbone.
            training_source = load_public_yolo(args.weights)
            model = make_target_model(training_source)
            def verify_transfer(trainer):
                for old, new in zip(training_source.model.model[-1].cv3, trainer.model.model[-1].cv3):
                    for old_id, new_id in SOURCE_TO_TARGET.items():
                        assert torch.equal(old[-1].weight[old_id].cpu(), new[-1].weight[new_id].cpu())
                state["pretrained_class_transfer_verified"] = True
                save_state()
            model.add_callback("on_train_start", verify_transfer)
            model.add_callback("on_fit_epoch_end", record_epoch)
            model.train(data=str(data_path), imgsz=args.imgsz, epochs=args.epochs, batch=args.batch,
                        device="cpu", workers=0, project=str(out), name="train", exist_ok=False,
                        seed=42, deterministic=True, optimizer="AdamW", lr0=.0001, lrf=.05,
                        warmup_epochs=1, patience=args.patience, cos_lr=True, mosaic=.1, close_mosaic=3,
                        mixup=0., copy_paste=0., scale=.25, translate=.1, degrees=2.,
                        fliplr=0., flipud=0., erasing=0., cache=False, amp=False,
                        save=True, save_period=1, plots=True)
        state["training_complete"] = True
        with (train_dir / "results.csv").open(encoding="utf-8-sig", newline="") as f:
            history = list(csv.DictReader(f))
        assert len(history) >= args.epochs, "Full requested epochs must finish before checkpoint selection"
        selected = select_best_epoch(history)
        selected_epoch = int(selected["epoch"])
        selected_source = train_dir / "weights" / f"epoch{selected_epoch - 1}.pt"
        assert selected_source.is_file(), selected_source
        best = train_dir / "weights/best_map50.pt"
        shutil.copy2(selected_source, best)
        state["selected_epoch"] = selected_epoch
        state["selected_native_validation_map50"] = float(selected["metrics/mAP50(B)"])
        state["selected_source_checkpoint"] = str(selected_source)
        state["selected_checkpoint"] = str(best); state["state"] = "benchmark_after_finetune"; save_state()
        candidate = YOLO(str(best))
        assert list(candidate.names.values()) == EXPECTED_NAMES
        variant = "vr_tsd_finetuned_v3"
        state["benchmarks"].setdefault(variant, {})
        val = evaluate(candidate, root, out / variant / "val", variant=variant, split="val",
                       imgsz=args.imgsz, state=state, save_state=save_state)
        state["benchmarks"][variant]["val"] = val; save_state()
        test = evaluate(candidate, root, out / variant / "test", variant=variant, split="test",
                        imgsz=args.imgsz, state=state, save_state=save_state, confidence=val["confidence"])
        state["benchmarks"][variant]["test"] = test
        assert audit_dataset(root)["val_test_sha256"] == audit["val_test_sha256"]
        state["state"] = "complete"; state.pop("progress", None); save_state(); write_comparison(out, state)
        print("COMPLETE", flush=True)
    except Exception:
        state["state"] = "failed"; state["error"] = traceback.format_exc(); save_state()
        raise


if __name__ == "__main__":
    main()
