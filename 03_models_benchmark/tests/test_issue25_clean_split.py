"""Unit tests for Issue #25 Option B clean-split evaluation of ROI Classifier FP32 & INT8."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT_PATH = REPO_ROOT / "03_models_benchmark/roi/evaluate_issue25_clean_split.py"


def _load_module():
    spec = importlib.util.spec_from_file_location("evaluate_issue25_clean_split", SCRIPT_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_compute_metrics_matches_expected_formulas():
    mod = _load_module()
    rows = [
        {"file": "a", "true": "toc_do_50", "pred": "toc_do_50"},
        {"file": "b", "true": "toc_do_50", "pred": "toc_do_40"},
        {"file": "c", "true": "background", "pred": "background"},
        {"file": "d", "true": "background", "pred": "toc_do_50"},
    ]
    res = mod.compute_classification_metrics(rows, ["toc_do_50", "background"])
    assert res["samples"] == 4
    assert res["top1_accuracy"] == pytest.approx(0.5)
    assert res["background_false_alarm_rate"] == pytest.approx(0.5)
    assert res["signs_missed_as_background_rate"] == pytest.approx(0.0)
    assert res["predicted_into_missing_classes"] == 1
    # toc_do_50: TP=1, FP=1, FN=1 -> F1=0.5; background: TP=1, FP=0, FN=1 -> P=1, R=0.5 -> F1=2/3
    assert res["macro_f1"] == pytest.approx((0.5 + 2.0 / 3.0) / 2.0)


def test_real_repo_clean_split_evaluation_and_sklearn_parity():
    mod = _load_module()
    result = mod.run_evaluation(REPO_ROOT, out_md=None, out_json=None)

    test_split = result["splits"]["test"]
    val_split = result["splits"]["val"]
    assert test_split["clean_samples"] == 235
    assert val_split["clean_samples"] == 332
    assert test_split["present_class_ids"] == [0, 2, 3, 4, 7, 8, 10]
    assert val_split["present_class_ids"] == [0, 2, 4, 5, 6, 7, 8, 9, 10]

    # FP32 full split must match committed roi_classifier_metrics.json exactly
    fp32_val_full = val_split["models"]["fp32"]["full_all_11_classes"]
    fp32_test_full = test_split["models"]["fp32"]["full_all_11_classes"]
    assert fp32_val_full["top1_accuracy"] == pytest.approx(0.8804258804258804)
    assert fp32_val_full["macro_f1"] == pytest.approx(0.8716789712849914)
    assert fp32_test_full["top1_accuracy"] == pytest.approx(0.8189368770764119)
    assert fp32_test_full["macro_f1"] == pytest.approx(0.7736591066162642)

    # Cross-check against sklearn if installed
    sklearn_metrics = pytest.importorskip("sklearn.metrics")
    for split in ("val", "test"):
        clean_map, _ = mod.load_clean_roi_map(
            REPO_ROOT / f"01_dataset/audit/issue25/clean_{split}.csv"
        )
        present = result["splits"][split]["present_classes"]
        for mkey, rel in (
            ("fp32", f"03_models_benchmark/roi_classifier/roi_classifier_predictions_{split}.csv"),
            ("int8", f"04_tinyml_optimization/roi_classifier_int8_predictions_{split}.csv"),
        ):
            full_rows = mod.load_predictions(REPO_ROOT / rel)
            clean_rows = [r for r in full_rows if r["file"] in clean_map]
            sk_full = sklearn_metrics.f1_score(
                [r["true"] for r in full_rows],
                [r["pred"] for r in full_rows],
                labels=present,
                average="macro",
                zero_division=0,
            )
            sk_clean = sklearn_metrics.f1_score(
                [r["true"] for r in clean_rows],
                [r["pred"] for r in clean_rows],
                labels=present,
                average="macro",
                zero_division=0,
            )
            assert result["splits"][split]["models"][mkey]["full_same_present_labels"]["macro_f1"] == pytest.approx(sk_full)
            assert result["splits"][split]["models"][mkey]["clean"]["macro_f1"] == pytest.approx(sk_clean)
