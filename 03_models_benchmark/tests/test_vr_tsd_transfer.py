"""Protect semantic class transfer and validation-only checkpoint selection."""
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'detection'))
from finetune_vr_tsd import EXPECTED_NAMES, SOURCE_TO_TARGET, make_target_model, select_best_epoch


def row(epoch, ap50, ap95, **other):
    return {'epoch': str(epoch), 'metrics/mAP50(B)': str(ap50),
            'metrics/mAP50-95(B)': str(ap95), **other}


def test_selects_validation_ap50_not_last_epoch_or_test_score():
    history = [row(1, .72, .55, test_map50=.99), row(2, .74, .54, test_map50=.1),
               row(3, .73, .57, test_map50=1.)]
    assert select_best_epoch(history)['epoch'] == '2'


def test_selection_ties_use_ap95_then_earliest_epoch():
    assert select_best_epoch([row(3, .74, .55), row(2, .74, .55), row(1, .74, .54)])['epoch'] == '2'
    with pytest.raises(ValueError):
        select_best_epoch([])


def test_semantic_transfer_retains_nine_class_rows_and_train_checkpoint():
    torch = pytest.importorskip("torch")
    pytest.importorskip("ultralytics")
    from ultralytics.nn.tasks import DetectionModel
    torch.set_num_threads(2)
    torch.manual_seed(42)
    source = SimpleNamespace(model=DetectionModel('yolov8n.yaml', nc=40, verbose=False).eval())
    target = make_target_model(source)
    assert len(SOURCE_TO_TARGET) == 9
    assert 4 not in SOURCE_TO_TARGET.values()  # cấm xe mô tô is a new learned class
    assert list(target.names.values()) == EXPECTED_NAMES
    # A falsey ckpt causes YOLO.train() to rebuild from YAML and discard weights.
    assert target.ckpt and target.ckpt['model'] is target.model
    for old, new in zip(source.model.model[-1].cv3, target.model.model[-1].cv3):
        for old_id, new_id in SOURCE_TO_TARGET.items():
            assert torch.equal(old[-1].weight[old_id], new[-1].weight[new_id])
            assert torch.equal(old[-1].bias[old_id], new[-1].bias[new_id])
