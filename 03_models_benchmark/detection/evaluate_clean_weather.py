"""Issue #25 B: frozen-checkpoint rescoring and synthetic weather evaluation.

Reuse recorded predictions; never tune weights/confidence on clean subsets.
Fresh in-memory weather images use verified official v3 test sources and boxes.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from finetune_vr_tsd import EXPECTED_NAMES, sha, write_json
from detection_metrics import calculate_metrics, save_metrics
from mobilenetv2_ssd import read_yolo_annotation

ROI_NAMES = EXPECTED_NAMES + ['background']


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def clean_rows(repo, split, kind):
    rows = read_csv(repo / f'01_dataset/audit/issue25/clean_{split}.csv')
    selected = [r for r in rows if r['type'] == kind]
    paths = [r['path'] for r in selected]
    if len(paths) != len(set(paths)):
        raise ValueError('Duplicate clean paths')
    return selected


def roi_score(rows, labels):
    """Macro includes exactly supported true labels; other predictions stay errors."""
    y = np.array([ROI_NAMES.index(r['true']) for r in rows])
    p = np.array([ROI_NAMES.index(r['pred']) for r in rows])
    matrix = np.zeros((11, 11), dtype=np.int64)
    np.add.at(matrix, (y, p), 1)
    support = matrix.sum(axis=1)[labels]
    tp = np.diag(matrix)[labels]
    precision = tp / np.maximum(1, matrix.sum(axis=0)[labels])
    recall = tp / np.maximum(1, support)
    f1 = 2 * precision * recall / np.maximum(1e-15, precision + recall)
    return dict(samples=len(rows), top1_accuracy=float(np.mean(y == p)),
                macro_f1=float(np.mean(f1)), supported_class_ids=list(labels),
                class_metrics=[dict(class_id=int(c), name=ROI_NAMES[c], support=int(n),
                                    precision=float(pr), recall=float(re), f1=float(f))
                               for c, n, pr, re, f in zip(labels, support, precision, recall, f1)],
                confusion_matrix=matrix.tolist(),
                background_false_alarm_rate=float(np.mean(p[y == 10] != 10)) if np.any(y == 10) else None,
                signs_missed_as_background_rate=float(np.mean(p[y != 10] == 10)) if np.any(y != 10) else None)


def augmentation_boxes(truth):
    """Clamp only subpixel YOLO roundoff for strict augmentation bounds.

    Evaluation always retains the original ground truth. Dataset parser allows
    up to 1e-6 beyond the edge; Albumentations requires exactly [0,1].
    """
    boxes = []
    for _, x, y, w, h in truth:
        corners = np.array([x-w/2, y-h/2, x+w/2, y+h/2], dtype=np.float64)
        if corners.min() < -1e-6 or corners.max() > 1+1e-6:
            raise ValueError('Box exceeds permitted annotation roundoff')
        x1, y1, x2, y2 = np.clip(corners, 0., 1.)
        # Tiny inset avoids float32 conversion reconstructing a negative edge.
        eps = 1e-7
        x1, y1 = max(eps, x1), max(eps, y1)
        x2, y2 = min(1-eps, x2), min(1-eps, y2)
        boxes.append([(x1+x2)/2, (y1+y2)/2, x2-x1, y2-y1])
    return boxes


def evaluate_roi(repo, out):
    result = {}
    for split in ('val', 'test'):
        keep = clean_rows(repo, split, 'roi')
        mapping = {r['path']: r for r in keep}
        result[split] = {}
        for variant, rel in (
            ('fp32', f'03_models_benchmark/roi_classifier/roi_classifier_predictions_{split}.csv'),
            ('int8', f'04_tinyml_optimization/roi_classifier_int8_predictions_{split}.csv')):
            source = repo / rel
            rows = read_csv(source)
            index = {r['file']: r for r in rows}
            assert len(index) == len(rows)
            assert not set(mapping).difference(index), 'Missing clean ROI predictions'
            selected = [index[k] for k in mapping]
            for key, record in mapping.items():
                assert index[key]['true'] == record['class_name'], key
            labels = sorted({ROI_NAMES.index(r['true']) for r in selected})
            clean = roi_score(selected, labels)
            full = roi_score(rows, sorted({ROI_NAMES.index(r['true']) for r in rows}))
            matched = roi_score(rows, labels)
            groups = {str(cid): len({r['scene_group'] for r in keep if int(r['class_id']) == cid}) for cid in labels}
            for row in clean['class_metrics']:
                row['scene_groups'] = groups[str(row['class_id'])]
            result[split][variant] = dict(full=full, clean=clean, full_same_supported_classes=matched,
                                         delta_clean_minus_full_same_classes_f1=clean['macro_f1'] - matched['macro_f1'],
                                         prediction_csv=rel, prediction_sha256=sha(source),
                                         decision='argmax from recorded FP32/INT8 predictions; no threshold retuning')
    write_json(out / 'roi_clean_metrics.json', result)
    return result


def detection_score(truths, preds, selected, confidence, split, variant, out, group_rows):
    labels = sorted({int(r[0]) for i in selected for r in truths[i]})
    clean_gt, clean_pred = [truths[i] for i in selected], [preds[i] for i in selected]
    clean, confusion = calculate_metrics(clean_gt, clean_pred, EXPECTED_NAMES, confidence)
    full, _ = calculate_metrics(truths, preds, EXPECTED_NAMES, confidence)
    matched_gt = [g[np.isin(g[:, 0], labels)] for g in truths]
    matched_pred = [[r for r in p if r[0] in labels] for p in preds]
    matched, _ = calculate_metrics(matched_gt, matched_pred, EXPECTED_NAMES, confidence)
    groups = {str(cid): len({r['scene_group'] for r in group_rows
                            if r.get('class_id') and int(r['class_id']) == cid}) for cid in labels}
    for row in clean['class_metrics']:
        row['scene_groups'] = groups.get(str(row['class_id']), 0)
    clean.update(model=variant, split=split, imgsz=640, supported_class_ids=labels,
                 confidence_source='frozen_original_validation_0.531',
                 caveat='Clean subset still small and missing classes; no checkpoint/threshold reselection')
    save_metrics(clean, confusion, EXPECTED_NAMES, out / variant / split)
    return dict(full=full, clean=clean, full_same_supported_classes=matched,
                delta_clean_minus_full_same_classes_map50=clean['map50'] - matched['map50'])


def evaluate_yolo(repo, data, cached, out):
    result = {}
    for split in ('val', 'test'):
        source = cached / f'vr_tsd_finetuned_v3/{split}/predictions.jsonl'
        records = [json.loads(s) for s in source.read_text(encoding='utf-8').splitlines()]
        names = [r['image'] for r in records]
        assert len(names) == len(set(names))
        keep = clean_rows(repo, split, 'image')
        paths = {Path(r['path']).name for r in keep}
        assert paths.issubset(names)
        selected = [i for i, n in enumerate(names) if n in paths]
        truth = [read_yolo_annotation(data / f'images/{split}' / name, 10) for name in names]
        preds = [r['predictions'] for r in records]
        result[split] = detection_score(truth, preds, selected, .531, split, 'yolo_clean', out,
                                       clean_rows(repo, split, 'roi'))
        result[split]['predictions_sha256'] = sha(source)
    write_json(out / 'yolo_clean_metrics.json', result)
    return result


def evaluate_weather(repo, data, checkpoint, out):
    import torch
    import cv2
    from ultralytics import YOLO
    import importlib.util
    spec = importlib.util.spec_from_file_location('ce340_weather', repo / '02_augmentation/augment_weather.py')
    augmentation = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = augmentation
    spec.loader.exec_module(augmentation)
    torch.set_num_threads(4); cv2.setNumThreads(1)
    model = YOLO(str(checkpoint))
    assert list(model.names.values()) == EXPECTED_NAMES
    keep = {Path(r['path']).name for r in clean_rows(repo, 'test', 'image')}
    groups = clean_rows(repo, 'test', 'roi')
    result = {}
    for scenario in ('rain', 'motion_blur', 'occlusion', 'night'):
        # v2 and v3 have different split membership. Generate fresh v3 weather
        # in memory instead of silently evaluating only their intersection.
        records = [(p.name, p, read_yolo_annotation(p, 10)) for p in sorted((data / 'images/test').glob('*'))]
        assert len(records) == 327
        augmenter = augmentation.WeatherAugmenter(num_classes=10, seed=42, max_attempts=10)
        pixel_digest = hashlib.sha256()
        max_occlusion = 0.
        preds, truths, selected = [], [], []
        cache = out / scenario / 'predictions.jsonl'
        cache.parent.mkdir(exist_ok=True)
        with cache.open('w', encoding='utf-8') as f:
            for index, (name, path, truth) in enumerate(records):
                image = cv2.imdecode(np.frombuffer(path.read_bytes(), np.uint8), cv2.IMREAD_COLOR)
                assert image is not None
                boxes, labels = augmentation_boxes(truth), truth[:, 0].astype(int).tolist()
                image, attempts, occlusion, error = augmenter.augment(image, boxes, labels, scenario)
                if image is None:
                    raise ValueError(f'Weather failed: {scenario}/{name}: {error}')
                max_occlusion = max(max_occlusion, occlusion)
                pixel_digest.update(name.encode()); pixel_digest.update(image.tobytes())
                r = model.predict(image, imgsz=640, rect=False, batch=1, conf=.001,
                                  iou=.7, max_det=300, device='cpu', verbose=False)[0]
                pred = [(int(c), float(s), b) for c, s, b in zip(r.boxes.cls.tolist(), r.boxes.conf.tolist(), r.boxes.xyxyn.tolist())]
                preds.append(pred); truths.append(truth)
                if name in keep:
                    selected.append(index)
                f.write(json.dumps(dict(image=name, predictions=pred)) + '\n')
                if (index + 1) % 50 == 0:
                    print(scenario, index + 1, '/', len(records), flush=True)
        result[scenario] = detection_score(truths, preds, selected, .531, 'test', scenario, out, groups)
        result[scenario]['augmentation'] = dict(script_sha256=sha(repo / '02_augmentation/augment_weather.py'),
            albumentations_version=augmentation.A.__version__, seed=42,
            fresh_official_v3_test_images=327, generated_pixels_sha256=pixel_digest.hexdigest(),
            max_bbox_occlusion=max_occlusion, bbox_unchanged=True,
            augmentation_bbox_roundoff='clamp within 1e-6 plus 1e-7 inset; original evaluation labels unchanged',
            note='Generated and evaluated in memory, no JPEG re-encoding. Not identical to old v2 weather artifacts.')
        result[scenario]['synthetic_not_independent_observations'] = True
        write_json(out / 'yolo_weather_metrics.json', result)
        print('DONE', scenario, 'full mAP50', result[scenario]['full']['map50'],
              'clean mAP50', result[scenario]['clean']['map50'], flush=True)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo', type=Path, default=Path.cwd())
    p.add_argument('--assets-root', type=Path, default=Path.cwd())
    p.add_argument('--output', type=Path, default=Path('runs/issue25_clean_weather'))
    p.add_argument('--skip-weather', action='store_true')
    p.add_argument('--weather-site-packages', type=Path,
                   help='Optional existing augmentation environment dependency directory')
    args = p.parse_args()
    repo, assets, out = args.repo.resolve(), args.assets_root.resolve(), args.output.resolve()
    if args.weather_site_packages:
        sys.path.append(str(args.weather_site_packages.resolve()))
    out.mkdir(parents=True, exist_ok=True)
    write_json(out / 'completion.json', dict(state='running', weather_requested=not args.skip_weather))
    cached = assets / 'runs/vr_tsd_v3_finetune_640'
    data = assets / '01_dataset/processed/dataset_v3_official'
    state = json.loads((cached / 'status.json').read_text(encoding='utf-8'))
    assert state['selected_epoch'] == 17
    assert state['benchmarks']['vr_tsd_finetuned_v3']['val']['confidence'] == .531
    audit = json.loads((cached / 'dataset_audit.json').read_text(encoding='utf-8'))
    for rel, expected in audit['val_test_sha256'].items():
        assert sha(data / rel) == expected, rel
    checkpoint = cached / 'train/weights/best_map50.pt'
    selected_source = cached / 'train/weights/epoch16.pt'
    assert sha(checkpoint) == sha(selected_source)
    write_json(out / 'protocol.json', dict(checkpoint_epoch=17, checkpoint_sha256=sha(checkpoint),
               confidence=.531, dataset_heldout_files_verified=len(audit['val_test_sha256']),
               clean_lists_sha256={s: sha(repo / f'01_dataset/audit/issue25/clean_{s}.csv') for s in ('val','test')},
               train_performed=False, checkpoint_reselected=False, threshold_retuned=False,
               roi_protocol='recorded argmax predictions from main; FP32 and INT8 same preprocessing evaluation',
               yolo_protocol='cached .pt predictions, rect=False 640 batch1 NMS .7 score floor .001; same metric engine',
               caveat='clean val was used in original checkpoint selection; small class/scene support, external pretrain overlap unverified'))
    evaluate_roi(repo, out)
    evaluate_yolo(repo, data, cached, out)
    print('CLEAN RESCORING COMPLETE', flush=True)
    if not args.skip_weather:
        evaluate_weather(repo, data, checkpoint, out)
    write_json(out / 'completion.json', dict(state='complete', clean_roi=True, clean_yolo=True,
                                            weather_scenarios=0 if args.skip_weather else 4))
    print('ALL COMPLETE', flush=True)


if __name__ == '__main__':
    main()
