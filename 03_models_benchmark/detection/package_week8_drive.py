"""Build two verified Drive deliveries without modifying tracked reports."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import random
import shutil
import zipfile

ROOT = Path.cwd()
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output', type=Path, default=Path('runs/drive_handoff_week8_20261209'))
args = parser.parse_args()
BASE = args.output.resolve()
ROI = BASE / 'ROI_MobileNetV2_11classes_v2'
YOLO = BASE / 'YOLOv8n_VRTSD_10classes_v3'
assert not BASE.exists(), 'Refusing to overwrite a previous handoff'
BASE.mkdir(parents=True)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def copy(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)


def round_robin(groups, count, rng, selected=None):
    selected = list(selected or [])
    used = set(selected)
    for group in groups:
        rng.shuffle(group)
    while len(selected) < count:
        before = len(selected)
        for group in groups:
            while group and group[-1] in used:
                group.pop()
            if group and len(selected) < count:
                value = group.pop(); selected.append(value); used.add(value)
        if len(selected) == before:
            raise ValueError('Not enough unique train calibration images')
    return selected


def calibration(folder, items):
    rows = []
    for source, rel, classes in items:
        dest = folder / 'calibration' / rel
        copy(source, dest)
        rows.append(dict(file=dest.relative_to(folder).as_posix(), split='train',
                         source_file=str(source.relative_to(ROOT)), class_ids=classes, sha256=digest(dest)))
    with (folder / 'calibration_manifest.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    assert len(rows) == 150


def finish(folder):
    lines = [digest(p) + '  ' + p.relative_to(folder).as_posix() for p in sorted(folder.rglob('*')) if p.is_file()]
    (folder / 'SHA256SUMS.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    archive = folder.with_suffix('.zip')
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as z:
        for p in sorted(folder.rglob('*')):
            if p.is_file():
                z.write(p, p.relative_to(folder))
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        for line in lines:
            expected, name = line.split('  ', 1)
            assert hashlib.sha256(z.read(name)).hexdigest() == expected
    result = dict(zip=str(archive), bytes=archive.stat().st_size, sha256=digest(archive), files=len(lines) + 1)
    print(json.dumps(result), flush=True)
    return result


rng = random.Random(42)
roi_run = ROOT / 'runs/roi_v2_a050_128'
ROI.mkdir()
for name in ('mobilenetv2_roi_cls.keras', 'roi_classifier_metrics.json', 'roi_classifier_report.md',
             'confusion_matrix_val.csv', 'confusion_matrix_test.csv', 'per_class_metrics_val.csv',
             'per_class_metrics_test.csv', 'training_history.csv'):
    copy(roi_run / name, ROI / name)
shutil.copytree(roi_run / 'saved_model', ROI / 'saved_model')
roi_dataset = ROOT / 'ce340_roi_cls_v2'
copy(roi_dataset / 'classes.txt', ROI / 'classes.txt')
with (roi_dataset / 'manifest.csv').open(encoding='utf-8-sig', newline='') as f:
    rows = [r for r in csv.DictReader(f) if r['split'] == 'train']
groups = [[r['file'] for r in rows if int(r['class_id']) == cid] for cid in range(11)]
selected = round_robin(groups, 150, rng)
row_by_file = {r['file']: r for r in rows}
calibration(ROI, [(roi_dataset / rel, Path(rel), row_by_file[rel]['class_id']) for rel in selected])
import tensorflow as tf
import numpy as np
serving = tf.saved_model.load(str(ROI / 'saved_model')).signatures['serving_default']
input_spec = serving.structured_input_signature[1]
assert list(input_spec.values())[0].shape.as_list() == [1, 128, 128, 3]
output = serving(**{next(iter(input_spec)): tf.zeros((1, 128, 128, 3))})
assert next(iter(output.values())).shape.as_list() == [1, 11]
(ROI / 'README_HANDOFF.md').write_text(
    '# Bàn giao ROI v2 — 10 biển + nền\n\n'
    'MobileNetV2 alpha=0,5, RGB NHWC float32 [1,128,128,3], chuẩn hóa [-1,1]; '
    'output xác suất [1,11], nền id=10, thứ tự classes.txt. SavedModel đã kiểm tra chạy suy luận.\n\n'
    'Test crop: Top-1 81,89%, Macro-F1 77,37%. Không phải độ chính xác toàn khung camera. '
    'FP32, chưa INT8/chạy bo. Dùng saved_model/ + calibration/ (150 crop từ train, lấy đều theo lớp) '
    'cho nhánh TF của quantize_real_model.py. Không dùng calibration của YOLO cho ROI.\n', encoding='utf-8')
roi_zip = finish(ROI)

YOLO.mkdir()
yolo_run = ROOT / 'runs/vr_tsd_v3_finetune_640'
for name in ('comparison_report.md', 'before_after_benchmark.csv', 'dataset_audit.json', 'status.json'):
    copy(yolo_run / name, YOLO / name)
copy(yolo_run / 'train/weights/best_map50.pt', YOLO / 'weights/best.pt')
copy(yolo_run / 'train/results.csv', YOLO / 'training/results.csv')
copy(yolo_run / 'train/args.yaml', YOLO / 'training/args.yaml')
for split in ('val', 'test'):
    source = yolo_run / 'vr_tsd_finetuned_v3' / split
    for name in ('benchmark_metrics.json', 'confusion_matrix.csv', 'confusion_matrix.png'):
        copy(source / name, YOLO / 'benchmark' / split / name)
import sys
sys.path.insert(0, str(ROOT / '03_models_benchmark/detection'))
from finetune_vr_tsd import EXPECTED_NAMES
(YOLO / 'classes.txt').write_text('\n'.join(EXPECTED_NAMES) + '\n', encoding='utf-8')
data = ROOT / '01_dataset/processed/dataset_v3_official'
class_images = [[] for _ in range(10)]
backgrounds = []
image_labels = {}
for image in sorted((data / 'images/train').glob('*')):
    ids = sorted({int(line.split()[0]) for line in (data / 'labels/train' / (image.stem + '.txt')).read_text().splitlines() if line.strip()})
    image_labels[image.name] = ids
    for cid in ids:
        class_images[cid].append(image.name)
    if not ids:
        backgrounds.append(image.name)
rng.shuffle(backgrounds)
selected = round_robin(class_images, 150, rng, selected=backgrounds[:15])
calibration(YOLO, [(data / 'images/train' / name, Path(name), ','.join(map(str, image_labels[name]))) for name in selected])
from ultralytics import YOLO as Detector
import torch
torch.set_num_threads(4)
model = Detector(str(YOLO / 'weights/best.pt'))
assert list(model.names.values()) == EXPECTED_NAMES
onnx_path = Path(model.export(format='onnx', imgsz=640, batch=1, dynamic=False, simplify=False,
                              opset=13, nms=False, device='cpu'))
import onnx
import onnxruntime as ort
onnx.checker.check_model(onnx.load(str(onnx_path)))
session = ort.InferenceSession(str(onnx_path), providers=['CPUExecutionProvider'])
assert session.get_inputs()[0].shape == [1, 3, 640, 640]
probe = np.zeros((1, 3, 640, 640), np.float32)
result = session.run(None, {session.get_inputs()[0].name: probe})
assert result[0].shape == (1, 14, 8400)
with torch.no_grad():
    native = model.model(torch.from_numpy(probe))[0].numpy()
assert np.allclose(result[0], native, rtol=1e-3, atol=1e-3), np.max(np.abs(result[0] - native))
(YOLO / 'README_HANDOFF.md').write_text(
    '# Bàn giao YOLOv8n VR-TSD fine-tune Dataset v3\n\n'
    'Đã train đủ 20 epoch, chọn epoch 17 theo validation mAP@0.5 cao nhất. '
    'weights/best.pt là bản được chọn, weights/best.onnx là FP32 batch=1 cố định.\n\n'
    'Input RGB NCHW [1,3,640,640], letterbox giữ tỷ lệ, chia 255. Output [1,14,8400] '
    '(4 tọa độ xywh theo pixel input + 10 class scores); cần decode, NMS và đổi tọa độ về ảnh gốc. '
    'ONNX đã kiểm tra checker/CPU runtime và đối chiếu đầu ra PyTorch trên một input smoke-test.\n\n'
    'Test mAP@0.5 73,69%, Precision macro 85,23%, Recall macro 59,60%, conf=0,531 chọn trên val. '
    'Calibration: 150 ảnh toàn cảnh chỉ từ train; dùng preprocessing giống suy luận, không dùng crop ROI.\n\n'
    'Chưa INT8, chưa đo RAM/FPS/tương thích ESP32-S3. Firmware ROI hiện tại không nhận trực tiếp '
    'đầu ra YOLO này; cần chuyển đổi runtime/decoder phù hợp. Chưa xác minh trùng dữ liệu pretrain '
    'bên ngoài; không coi benchmark là đánh giá độc lập.\n', encoding='utf-8')
yolo_zip = finish(YOLO)
(BASE / 'packages.json').write_text(json.dumps([roi_zip, yolo_zip], indent=2), encoding='utf-8')
print('BOTH HANDOFFS VERIFIED', flush=True)
