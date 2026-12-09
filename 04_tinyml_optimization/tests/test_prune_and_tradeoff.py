"""Unit tests cho 04_tinyml_optimization/prune_and_tradeoff.py."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

_OPT_DIR = Path(__file__).resolve().parents[1]
if str(_OPT_DIR) not in sys.path:
    sys.path.insert(0, str(_OPT_DIR))

import prune_and_tradeoff as pat  # noqa: E402


def test_compute_pareto_frontier_3d_and_2d():
    points = [
        pat.TradeoffPoint("fp32", 1000.0, 80.0, 100.0, 0.0, "FP32"),
        pat.TradeoffPoint("small_slower", 800.0, 79.0, 120.0, 0.2, "INT8"),
        pat.TradeoffPoint("medium_fast", 900.0, 78.0, 70.0, 0.3, "INT8"),
        pat.TradeoffPoint("dominated", 1100.0, 75.0, 150.0, 0.0, "INT8"),
    ]
    frontier_3d = pat.compute_pareto_frontier(points)
    assert [p.variant for p in frontier_3d] == ["small_slower", "medium_fast", "fp32"]

    # Trên chiếu 2D (size vs mAP), medium_fast (900, 78) bị small_slower (800, 79) trội
    f2d_size = pat.compute_pareto_frontier_2d(points, "model_size_kb")
    assert [p.variant for p in f2d_size] == ["small_slower", "fp32"]
    assert all(f2d_size[i].map_05 <= f2d_size[i + 1].map_05 for i in range(len(f2d_size) - 1))

    # Trên chiếu 2D (latency vs mAP), small_slower (120, 79) bị fp32 (100, 80) trội
    f2d_lat = pat.compute_pareto_frontier_2d(points, "latency_ms")
    assert [p.variant for p in f2d_lat] == ["medium_fast", "fp32"]
    assert all(f2d_lat[i].map_05 <= f2d_lat[i + 1].map_05 for i in range(len(f2d_lat) - 1))


def test_load_tradeoff_csv_supports_utf8_bom_and_optional_columns(tmp_path: Path):
    csv_path = tmp_path / "bench_bom.csv"
    csv_path.write_text(
        "variant,model_size_kb,map_05,latency_ms,pruning_ratio,quantized,arena_kb,current_ma,esp32_latency_ms,esp32_fps,timing_source\n"
        "fp32,4200,81.5,320,0.0,FP32,2048,260,,,host CPU\n"
        "int8,1080,80.1,118,0.0,INT8,980,235,767.1,1.3,host CPU + ESP32\n",
        encoding="utf-8-sig",
    )
    pts = pat.load_tradeoff_csv(csv_path)
    assert len(pts) == 2
    assert pts[0].variant == "fp32"
    assert pts[0].arena_kb == 2048.0
    assert pts[0].current_ma == 260.0
    assert pts[0].timing_source == "host CPU"
    int8_dict = pts[1].to_dict(latency_label="ms trên Host CPU")
    assert int8_dict["fps"] == round(1000.0 / 118.0, 2)
    assert int8_dict["latency_label"] == "ms trên Host CPU"
    assert int8_dict["esp32_latency_ms"] == 767.1
    assert int8_dict["esp32_fps"] == 1.3
    assert int8_dict["timing_source"] == "host CPU + ESP32"


def test_load_tradeoff_csv_validates_bad_values(tmp_path: Path):
    bad_ratio = tmp_path / "bad_ratio.csv"
    bad_ratio.write_text(
        "variant,model_size_kb,map_05,latency_ms,pruning_ratio,quantized\n"
        "m1,1000,80.0,100.0,20,INT8\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="pruning_ratio"):
        pat.load_tradeoff_csv(bad_ratio)

    missing_col = tmp_path / "missing_col.csv"
    missing_col.write_text("variant,model_size_kb\nm1,1000\n", encoding="utf-8")
    with pytest.raises(ValueError, match="thiếu cột bắt buộc"):
        pat.load_tradeoff_csv(missing_col)


def test_load_tradeoff_csv_warns_on_unit_interval_map(tmp_path: Path, capsys: pytest.CaptureFixture[str]):
    csv_path = tmp_path / "unit_map.csv"
    csv_path.write_text(
        "variant,model_size_kb,map_05,latency_ms,pruning_ratio,quantized\n"
        "m1,1000,0.815,100.0,0.0,FP32\n",
        encoding="utf-8",
    )
    pat.load_tradeoff_csv(csv_path)
    out = capsys.readouterr().out
    assert "[WARN]" in out and "map_05 <= 1.0" in out


def test_format_markdown_table_consistent_fp32_baseline_and_duplicate_variants():
    points = [
        pat.TradeoffPoint("fp32", 1000.0, 80.0, 100.0, 0.0, "FP32", arena_kb=1500.0, current_ma=250.0),
        pat.TradeoffPoint("dup", 800.0, 79.0, 90.0, 0.2, "INT8", arena_kb=900.0, current_ma=220.0),
        pat.TradeoffPoint("dup", 1200.0, 75.0, 150.0, 0.0, "INT8", arena_kb=1600.0, current_ma=260.0),
    ]
    frontier = pat.compute_pareto_frontier(points)
    table = pat.format_markdown_table(points, set(frontier))
    rows = [line for line in table.splitlines() if line.startswith("| `")]
    assert len(rows) == 3
    # Dòng fp32 phải là mốc 0.0% nén và +0.00% Δ mAP (không bị dòng INT8 1200 KB kéo lệch)
    assert "| `fp32` | FP32 | 0% | 1000.0 | 0.0% | 80.00% | +0.00% |" in rows[0]
    assert "| Arena (KB) | Dòng (mA) | Pareto |" in table
    # Dòng dup đầu (Pareto) có Có, dòng dup sau (bị trội) phải là -
    assert rows[1].endswith("| Có |")
    assert rows[2].endswith("| - |")


def test_plot_pareto_chart_and_cli_pareto_windows_encoding(tmp_path: Path):
    csv_path = tmp_path / "results.csv"
    csv_path.write_text(
        "variant,model_size_kb,map_05,latency_ms,pruning_ratio,quantized\n"
        "m_fp32,4200,81.5,320,0.0,FP32\n"
        "m_int8,1080,80.1,118,0.0,INT8\n"
        "m_dom,1200,79.0,150,0.0,INT8\n",
        encoding="utf-8-sig",
    )
    out_png = tmp_path / "pareto.png"
    out_json = tmp_path / "pareto.json"
    script = _OPT_DIR / "prune_and_tradeoff.py"

    # Chạy cả --demo và --csv trong tiến trình con (kiểm chứng không crash cp1252 trên Windows)
    res_demo = subprocess.run(
        [sys.executable, str(script), "pareto", "--demo"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    assert res_demo.returncode == 0, res_demo.stderr

    res_csv = subprocess.run(
        [
            sys.executable,
            str(script),
            "pareto",
            "--csv",
            str(csv_path),
            "--out-png",
            str(out_png),
            "--out-json",
            str(out_json),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    assert res_csv.returncode == 0, res_csv.stderr
    assert out_png.is_file() and out_png.stat().st_size > 0
    saved = json.loads(out_json.read_text(encoding="utf-8"))
    assert [row["variant"] for row in saved] == ["m_int8", "m_fp32"]
    assert all("fps" in row and "latency_label" in row for row in saved)


def test_structured_filter_masking_preserves_ssd_heads_and_zeros_bn():
    tf = pytest.importorskip("tensorflow")

    inp = tf.keras.Input(shape=(16, 16, 3), name="image")
    x = tf.keras.layers.Conv2D(10, 3, padding="same", use_bias=False, name="backbone_conv")(inp)
    bn_layer = tf.keras.layers.BatchNormalization(name="backbone_bn")
    x = bn_layer(x)
    x = tf.keras.layers.ReLU(name="backbone_relu")(x)

    cls_head = tf.keras.layers.Conv2D(12, 3, padding="same", name="ssd_class_0")(x)
    box_head = tf.keras.layers.Conv2D(8, 3, padding="same", name="ssd_box_0")(x)
    cls_out = tf.keras.layers.Reshape((-1, 3), name="class_logits")(cls_head)
    box_out = tf.keras.layers.Reshape((-1, 4), name="box_offsets")(box_head)
    model = tf.keras.Model(inp, [cls_out, box_out], name="mini_ssd")

    # Đặt gamma, beta, moving_mean khác 0 để kiểm chứng BN thực sự bị zero hóa ở các kênh cắt
    bn = model.get_layer("backbone_bn")
    bn.set_weights(
        [
            np.full((10,), 2.0, dtype=np.float32),
            np.full((10,), 5.0, dtype=np.float32),
            np.full((10,), 1.5, dtype=np.float32),
            np.ones((10,), dtype=np.float32),
        ]
    )
    orig_cls_w = [w.copy() for w in model.get_layer("ssd_class_0").get_weights()]
    orig_box_w = [w.copy() for w in model.get_layer("ssd_box_0").get_weights()]

    stats = pat._apply_l1_filter_masking_inplace(model, ratio=0.3)

    assert stats["pruned_conv_layers"] == 1
    assert stats["masked_bn_layers"] == 1
    assert set(stats["skipped_head_layers"]) == {"ssd_class_0", "ssd_box_0"}
    assert stats["pruned_conv_channels"] == 3
    assert stats["total_conv_channels"] == 10

    # Head dự đoán SSD phải giữ nguyên 100% trọng số
    for before, after in zip(orig_cls_w, model.get_layer("ssd_class_0").get_weights()):
        np.testing.assert_array_equal(before, after)
    for before, after in zip(orig_box_w, model.get_layer("ssd_box_0").get_weights()):
        np.testing.assert_array_equal(before, after)

    # Đầu ra sau BN tại đúng 3 kênh bị cắt phải bằng 0 tuyệt đối (không rò bias hằng từ beta/mean)
    bn_probe = tf.keras.Model(model.input, model.get_layer("backbone_bn").output)
    sample = np.random.default_rng(0).standard_normal((2, 16, 16, 3)).astype(np.float32)
    bn_out = bn_probe(sample, training=False).numpy()
    zero_channels = [c for c in range(10) if np.allclose(bn_out[..., c], 0.0)]
    assert len(zero_channels) == 3
