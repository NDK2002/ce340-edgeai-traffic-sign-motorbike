"""Keep absent-class handling and frozen clean-subset comparisons honest."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'detection'))
from evaluate_clean_weather import roi_score, detection_score, augmentation_boxes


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
