"""Keep absent-class handling and frozen clean-subset comparisons honest."""
import csv
import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'detection'))
from evaluate_clean_weather import (
    _require,
    augment_bgr_image,
    augmentation_boxes,
    detection_score,
    roi_score,
    write_summary_csv,
)


def test_roi_prediction_to_absent_class_is_still_false_negative():
    rows = [dict(true='cam_di_nguoc_chieu', pred='cam_di_nguoc_chieu'),
            dict(true='cam_di_nguoc_chieu', pred='cam_re_trai'),
            dict(true='background', pred='background')]
    result = roi_score(rows, [0, 10])
    assert result['top1_accuracy'] == 2 / 3
    assert result['class_metrics'][0]['recall'] == .5
    assert result['macro_f1'] == (2 / 3 + 1) / 2
    assert result['confusion_matrix'][0][1] == 1


def test_matched_full_metric_does_not_drop_other_class_errors():
    rows = [dict(true='cam_di_nguoc_chieu', pred='cam_di_nguoc_chieu'),
            dict(true='cam_re_trai', pred='cam_di_nguoc_chieu')]
    # Class 1 is absent in the clean subset, but its full-set false positive
    # into class 0 must remain in the matched-class precision denominator.
    result = roi_score(rows, [0])
    assert result['class_metrics'][0]['precision'] == .5
    assert abs(result['macro_f1'] - 2 / 3) < 1e-12


def test_detection_freezes_confidence_and_compares_same_supported_classes(tmp_path):
    truths = [np.array([[0, .5, .5, .2, .2]], dtype=np.float32),
              np.array([[1, .5, .5, .2, .2]], dtype=np.float32)]
    predictions = [[(0, .4, [.4, .4, .6, .6])], [(1, .9, [.4, .4, .6, .6])]]
    result = detection_score(truths, predictions, [0], .531, 'test', 'smoke', tmp_path,
                             [dict(class_id='0', scene_group='scene1')])
    assert result['clean']['confidence'] == .531
    assert result['clean']['supported_class_ids'] == [0]
    assert result['clean']['recall'] == 0
    assert result['clean']['map50'] == 1  # AP integrates all scores; not accuracy at threshold
    assert result['full_same_supported_classes']['map50'] == 1


def test_augmentation_roundoff_does_not_mutate_evaluation_ground_truth():
    original = np.array([[0, .2, .064062, .12, .128125]], dtype=np.float32)
    before = original.copy()
    boxes = augmentation_boxes(original)
    x, y, w, h = boxes[0]
    assert x-w/2 >= 0 and y-h/2 >= 0
    assert np.array_equal(original, before)


def test_augment_bgr_image_converts_bgr_to_rgb_and_back():
    # OpenCV BGR for a red traffic sign: B=10, G=20, R=230
    bgr = np.full((8, 8, 3), [10, 20, 230], dtype=np.uint8)
    seen = {}

    class DummyAugmenter:
        def augment(self, image_rgb, boxes, labels, scenario):
            seen['rgb_pixel'] = image_rgb[0, 0].tolist()
            seen['scenario'] = scenario
            # Return modified RGB (R=200, G=50, B=30)
            out_rgb = np.full_like(image_rgb, [200, 50, 30])
            return out_rgb, 1, 0.12, None

    out_bgr, attempts, occ, err = augment_bgr_image(bgr, [[.5, .5, .2, .2]], [0], 'rain', DummyAugmenter())
    assert seen['rgb_pixel'] == [230, 20, 10]
    assert seen['scenario'] == 'rain'
    assert out_bgr[0, 0].tolist() == [30, 50, 200]
    assert (attempts, occ, err) == (1, 0.12, None)


def test_augment_bgr_image_propagates_failure():
    bgr = np.zeros((4, 4, 3), dtype=np.uint8)

    class FailingAugmenter:
        def augment(self, image_rgb, boxes, labels, scenario):
            return None, 10, 0.0, 'max attempts exceeded'

    out_bgr, attempts, occ, err = augment_bgr_image(bgr, [], [], 'occlusion', FailingAugmenter())
    assert out_bgr is None and attempts == 10 and err == 'max attempts exceeded'


def test_detection_score_uses_image_scene_groups_and_posix_relative_paths(tmp_path):
    truths = [np.array([[0, .5, .5, .2, .2]], dtype=np.float32),
              np.array([[0, .5, .5, .2, .2]], dtype=np.float32),
              np.array([[1, .5, .5, .2, .2]], dtype=np.float32)]
    predictions = [[(0, .9, [.4, .4, .6, .6])],
                   [(0, .9, [.4, .4, .6, .6])],
                   [(1, .9, [.4, .4, .6, .6])]]
    result = detection_score(truths, predictions, [0, 1], .531, 'test', 'yolo_clean', tmp_path,
                             selected_scene_groups=['sceneA', 'sceneB'])
    clean = result['clean']
    assert clean['class_metrics'][0]['scene_groups'] == 2
    assert clean['results_dir'] == 'yolo_clean/test'
    assert clean['confusion_matrix'] == 'yolo_clean/test/confusion_matrix.csv'
    assert '\\' not in clean['confusion_matrix']
    saved = json.loads((tmp_path / 'yolo_clean/test/benchmark_metrics.json').read_text(encoding='utf-8'))
    assert saved['confusion_matrix'] == 'yolo_clean/test/confusion_matrix.csv'
    assert saved['results_dir'] == 'yolo_clean/test'


def test_write_summary_csv_matches_committed_artifacts(tmp_path):
    base = Path(__file__).resolve().parents[1] / 'comparison/issue25_clean_weather'
    roi = json.loads((base / 'roi_clean_metrics.json').read_text(encoding='utf-8'))
    yc = json.loads((base / 'yolo_clean_metrics.json').read_text(encoding='utf-8'))
    yw = json.loads((base / 'yolo_weather_metrics.json').read_text(encoding='utf-8'))
    generated = write_summary_csv(tmp_path, roi, yc, yw)
    with generated.open(encoding='utf-8-sig', newline='') as f_gen, \
         (base / 'summary.csv').open(encoding='utf-8-sig', newline='') as f_exp:
        assert list(csv.reader(f_gen)) == list(csv.reader(f_exp))


def test_require_raises_value_error():
    _require(True, 'ok')
    with pytest.raises(ValueError, match='integrity check'):
        _require(False, 'integrity check')
