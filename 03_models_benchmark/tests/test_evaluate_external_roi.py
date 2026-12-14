import importlib.util
import sys
from pathlib import Path

import cv2
import numpy as np

SCRIPT = Path(__file__).resolve().parents[1] / "roi" / "evaluate_external_roi.py"
spec = importlib.util.spec_from_file_location("evaluate_external_roi", SCRIPT)
ev = importlib.util.module_from_spec(spec)
sys.modules["evaluate_external_roi"] = ev
spec.loader.exec_module(ev)


def test_preprocess_matches_int8_input_quantization(tmp_path):
    path = tmp_path / "x.png"
    rgb = np.tile(np.array([0, 255, 128], np.uint8), (4, 4, 1))
    cv2.imwrite(str(path), cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))
    # ROI INT8 input: scale 1/127.5, zero_point -1 -> pixel p maps to p - 128
    q = ev.preprocess(path, 4, 0.0078431, -1, np.int8)
    assert q.shape == (1, 4, 4, 3) and q.dtype == np.int8
    assert abs(int(q[0, 0, 0, 0]) - (-128)) <= 1
    assert abs(int(q[0, 0, 0, 1]) - 127) <= 1
    f = ev.preprocess(path, 4, 0.0, 0, np.float32)
    assert f.dtype == np.float32 and -1.0 <= f.min() and f.max() <= 1.0


def _row(true, pred, aug="0", group="v1", source="S"):
    return {"file": "f", "true": true, "pred": pred, "augmented": aug, "group": group, "source_class": source}


def test_summary_splits_clean_and_augmented_and_counts_false_alarms():
    rows = [
        _row("vong_xuyen", "vong_xuyen", group="v1"),
        _row("vong_xuyen", "cam_di_nguoc_chieu", group="v2"),
        _row("background", "cam_quay_dau", source="No U-turn"),
        _row("background", "background", source="No waiting"),
        _row("toc_do_60", "toc_do_60", aug="1"),
    ]
    text = ev.summarize(rows, Path("m.tflite"), "abcdef1234", Path("crops"))
    clean, aug = text.split("### Ảnh train")
    assert "| `vong_xuyen` | 2 | 1 | 50.0% | 2 | `cam_di_nguoc_chieu` 1 |" in clean
    assert "**1/2**" in clean
    assert "| **Tổng lớp biển (không tính nền)** | **2** | **1** | **50.0%** | | |" in clean
    assert "- `No U-turn`: 1/1 nhận thành biển (`cam_quay_dau` 1)" in clean
    assert "toc_do_60" not in clean and "| `toc_do_60` | 1 | 1 | 100.0% |" in aug
