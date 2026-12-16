"""Unit tests cho 04_tinyml_optimization/quantize_real_model.py."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image

_OPT_DIR = Path(__file__).resolve().parents[1]
if str(_OPT_DIR) not in sys.path:
    sys.path.insert(0, str(_OPT_DIR))

import quantize_real_model as qrm  # noqa: E402


def _create_dummy_calib(calib_dir: Path) -> None:
    calib_dir.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (32, 32), color=(120, 60, 30)).save(calib_dir / "sample.jpg")


def test_output_json_defaults_to_header_stem_and_supports_custom_path(tmp_path: Path, monkeypatch):
    """Kiểm tra mặc định ghi .json theo --output-header và tách file khi truyền --output-json."""
    calib_dir = tmp_path / "calib"
    _create_dummy_calib(calib_dir)
    model_file = tmp_path / "dummy.keras"
    model_file.write_bytes(b"fake-keras-bytes")

    fake_quant_params = {
        "inputs": [{"name": "serving_default_images:0", "shape": [1, 128, 128, 3], "scale": 0.0078431, "zero_point": -1}],
        "outputs": [{"name": "StatefulPartitionedCall:0", "shape": [1, 11], "scale": 0.00390625, "zero_point": -128}],
    }
    monkeypatch.setattr(qrm, "_convert_tf_branch", lambda model, batch: (b"fp32" * 10, b"int8" * 3))
    monkeypatch.setattr(
        qrm,
        "_inspect_tflite_model",
        lambda int8_bytes: (["CONV_2D", "SOFTMAX"], [], {k: list(v) for k, v in fake_quant_params.items()}),
    )

    out_tflite = tmp_path / "out" / "model.tflite"
    out_header = tmp_path / "out" / "traffic_sign_model_int8.h"

    # 1. Mặc định: ghi cùng tên --output-header với đuôi .json
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "quantize_real_model.py",
            "--branch",
            "tf",
            "--model",
            str(model_file),
            "--calib-dir",
            str(calib_dir),
            "--imgsz",
            "128",
            "--output-tflite",
            str(out_tflite),
            "--output-header",
            str(out_header),
        ],
    )
    qrm.main()
    default_json = out_header.with_suffix(".json")
    assert default_json.is_file()
    default_meta = json.loads(default_json.read_text(encoding="utf-8"))
    assert default_meta["tflm_device_verified"] is False
    assert default_meta["ops"] == ["CONV_2D", "SOFTMAX"]
    assert "source_model_sha256" in default_meta

    # Đặt nội dung bảo vệ để kiểm chứng --output-json không ghi đè traffic_sign_model_int8.json
    default_json.write_text('{"preserved": true}', encoding="utf-8")
    custom_json = tmp_path / "meta" / "roi_classifier_model_int8.json"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "quantize_real_model.py",
            "--branch",
            "tf",
            "--model",
            str(model_file),
            "--calib-dir",
            str(calib_dir),
            "--imgsz",
            "128",
            "--output-tflite",
            str(out_tflite),
            "--output-header",
            str(out_header),
            "--output-json",
            str(custom_json),
        ],
    )
    qrm.main()
    assert json.loads(default_json.read_text(encoding="utf-8")) == {"preserved": True}
    assert custom_json.is_file()
    custom_meta = json.loads(custom_json.read_text(encoding="utf-8"))
    assert custom_meta["preprocessing"] == "minus_one_to_one"
    assert custom_meta["quantized_sha256"]
