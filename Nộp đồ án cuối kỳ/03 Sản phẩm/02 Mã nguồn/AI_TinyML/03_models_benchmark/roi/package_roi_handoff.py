"""Select by validation Macro-F1 and package ROI weights plus train-only calibration."""
import argparse
import csv
import hashlib
import json
import random
import shutil
import zipfile
from pathlib import Path

import tensorflow as tf

from train_roi_classifier import export_fixed_batch_saved_model, write_report


def evaluation_fingerprint(dataset):
    """Verify exact held-out labels and image bytes before comparing candidates."""
    dataset=dataset.resolve()
    with (dataset/'manifest.csv').open(newline='',encoding='utf-8-sig') as f:
        rows=[r for r in csv.DictReader(f) if r['split'] in ('val','test')]
    digest=hashlib.sha256()
    for row in sorted(rows,key=lambda r:r['file']):
        digest.update(json.dumps([row['file'],row['split'],int(row['class_id'])]).encode('utf-8'))
        digest.update(hashlib.sha256((dataset/row['file']).read_bytes()).digest())
    return digest.hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--candidates', type=Path, nargs='+', required=True)
    p.add_argument('--dataset', type=Path, default=Path('ce340_roi_cls_v2'))
    p.add_argument('--output', type=Path, default=Path('runs/week7_roi_optimized_handoff'))
    p.add_argument('--candidate', action='store_true', help='Experimental bundle; do not overwrite reference reports')
    p.add_argument('--evidence', type=Path, nargs='*', default=[])
    args = p.parse_args()
    candidates = [(folder,json.loads((folder/'roi_classifier_metrics.json').read_text(encoding='utf-8')))
                  for folder in args.candidates]
    reference_classes=candidates[0][1]['class_names']
    fingerprints={}
    for _,candidate in candidates:
        if candidate['class_names']!=reference_classes:
            raise ValueError('Cannot compare candidates with different class mappings')
        dataset_path=Path(candidate.get('dataset',args.dataset)).resolve()
        if dataset_path not in fingerprints:
            fingerprints[dataset_path]=evaluation_fingerprint(dataset_path)
    if len(set(fingerprints.values()))!=1:
        raise ValueError('Validation/test labels or image bytes differ between candidates')
    calibration_classes=(args.dataset/'classes.txt').read_text(encoding='utf-8-sig').splitlines()
    if calibration_classes!=reference_classes:
        raise ValueError('Calibration dataset class mapping differs from model')
    selected, config = max(candidates, key=lambda item: item[1]['metrics']['val']['macro_f1_supported_classes'])
    counts = config['dataset_counts']
    missing_note = ' '.join(
        [f'ID {cid} ({name}) không có ảnh train;' for cid, name in enumerate(reference_classes)
         if not counts['train'].get(name, 0)] +
        [f'ID {cid} ({name}) không có val/test;' for cid, name in enumerate(reference_classes)
         if counts['train'].get(name, 0) and not counts['val'].get(name, 0) and not counts['test'].get(name, 0)]
    ) or 'Mọi lớp đều có ảnh ở train/val/test.'
    out = args.output.resolve()
    if out.exists(): raise FileExistsError(f'Refusing to overwrite handoff: {out}')
    out.mkdir(parents=True)
    comparisons = []
    labels = {
        'roi_classifier_a050_128': 'Bản gốc',
        'roi_classifier_a050_128_deep': 'Fine-tune sâu',
        'roi_classifier_a050_128_generalize': 'Thử tăng ảnh xám',
        'roi_classifier_context_balanced': 'Ghép nền và cân bằng loss',
        'roi_classifier_context_fresh': 'ImageNet mới và ghép nền',
        'roi_classifier_speed_background': 'Thử tăng trọng số tốc độ và nền',
        'roi_classifier_speed_curriculum': 'Thêm chữ số tốc độ tổng hợp',
    }
    for folder,c in candidates:
        comparisons.append(dict(label=labels.get(folder.name,folder.name),run=folder.as_posix(),
                                alpha=c['alpha'],image_size=c['image_size'],
                                top1_accuracy=c['metrics']['val']['top1_accuracy'],
                                macro_f1=c['metrics']['val']['macro_f1_supported_classes'],
                                test_top1_accuracy=c['metrics']['test']['top1_accuracy'],
                                test_macro_f1=c['metrics']['test']['macro_f1_supported_classes'],
                                settings={key:c.get(key) for key in ('warm_start','fine_tune_layers','fine_tune_lr',
                                                                   'class_weight_power','camera_augmentation',
                                                                   'grayscale_probability','class_weight_multipliers','dataset')}))
    config['candidate_comparison'] = comparisons
    config['selected_run'] = selected.as_posix()
    config['deployment_status'] = 'experimental_candidate_not_promoted' if args.candidate else 'FP32_handoff_board_validation_pending'
    config['evaluation_split_sha256'] = next(iter(fingerprints.values()))
    config['test_protocol_note'] = 'Test đã được quan sát ở các lần thử trước; đây là benchmark tái sử dụng, không phải holdout mới. Cần tập camera/độc lập mới để xác nhận.'
    notes = [f"Bản được chọn: {selected.name}; fine-tune {config.get('fine_tune_layers', 30)} layer cuối, "
             f"learning rate {config.get('fine_tune_lr', 1e-5):g}, "
             f"class-weight power {config.get('class_weight_power', 0.5):g}; giữ BatchNormalization ở inference."]
    training_dataset = Path(config.get('dataset', args.dataset))
    aug_summary = training_dataset/'augmentation_summary.json'
    if aug_summary.is_file():
        augmentation = json.loads(aug_summary.read_text(encoding='utf-8'))
        config['augmentation_summary'] = augmentation
        notes.append(f"Có {augmentation['augmented_rows']} ảnh tăng cường/tổng hợp thêm chỉ từ train; "
                     f"{augmentation['unchanged_val_test_images']} ảnh val/test được giữ nguyên. "
                     "Ảnh tăng cường không phải quan sát độc lập hoặc ảnh OV3660 mới.")
    notes.append("Các run warm-start giữ checkpoint đầu vào nếu không vượt Macro-F1 validation; "
                 "những dòng điểm bằng nhau có thể là cùng checkpoint được giữ lại, không phải kết quả train độc lập.")
    config['optimization_notes'] = ' '.join(notes)
    (out/'roi_classifier_metrics.json').write_text(json.dumps(config,indent=2,ensure_ascii=False),encoding='utf-8')
    (out/'README_HANDOFF.md').write_text(
        ('# Ứng viên ROI - cần review đánh đổi confidence, chưa thay bản tham chiếu\n\n' if args.candidate else '# Bàn giao ROI Classifier tối ưu - T8\n\n') +
        'Model FP32, chưa lượng tử hóa INT8. Input RGB float32 [-1,1], NHWC [1,128,128,3]; '
        f'output xác suất [1,{len(reference_classes)}], thứ tự trong classes.txt, ID {len(reference_classes)-1} là nền. '
        + missing_note + '\n\n'
        'Dùng saved_model/ cho nhánh tf của quantize_real_model.py để tránh khác biệt Keras 3/tf-keras. '
        'Calibration gồm 150 crop chỉ từ train, lấy theo lớp; không dùng calibration toàn cảnh của SSD.\n\n'
        'Ví dụ từ repo (thay HANDOFF bằng đường dẫn thư mục đã giải nén):\n\n'
        '```sh\npython 04_tinyml_optimization/quantize_real_model.py --branch tf '
        '--model HANDOFF/saved_model --calib-dir HANDOFF/calibration --imgsz 128 --max-calib 150 '
        '--output-tflite runs/roi_int8/traffic_sign_model_int8.tflite '
        '--output-header runs/roi_int8/traffic_sign_model_int8.h\n```\n\n'
        'Cần đánh giá lại Accuracy/Macro-F1 sau INT8 và đo TFLM/ESP32 thật. '
        'Không thay model đang dùng trên bo bằng bản mới khi chưa đối chiếu này. '
        'Điểm báo cáo là trên crop, chưa chứng minh nhận diện toàn khung camera. '
        'Bản tìm vùng bằng màu chỉ là thử nghiệm và recall thấp; xem tài liệu localization kèm theo.\n',
        encoding='utf-8')
    per_class = {}
    for split in ('val','test'):
        for prefix in ('confusion_matrix','per_class_metrics'):
            shutil.copy2(selected/f'{prefix}_{split}.csv', out/f'{prefix}_{split}.csv')
        with (out/f'per_class_metrics_{split}.csv').open(newline='',encoding='utf-8-sig') as f:
            per_class[split] = list(csv.DictReader(f))
        for row in per_class[split]: row['support'] = int(row['support'])
    shutil.copy2(selected/'training_history.csv', out/'training_history.csv')
    write_report(out/'roi_classifier_report.md',config,config['dataset_counts'],config['metrics'],per_class)
    # Remove optimizer slots from the inference artifact, without quantizing/changing weights.
    model = tf.keras.models.load_model(selected/'best.keras',compile=False)
    size = config['image_size']
    inputs = tf.keras.Input(batch_shape=(1,size,size,3),dtype=tf.float32,name='images')
    inference = tf.keras.Model(inputs,model(inputs,training=False),name='mobilenetv2_roi_classifier_batch1')
    inference.save(out/'mobilenetv2_roi_cls.keras')
    export_fixed_batch_saved_model(inference,out/'saved_model',size)
    dataset = args.dataset.resolve()
    shutil.copy2(dataset/'classes.txt',out/'classes.txt')
    rng = random.Random(42)
    with (dataset/'manifest.csv').open(newline='',encoding='utf-8-sig') as f:
        train = [row for row in csv.DictReader(f) if row['split']=='train']
    chosen = []
    for cid in range(len(reference_classes)):
        group = [row for row in train if int(row['class_id'])==cid]
        chosen.extend(rng.sample(group,min(12,len(group))))
    used = {row['file'] for row in chosen}
    chosen.extend(rng.sample([row for row in train if row['file'] not in used],150-len(chosen)))
    calibration = []
    for row in chosen:
        source = dataset/row['file']; dest = out/'calibration'/row['file']
        dest.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(source,dest)
        calibration.append(dict(file=dest.relative_to(out).as_posix(),split='train',class_id=row['class_id'],
                                sha256=hashlib.sha256(dest.read_bytes()).hexdigest()))
    with (out/'calibration_manifest.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=['file','split','class_id','sha256']);writer.writeheader();writer.writerows(calibration)
    for name in ('train_roi_classifier.py','evaluate_roi_proposals.py','prepare_sign_proposal_dataset.py',
                 'package_roi_handoff.py','augment_roi_backgrounds.py','audit_roi_dataset.py',
                 'build_roi_speed_curriculum.py','calibrate_roi_confidence.py'):
        dest=out/'source'/name;dest.parent.mkdir(exist_ok=True);shutil.copy2(Path(__file__).parent/name,dest)
    repo = Path(__file__).resolve().parents[2]
    firmware_dir = repo.parent/'Firmware_ESP32S3' if (repo.parent/'Firmware_ESP32S3').is_dir() else repo/'05_firmware_esp32s3'
    evidence = [
        firmware_dir/'traffic_sign_alert/roi_localization_plan.md',
        repo/'runs/roi_proposals_val/proposal_metrics.json',
        repo/'01_dataset/processed/sign_localizer/preparation_summary.json',
        repo/'03_models_benchmark/roi_data_audit/audit_summary.json',
        repo/'03_models_benchmark/roi_data_audit/class_split_summary.csv',
        aug_summary,
        *args.evidence,
    ]
    for source in evidence:
        if source.is_file():
            destination=out/source.name
            if destination.exists():raise FileExistsError(f'Duplicate evidence filename: {destination.name}')
            shutil.copy2(source,destination)
    checksums = []
    for path in sorted(out.rglob('*')):
        if path.is_file(): checksums.append(hashlib.sha256(path.read_bytes()).hexdigest()+'  '+path.relative_to(out).as_posix())
    (out/'SHA256SUMS.txt').write_text('\n'.join(checksums)+'\n',encoding='utf-8')
    archive = out/('week7_roi_speed_candidate.zip' if args.candidate else 'week7_roi_optimized_handoff.zip')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for path in sorted(out.rglob('*')):
            if path.is_file() and path != archive: z.write(path,path.relative_to(out))
    tracked = Path(__file__).resolve().parents[1] / 'roi_classifier'
    tracked.mkdir(exist_ok=True)
    if not args.candidate:
        for name in ('roi_classifier_report.md','roi_classifier_metrics.json'):
            shutil.copy2(out/name,tracked/name)
        for src in ('training_history.csv','confusion_matrix_val.csv','confusion_matrix_test.csv',
                    'per_class_metrics_val.csv','per_class_metrics_test.csv'):
            shutil.copy2(out/src,tracked/('roi_classifier_'+src))
    print(json.dumps(dict(selected=str(selected),metrics=config['metrics'],zip=str(archive),
                          keras_bytes=(out/'mobilenetv2_roi_cls.keras').stat().st_size,
                          calibration_samples=len(calibration)),indent=2))


if __name__=='__main__': main()
