"""Checks for leakage, detection matching, quantization and exact operating points."""

import json
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np
from PIL import Image
import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "detection"))
from dataset_audit import audit_dataset
from detection_metrics import calculate_metrics, match_class
from inference_benchmark import _runtime_device, quantize_tensor, dequantize_tensor
from package_week6_delivery import _weather_files


def test_duplicate_detection_is_false_positive_and_absent_class_is_not_scored():
    ground_truth = [np.array([[0, .5, .5, .4, .4]], dtype=np.float32)]
    predictions = [[(0, .9, [.3, .3, .7, .7]), (0, .8, [.3, .3, .7, .7])]]
    metric, confusion = calculate_metrics(ground_truth, predictions, ["sign", "absent"], confidence=.75)
    assert metric["precision"] == .5
    assert metric["recall"] == 1.
    assert metric["map50"] == pytest.approx(1.)
    assert metric["class_metrics"][1]["map50"] is None
    assert metric["missing_classes"] == ["absent"]
    assert confusion[0, 0] == 1 and confusion[-1, 0] == 1


def test_match_uses_best_unmatched_ground_truth():
    gt = [np.array([[0, .45, .5, .4, .4], [0, .55, .5, .4, .4]])]
    detections = [(1., 0, [.25, .3, .65, .7]), (.9, 0, [.26, .3, .66, .7])]
    assert match_class(detections, gt, 0, .5).tolist() == [True, True]


def test_f1_threshold_and_fixed_threshold_use_counted_predictions():
    gt = [np.array([[0, .5, .5, .4, .4]])]
    preds = [[(0, .91, [.3, .3, .7, .7]), (0, .1, [.0, .0, .1, .1])]]
    val, _ = calculate_metrics(gt, preds, ["sign"])
    assert .1 < val["confidence"] <= .91
    fixed, _ = calculate_metrics(gt, preds, ["sign"], .90371)
    assert fixed["confidence"] == .90371
    assert fixed["precision"] == fixed["recall"] == fixed["f1"] == 1.


def test_integer_io_uses_scale_zero_point_rounding_and_clipping():
    detail = {"dtype": np.int8, "quantization": (.1, -3)}
    quantized = quantize_tensor(np.array([-100., -.2, 0., .2, 100.]), detail)
    assert quantized.tolist() == [-128, -5, -3, -1, 127]
    np.testing.assert_allclose(dequantize_tensor(quantized, detail)[1:4], [-.2, 0., .2], atol=1e-7)
    assert quantize_tensor(np.array([-.25, .25]), {"dtype": np.int8, "quantization": (.5, -3)}).tolist() == [-4, -2]
    with pytest.raises(ValueError, match="scale"):
        quantize_tensor(np.zeros(1), {"dtype": np.int8, "quantization": (0., 0)})


def test_runtime_device_supports_legacy_and_keras3_variables():
    legacy = SimpleNamespace(device="/device:CPU:0")
    keras3 = SimpleNamespace(value=SimpleNamespace(device="/device:GPU:0"))
    assert _runtime_device(legacy) == "/device:CPU:0"
    assert _runtime_device(keras3) == "/device:GPU:0"


def test_weather_packaging_rejects_missing_or_empty_directory(tmp_path):
    with pytest.raises(FileNotFoundError, match="not found"):
        _weather_files(tmp_path / "missing")

    empty = tmp_path / "empty"
    empty.mkdir()
    with pytest.raises(ValueError, match="no files"):
        _weather_files(empty)

    manifest = empty / "data.yaml"
    manifest.write_text("test: images\n")
    assert _weather_files(empty) == [manifest]


def test_audit_rejects_cross_split_pixel_leakage(tmp_path):
    config = {"nc": 1, "names": ["sign"]}
    for split in ("train", "val", "test"):
        images = tmp_path / "images" / split
        labels = tmp_path / "labels" / split
        images.mkdir(parents=True)
        labels.mkdir(parents=True)
        Image.new("RGB", (8, 8), "red").save(images / "one.png")
        (labels / "one.txt").write_text("0 .5 .5 .4 .4\n")
        config[split] = f"images/{split}"
    data = tmp_path / "data.yaml"
    data.write_text(yaml.safe_dump(config))
    with pytest.raises(ValueError, match="duplicate"):
        audit_dataset(data)
    report = audit_dataset(data, allow_overlap=True)
    assert len(report["cross_split_duplicates"]) == 2
    assert report["smoke_only"] is True


def test_fixed_batch_export_rejects_wrong_image_size(tmp_path):
    tf = pytest.importorskip("tensorflow")
    from export_handoff import export_keras
    image = tf.keras.Input((16, 16, 3))
    model = tf.keras.Model(image, image)
    with pytest.raises(ValueError, match="input shape"):
        export_keras(model, tmp_path, 160)


def test_high_confidence_false_positive_reduces_ap():
    gt = [np.array([[0, .5, .5, .4, .4]])]
    preds = [[(0, .99, [0., 0., .1, .1]), (0, .9, [.3, .3, .7, .7])]]
    metric, _ = calculate_metrics(gt, preds, ["sign"], .8)
    assert metric["map50"] == pytest.approx(.5)
    assert metric["map50_95"] == pytest.approx(.5)


def test_quantizer_metadata_contains_plain_integer_shapes(monkeypatch):
    tf = pytest.importorskip("tensorflow")
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "04_tinyml_optimization"))
    import quantize_real_model

    class Interpreter:
        def __init__(self, **kwargs): pass
        def allocate_tensors(self): pass
        def get_input_details(self):
            return [{"name": "image", "dtype": np.int8, "shape": np.array([1,160,160,3], dtype=np.int32),
                     "quantization": (.1, -1), "quantization_parameters": {}}]
        def get_output_details(self): return self.get_input_details()
        def _get_ops_details(self): return [{"op_name": "ADD"}, {"op_name": "DELEGATE"}]

    monkeypatch.setattr(tf.lite, "Interpreter", Interpreter)
    ops, unsupported, params = quantize_real_model._inspect_tflite_model(b"unit fixture")
    assert json.loads(json.dumps(params))["inputs"][0]["shape"] == [1,160,160,3]
    assert ops == ["ADD"] and unsupported == []
    fixed_details = Interpreter.get_input_details

    def dynamic_details(self):
        result = fixed_details(self)
        result[0]["shape_signature"] = np.array([-1,160,160,3])
        return result

    monkeypatch.setattr(Interpreter, "get_input_details", dynamic_details)
    with pytest.raises(ValueError, match="fixed batch=1"):
        quantize_real_model._inspect_tflite_model(b"dynamic fixture")


def test_t6_refuses_a_quantized_model_from_another_checkpoint(tmp_path, monkeypatch):
    from dataset_audit import sha256
    from compare_fp32_int8 import main
    fp32, int8, metrics = tmp_path / "model.keras", tmp_path / "model.tflite", tmp_path / "val.json"
    fp32.write_bytes(b"original checkpoint")
    int8.write_bytes(b"unrelated int8")
    metrics.write_text(json.dumps({"split":"val", "weights_sha256":sha256(fp32)}))
    int8.with_suffix(".json").write_text(json.dumps({"source_model_sha256":"another checkpoint", "quantized_sha256":sha256(int8)}))
    monkeypatch.setattr(sys, "argv", ["compare", "--fp32", str(fp32), "--int8", str(int8),
                                     "--validation-metrics", str(metrics), "--data", "unused.yaml", "--output", str(tmp_path / "out")])
    with pytest.raises(ValueError, match="exact FP32"):
        main()
