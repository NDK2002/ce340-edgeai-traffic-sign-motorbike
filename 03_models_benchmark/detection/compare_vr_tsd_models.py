"""After VR-TSD fine-tuning, benchmark existing YOLOs on the same v3 split.

No additional training. Old 12-class heads are mapped explicitly to the new
10-class contract; predictions for the two removed classes are ignored.
"""
import argparse
import json
from pathlib import Path
import time
import traceback

from finetune_vr_tsd import evaluate, sha, write_comparison, write_json

LEGACY_MAPPING = {0: 0, 1: 1, 2: 2, 3: 3, 4: 4, 6: 5, 7: 6, 8: 7, 9: 8, 11: 9}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, default=Path('runs/vr_tsd_v3_finetune_640'))
    parser.add_argument('--wait', action='store_true')
    args = parser.parse_args()
    out = args.run.resolve()
    status = out / 'status.json'
    while True:
        state = json.loads(status.read_text(encoding='utf-8'))
        if state['state'] == 'complete':
            break
        if state['state'] == 'failed':
            raise RuntimeError('Fine-tune pipeline failed; inspect status.json before comparing')
        if not args.wait:
            raise RuntimeError('Fine-tune has not completed; use --wait')
        time.sleep(10)
    import torch
    import cv2
    from ultralytics import YOLO
    torch.set_num_threads(4); cv2.setNumThreads(1)
    root = Path(state['dataset'])
    def save_state():
        write_json(status, state)
    try:
        state['state'] = 'comparing_other_detectors'; save_state()
        candidates = [
            ('existing_yolov8n_320ft', Path('runs/sign_localizer/yolov8n_320ft_v1/weights/best.pt')),
            ('existing_yolov5u_320ft', Path('03_models_benchmark/runs/week6/dataset-v2-yolov5u-nano-320ft/weights/best.pt')),
        ]
        for variant, weights in candidates:
            if not weights.is_file():
                state.setdefault('unavailable_comparisons', {})[variant] = str(weights)
                save_state(); continue
            state.setdefault('comparison_weights', {})[variant] = dict(path=str(weights.resolve()), sha256=sha(weights))
            model = YOLO(str(weights))
            assert len(model.names) == 12 and model.names[5] == 'huong_di_thang'
            assert model.names[7] == 'toc_do_40' and model.names[11] == 'di_cham'
            state['benchmarks'].setdefault(variant, {})
            val = evaluate(model, root, out / variant / 'val', variant=variant, split='val',
                           imgsz=state['imgsz'], state=state, save_state=save_state, mapping=LEGACY_MAPPING)
            state['benchmarks'][variant]['val'] = val; save_state(); write_comparison(out, state)
            test = evaluate(model, root, out / variant / 'test', variant=variant, split='test',
                            imgsz=state['imgsz'], state=state, save_state=save_state,
                            mapping=LEGACY_MAPPING, confidence=val['confidence'])
            state['benchmarks'][variant]['test'] = test; save_state(); write_comparison(out, state)
        state['state'] = 'complete'; state['additional_detector_comparison_complete'] = True
        state.pop('progress', None); save_state(); write_comparison(out, state)
        print('ALL COMPARISONS COMPLETE', flush=True)
    except Exception:
        state['state'] = 'comparison_failed'; state['comparison_error'] = traceback.format_exc()
        save_state(); raise


if __name__ == '__main__':
    main()
