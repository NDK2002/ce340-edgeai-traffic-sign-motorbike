"""Bằng chứng cho phần nén Full INT8 của ROI Classifier 11 lớp.

Script làm 3 việc, đều từ file có sẵn trong repo (không train, không chỉnh ngưỡng):

1. Phân rã kích thước file .tflite INT8: trọng số int8, bias int32, tham số
   lượng tử per-channel, phần đồ thị FlatBuffer. Trả lời câu hỏi
   "vì sao INT8 là 0,99 MB mà không nhỏ đúng 4 lần so với FP32 2,75 MB".
2. Tính lại Top-1 và Macro-F1 của FP32 và INT8 trên val/test từ 2 bộ CSV
   dự đoán từng crop, để mọi số trên slide mở lại được bằng 1 lệnh.
3. Vẽ confusion matrix FP32 và INT8 trên test (đếm và chuẩn hóa theo hàng).

Cách chạy (từ thư mục gốc repo):

    pip install tflite matplotlib numpy
    python 04_tinyml_optimization/roi_int8_evidence.py \
        --tflite "Nộp đồ án cuối kỳ/03 Sản phẩm/02 Mã nguồn/AI_TinyML/04_tinyml_optimization/traffic_sign_model_int8.tflite"

Đầu ra:
    04_tinyml_optimization/roi_int8_evidence.json
    04_tinyml_optimization/figures/roi_confusion_test_fp32_vs_int8.png
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OPT = ROOT / "04_tinyml_optimization"
FP32_DIR = ROOT / "03_models_benchmark" / "roi_classifier"

CLASSES = [
    "cam_di_nguoc_chieu", "cam_re_trai", "cam_re_phai", "cam_quay_dau",
    "cam_xe_mo_to", "vong_xuyen", "toc_do_40", "toc_do_50", "toc_do_60",
    "di_cham", "background",
]
SHORT = [
    "P.102", "P.123a", "P.123b", "P.124a", "P.104*", "R.303",
    "40", "50", "60", "W.245", "nền",
]


# --------------------------------------------------------------------------- #
# 1. Phân rã kích thước .tflite
# --------------------------------------------------------------------------- #
def tflite_breakdown(path: Path) -> dict:
    import tflite  # pip install tflite (chỉ đọc schema FlatBuffer, không cần TF)

    buf = path.read_bytes()
    model = tflite.Model.GetRootAsModel(buf, 0)
    graph = model.Subgraphs(0)
    names = {tflite.TensorType.INT8: "int8", tflite.TensorType.INT32: "int32",
             tflite.TensorType.FLOAT32: "float32"}
    data_bytes: dict[str, int] = {}
    elements: dict[str, int] = {}
    q_channels = 0
    q_bytes = 0
    seen_buffers: set[int] = set()
    for i in range(graph.TensorsLength()):
        t = graph.Tensors(i)
        q = t.Quantization()
        if q is not None:
            q_channels += q.ScaleLength()
            # TFLite lưu scale là float32 (4 B) và zero_point là int64 (8 B)
            q_bytes += q.ScaleLength() * 4 + q.ZeroPointLength() * 8
        buf_idx = t.Buffer()
        if buf_idx in seen_buffers:
            continue
        b = model.Buffers(buf_idx)
        if b is None or b.DataLength() == 0:
            continue
        seen_buffers.add(buf_idx)
        k = names.get(t.Type(), str(t.Type()))
        data_bytes[k] = data_bytes.get(k, 0) + b.DataLength()
        elements[k] = elements.get(k, 0) + b.DataLength() // (1 if k == "int8" else 4)

    params = elements.get("int8", 0) + elements.get("int32", 0)
    other = len(buf) - sum(data_bytes.values()) - q_bytes
    return {
        "file": str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
        "sha256": hashlib.sha256(buf).hexdigest(),
        "file_bytes": len(buf),
        "int8_weights": {"count": elements.get("int8", 0), "bytes": data_bytes.get("int8", 0)},
        "int32_bias": {"count": elements.get("int32", 0), "bytes": data_bytes.get("int32", 0)},
        "per_channel_quant_params": {"channels": q_channels, "bytes": q_bytes},
        "graph_and_metadata_bytes": other,
        "total_params": params,
        "fp32_equivalent_weight_bytes": params * 4,
        "weights_only_ratio_fp32_over_int8":
            round(params * 4 / (data_bytes.get("int8", 0) + data_bytes.get("int32", 0)), 2),
    }


# --------------------------------------------------------------------------- #
# 2. Chỉ số từ CSV dự đoán
# --------------------------------------------------------------------------- #
def load_preds(path: Path) -> tuple[list[str], list[str]]:
    with path.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return [r["true"] for r in rows], [r["pred"] for r in rows]


def confusion(y_true: list[str], y_pred: list[str]) -> np.ndarray:
    idx = {c: i for i, c in enumerate(CLASSES)}
    cm = np.zeros((len(CLASSES), len(CLASSES)), dtype=int)
    for t, p in zip(y_true, y_pred):
        cm[idx[t], idx[p]] += 1
    return cm


def metrics(cm: np.ndarray) -> dict:
    """Top-1 = tổng đường chéo / tổng.
    Macro-F1 = trung bình cộng F1 của các lớp CÓ MẶT trong tập (support > 0)."""
    tp = np.diag(cm).astype(float)
    support = cm.sum(axis=1)
    pred_n = cm.sum(axis=0)
    prec = np.divide(tp, pred_n, out=np.zeros_like(tp), where=pred_n > 0)
    rec = np.divide(tp, support, out=np.zeros_like(tp), where=support > 0)
    f1 = np.divide(2 * prec * rec, prec + rec, out=np.zeros_like(tp), where=(prec + rec) > 0)
    present = support > 0
    return {
        "n": int(cm.sum()),
        "top1_pct": round(100 * tp.sum() / cm.sum(), 2),
        "macro_f1_pct": round(100 * f1[present].mean(), 2),
        "classes_present": int(present.sum()),
        "per_class_f1_pct": {c: round(100 * v, 1) for c, v, p in zip(CLASSES, f1, present) if p},
    }


def plot(cm_fp: np.ndarray, cm_q: np.ndarray, m_fp: dict, m_q: dict, out: Path,
         fs: float = 1.0, figsize: tuple = (13, 5.6)) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=figsize, constrained_layout=True)
    for ax, cm, m, title in ((axes[0], cm_fp, m_fp, "FP32"), (axes[1], cm_q, m_q, "Full INT8")):
        norm = cm / np.maximum(cm.sum(axis=1, keepdims=True), 1)
        ax.imshow(norm, cmap="Blues", vmin=0, vmax=1)
        for i in range(len(CLASSES)):
            for j in range(len(CLASSES)):
                if cm[i, j]:
                    ax.text(j, i, cm[i, j], ha="center", va="center", fontsize=8 * fs,
                            color="white" if norm[i, j] > 0.55 else "black")
        ax.set_xticks(range(len(SHORT)), SHORT, rotation=45, ha="right", fontsize=9 * fs)
        ax.set_yticks(range(len(SHORT)), SHORT, fontsize=9 * fs)
        ax.set_xlabel("Dự đoán", fontsize=10 * fs)
        ax.set_ylabel("Nhãn đúng", fontsize=10 * fs)
        ax.set_title(f"{title}: Top-1 {m['top1_pct']:.2f}% · Macro-F1 {m['macro_f1_pct']:.2f}%"
                     f"  (n = {m['n']})", fontsize=11 * fs)
    fig.suptitle("ROI Classifier 11 lớp, tập test đầy đủ (602 crop). Ô = số crop, màu = tỉ lệ theo hàng",
                 fontsize=12 * fs)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=150)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tflite", type=Path, default=OPT / "traffic_sign_model_int8.tflite")
    ap.add_argument("--fp32-tflite-bytes", type=int, default=2_880_452,
                    help="Kích thước FP32 .tflite (roi_classifier_model_int8.json: fp32_tflite_bytes)")
    ap.add_argument("--out-json", type=Path, default=OPT / "roi_int8_evidence.json")
    ap.add_argument("--out-png", type=Path, default=OPT / "figures" / "roi_confusion_test_fp32_vs_int8.png")
    args = ap.parse_args()

    tfl = args.tflite if args.tflite.is_absolute() else ROOT / args.tflite
    result: dict = {}
    if tfl.exists():
        bd = tflite_breakdown(tfl)
        bd["fp32_tflite_bytes"] = args.fp32_tflite_bytes
        bd["reduction_vs_fp32_tflite_pct"] = round(100 * (1 - bd["file_bytes"] / args.fp32_tflite_bytes), 2)
        result["size_breakdown"] = bd
    else:
        print(f"[bỏ qua] không thấy {tfl}; truyền --tflite để phân rã kích thước")

    cms = {}
    for split in ("val", "test"):
        cm_fp = confusion(*load_preds(FP32_DIR / f"roi_classifier_predictions_{split}.csv"))
        cm_q = confusion(*load_preds(OPT / f"roi_classifier_int8_predictions_{split}.csv"))
        m_fp, m_q = metrics(cm_fp), metrics(cm_q)
        result[split] = {
            "fp32": m_fp, "int8": m_q,
            "delta_top1_pp": round(m_q["top1_pct"] - m_fp["top1_pct"], 2),
            "delta_macro_f1_pp": round(m_q["macro_f1_pct"] - m_fp["macro_f1_pct"], 2),
        }
        cms[split] = (cm_fp, cm_q, m_fp, m_q)

    plot(*cms["test"], args.out_png)
    # Bản chữ to để chèn slide phụ lục
    plot(*cms["test"], args.out_png.with_name(args.out_png.stem + "_slide.png"), fs=1.35, figsize=(13, 5.4))
    args.out_json.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    if "size_breakdown" in result:
        b = result["size_breakdown"]
        print(f"File INT8 {b['file_bytes']:,} B = trọng số int8 {b['int8_weights']['bytes']:,} B"
              f" + bias int32 {b['int32_bias']['bytes']:,} B"
              f" + tham số lượng tử per-channel {b['per_channel_quant_params']['bytes']:,} B"
              f" ({b['per_channel_quant_params']['channels']:,} kênh)"
              f" + đồ thị/metadata {b['graph_and_metadata_bytes']:,} B")
        print(f"Tổng tham số {b['total_params']:,}; riêng phần trọng số nhỏ hơn FP32 "
              f"{b['weights_only_ratio_fp32_over_int8']}x; cả file giảm {b['reduction_vs_fp32_tflite_pct']}% so với FP32 .tflite")
    for split in ("val", "test"):
        r = result[split]
        print(f"{split}: FP32 {r['fp32']['top1_pct']}% / {r['fp32']['macro_f1_pct']}%  ->  "
              f"INT8 {r['int8']['top1_pct']}% / {r['int8']['macro_f1_pct']}%  "
              f"(Δ {r['delta_top1_pp']} / {r['delta_macro_f1_pp']} pp)")
    print(f"Đã ghi {args.out_json.relative_to(ROOT)} và {args.out_png.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
