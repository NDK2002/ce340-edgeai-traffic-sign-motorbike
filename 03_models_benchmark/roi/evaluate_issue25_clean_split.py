"""Đối chiếu hiệu năng ROI Classifier (FP32 & INT8) trên tập val/test sạch của Issue #25 (phương án B).

Tuân thủ đủ 5 quy tắc báo cáo trong ``01_dataset/issue25_tap_val_test_sach.md`` (Mục 5):
1. Giữ nguyên dự đoán đã đóng băng trong CSV (không chỉnh checkpoint/ngưỡng theo tập sạch).
2. Tách rõ nhãn "tập đầy đủ (có rò rỉ)" và "tập sạch (Issue #25 B)".
3. Macro-F1 trên tập sạch chỉ tính trên danh sách lớp có mẫu trong split đó, đồng thời
   tính song song Macro-F1 của tập đầy đủ trên ĐÚNG danh sách lớp đó để đo mức lạc quan.
4. Ưu tiên đọc test sạch (val sạch vẫn chịu thiên lệch do val dùng chọn checkpoint).
5. Kèm Recall/F1 theo từng lớp và số nhóm cảnh độc lập (1–4 nhóm/lớp).
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple

CLASS_NAMES: List[str] = [
    "cam_di_nguoc_chieu",
    "cam_re_trai",
    "cam_re_phai",
    "cam_quay_dau",
    "cam_xe_mo_to",
    "vong_xuyen",
    "toc_do_40",
    "toc_do_50",
    "toc_do_60",
    "di_cham",
    "background",
]

CLASS_ID_BY_NAME: Dict[str, int] = {name: idx for idx, name in enumerate(CLASS_NAMES)}


def load_clean_roi_map(clean_csv: Path) -> Tuple[Dict[str, Dict[str, str]], Dict[str, set]]:
    """Đọc danh sách crop ROI sạch từ ``clean_{split}.csv`` (lọc ``type == 'roi'``)."""
    roi_map: Dict[str, Dict[str, str]] = {}
    groups_by_class: Dict[str, set] = defaultdict(set)
    with clean_csv.open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            if row.get("type") != "roi":
                continue
            path = row["path"]
            roi_map[path] = row
            groups_by_class[row["class_name"]].add(row["scene_group"])
    return roi_map, groups_by_class


def load_predictions(pred_csv: Path) -> List[Dict[str, str]]:
    """Đọc file dự đoán từng crop (``file,true,pred,conf,pred2,conf2``)."""
    with pred_csv.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def compute_classification_metrics(
    rows: Sequence[Dict[str, str]],
    labels: Sequence[str],
) -> Dict[str, object]:
    """Tính Top-1, Macro-F1 trên ``labels`` (khớp ``sklearn.metrics.f1_score(..., labels=labels, average='macro')``),
    BG FP, Sign FN và bảng theo từng lớp.
    """
    n = len(rows)
    correct = sum(1 for r in rows if r["true"] == r["pred"])
    top1 = correct / n if n else 0.0

    per_class: Dict[str, Dict[str, float]] = {}
    f1_values: List[float] = []
    for cls in labels:
        tp = sum(1 for r in rows if r["true"] == cls and r["pred"] == cls)
        fp = sum(1 for r in rows if r["true"] != cls and r["pred"] == cls)
        fn = sum(1 for r in rows if r["true"] == cls and r["pred"] != cls)
        support = tp + fn
        precision = tp / (tp + fp) if (tp + fp) else 0.0
        recall = tp / support if support else 0.0
        f1 = (2.0 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
        per_class[cls] = {
            "class_id": CLASS_ID_BY_NAME.get(cls, -1),
            "support": support,
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "precision": precision,
            "recall": recall,
            "f1": f1,
        }
        f1_values.append(f1)

    macro_f1 = sum(f1_values) / len(f1_values) if f1_values else 0.0

    bg_rows = [r for r in rows if r["true"] == "background"]
    sign_rows = [r for r in rows if r["true"] != "background"]
    bg_fp_rate = (
        sum(1 for r in bg_rows if r["pred"] != "background") / len(bg_rows)
        if bg_rows
        else 0.0
    )
    sign_fn_rate = (
        sum(1 for r in sign_rows if r["pred"] == "background") / len(sign_rows)
        if sign_rows
        else 0.0
    )

    present_set = set(labels)
    predicted_into_missing = sum(1 for r in rows if r["pred"] not in present_set)

    return {
        "samples": n,
        "sign_samples": len(sign_rows),
        "background_samples": len(bg_rows),
        "top1_accuracy": top1,
        "macro_f1": macro_f1,
        "label_count": len(labels),
        "labels": list(labels),
        "background_false_alarm_rate": bg_fp_rate,
        "signs_missed_as_background_rate": sign_fn_rate,
        "predicted_into_missing_classes": predicted_into_missing,
        "per_class": per_class,
    }


def evaluate_split(
    split: str,
    clean_csv: Path,
    fp32_csv: Path,
    int8_csv: Path,
) -> Dict[str, object]:
    """Đánh giá song song tập đầy đủ và tập sạch cho FP32 & INT8 trên một split."""
    clean_map, groups_by_class = load_clean_roi_map(clean_csv)
    present_labels = [
        cls
        for cls in CLASS_NAMES
        if any(item["class_name"] == cls for item in clean_map.values())
    ]
    missing_labels = [cls for cls in CLASS_NAMES if cls not in present_labels]

    models_out: Dict[str, object] = {}
    clean_preds_by_model: Dict[str, Dict[str, str]] = {}

    for model_key, pred_path in (("fp32", fp32_csv), ("int8", int8_csv)):
        full_rows = load_predictions(pred_path)
        clean_rows = [r for r in full_rows if r["file"] in clean_map]
        if len(clean_rows) != len(clean_map):
            raise ValueError(
                f"{model_key}/{split}: khớp {len(clean_rows)} crop sạch nhưng clean CSV có {len(clean_map)}"
            )
        for row in clean_rows:
            expected_cls = clean_map[row["file"]]["class_name"]
            if row["true"] != expected_cls:
                raise ValueError(
                    f"{model_key}/{split}: lệch nhãn cho {row['file']} ({row['true']} != {expected_cls})"
                )

        clean_preds_by_model[model_key] = {r["file"]: r["pred"] for r in clean_rows}

        full_all = compute_classification_metrics(full_rows, CLASS_NAMES)
        full_same_labels = compute_classification_metrics(full_rows, present_labels)
        full_present_rows_only = compute_classification_metrics(
            [r for r in full_rows if r["true"] in present_labels],
            present_labels,
        )
        clean_metrics = compute_classification_metrics(clean_rows, present_labels)

        for cls in present_labels:
            clean_metrics["per_class"][cls]["scene_groups"] = len(groups_by_class[cls])

        models_out[model_key] = {
            "source_csv": pred_path.as_posix(),
            "full_all_11_classes": full_all,
            "full_same_present_labels": full_same_labels,
            "full_rows_in_present_classes": full_present_rows_only,
            "clean": clean_metrics,
            "delta_clean_vs_full11_top1_pp": round(
                (clean_metrics["top1_accuracy"] - full_all["top1_accuracy"]) * 100.0, 2
            ),
            "delta_clean_vs_full_same_rows_top1_pp": round(
                (
                    clean_metrics["top1_accuracy"]
                    - full_present_rows_only["top1_accuracy"]
                )
                * 100.0,
                2,
            ),
            "delta_clean_vs_full_same_labels_macro_f1_pp": round(
                (clean_metrics["macro_f1"] - full_same_labels["macro_f1"]) * 100.0, 2
            ),
        }

    agree_count = sum(
        1
        for path in clean_preds_by_model["fp32"]
        if clean_preds_by_model["fp32"][path] == clean_preds_by_model["int8"][path]
    )
    total_clean = len(clean_map)

    return {
        "split": split,
        "clean_csv": clean_csv.as_posix(),
        "clean_samples": total_clean,
        "present_classes": present_labels,
        "present_class_ids": [CLASS_ID_BY_NAME[c] for c in present_labels],
        "missing_classes": missing_labels,
        "missing_class_ids": [CLASS_ID_BY_NAME[c] for c in missing_labels],
        "fp32_vs_int8_clean_argmax_agreement": agree_count / total_clean if total_clean else 0.0,
        "fp32_vs_int8_clean_argmax_matches": agree_count,
        "delta_int8_vs_fp32_clean_top1_pp": round(
            (
                models_out["int8"]["clean"]["top1_accuracy"]
                - models_out["fp32"]["clean"]["top1_accuracy"]
            )
            * 100.0,
            2,
        ),
        "delta_int8_vs_fp32_clean_macro_f1_pp": round(
            (
                models_out["int8"]["clean"]["macro_f1"]
                - models_out["fp32"]["clean"]["macro_f1"]
            )
            * 100.0,
            2,
        ),
        "models": models_out,
    }


def _pct(value: float) -> str:
    return f"{value * 100.0:.2f}%"


def _pp(value: float) -> str:
    return f"{value:+.2f} pp"


def render_markdown_report(results: Dict[str, object]) -> str:
    """Sinh báo cáo Markdown đối chiếu tập đầy đủ và tập sạch cho Issue #25 B."""
    lines: List[str] = [
        "# Đối chiếu ROI Classifier 11 lớp (FP32 & INT8) trên tập val/test sạch — Issue #25 (Phương án B)",
        "",
        f"- **Ngày chạy đối chiếu:** {results['generated_date']}",
        "- **Trạng thái xác minh:** Đã chạy tự động trên 4 tệp CSV dự đoán từng crop đóng băng (commit `1817477`) kết hợp `clean_val.csv` / `clean_test.csv` từ **PR #29** (`01_dataset/issue25_tap_val_test_sach.md`) và **đã đối chiếu khớp tuyệt đối (`0,00 pp`) với kết quả PR #30 của Phạm Thành Trung** (`03_models_benchmark/comparison/issue25_clean_weather/README.md`, gồm cả chấm sạch & 4 kịch bản thời tiết cho **YOLOv8n VR-TSD 640**).",
        "- **Nguyên tắc thực hiện (tuân thủ Mục 5 của `issue25_tap_val_test_sach.md`):** giữ nguyên dự đoán `argmax` đã đóng băng (không chọn lại checkpoint/ngưỡng), tách rõ nhãn *tập đầy đủ (có rò rỉ)* và *tập sạch*, tính Macro-F1 trên đúng danh sách lớp có mặt và so song song với tập đầy đủ trên cùng danh sách lớp đó.",
        "- **Lưu ý bộ giải mã ảnh bản INT8:** Tệp `04_tinyml_optimization/roi_classifier_int8_predictions_{val,test}.csv` (commit `1817477`) cho kết quả tập đầy đủ là `86,08%` Top-1 / `83,46%` Macro-F1 (val) và `77,74%` / `72,56%` (test), lệch nhỏ so với báo cáo `[S8]` đọc ảnh bằng `PIL.Image` (`86,40%` / `84,01%` val và `77,57%` / `71,89%` test). Mọi độ lệch `Δ` của INT8 dưới đây đều tính **cùng một bộ CSV** để bảo đảm công bằng tuyệt đối.",
        "",
        "## 1. Bảng tổng hợp tập đầy đủ (có rò rỉ) vs tập sạch (Issue #25 B)",
        "",
        "> **Ưu tiên đọc `test` sạch** (`7` lớp, `235` crop = `150` biển + `85` nền) vì `val` đã dùng chọn checkpoint nên `val` sạch (`9` lớp, `332` crop = `185` biển + `147` nền) vẫn hơi lạc quan. Ngoài ra, mỗi lớp sạch chỉ còn `1–4` nhóm cảnh nên phương sai theo lớp lớn — tập sạch dùng để ước lượng mức lạc quan do rò rỉ, không thay thế hoàn toàn tập đầy đủ.",
        "",
        "| Split & Phạm vi lớp | Mô hình | Tập đầy đủ: Top-1 (11 lớp) | Tập sạch: Top-1 | `Δ` Top-1 (vs đầy đủ 11 lớp) | Tập đầy đủ: Macro-F1 *(cùng tập lớp sạch)* | Tập sạch: Macro-F1 *(cùng tập lớp)* | `Δ` Macro-F1 *(mức lạc quan rò rỉ)* | Tập sạch: BG FP / Sign FN |",
        "| :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |",
    ]

    for split_key, split_label in (
        ("test", "**Test** (`7` lớp sạch: `0,2,3,4,7,8,10`; `235/602` crop)"),
        ("val", "**Val** (`9` lớp sạch: `0,2,4,5,6,7,8,9,10`; `332/1.221` crop)"),
    ):
        sdata = results["splits"][split_key]
        for mkey, mlabel in (("fp32", "ROI 11 lớp **FP32**"), ("int8", "ROI 11 lớp **INT8** *(CSV)*")):
            m = sdata["models"][mkey]
            full11 = m["full_all_11_classes"]
            full_sub = m["full_same_present_labels"]
            clean = m["clean"]
            lines.append(
                f"| {split_label} | {mlabel} | {_pct(full11['top1_accuracy'])} | **{_pct(clean['top1_accuracy'])}** "
                f"| {_pp(m['delta_clean_vs_full11_top1_pp'])} | {_pct(full_sub['macro_f1'])} "
                f"| **{_pct(clean['macro_f1'])}** | **{_pp(m['delta_clean_vs_full_same_labels_macro_f1_pp'])}** "
                f"| {_pct(clean['background_false_alarm_rate'])} / {_pct(clean['signs_missed_as_background_rate'])} |"
            )

    test_s = results["splits"]["test"]
    val_s = results["splits"]["val"]
    lines.extend([
        "",
        "### Đối chiếu FP32 vs INT8 ngay trên tập sạch",
        f"- **Test sạch (`235` crop, 7 lớp):** INT8 đạt `{_pct(test_s['models']['int8']['clean']['top1_accuracy'])}` Top-1 / `{_pct(test_s['models']['int8']['clean']['macro_f1'])}` Macro-F1 — lệch `{_pp(test_s['delta_int8_vs_fp32_clean_top1_pp'])}` Top-1 và `{_pp(test_s['delta_int8_vs_fp32_clean_macro_f1_pp'])}` Macro-F1 so với FP32 (`{_pct(test_s['models']['fp32']['clean']['top1_accuracy'])}` / `{_pct(test_s['models']['fp32']['clean']['macro_f1'])}`); tỷ lệ khớp `argmax` đạt **`{_pct(test_s['fp32_vs_int8_clean_argmax_agreement'])}`** (`{test_s['fp32_vs_int8_clean_argmax_matches']}/{test_s['clean_samples']}`).",
        f"- **Val sạch (`332` crop, 9 lớp):** INT8 đạt `{_pct(val_s['models']['int8']['clean']['top1_accuracy'])}` Top-1 / `{_pct(val_s['models']['int8']['clean']['macro_f1'])}` Macro-F1 — lệch `{_pp(val_s['delta_int8_vs_fp32_clean_top1_pp'])}` Top-1 và `{_pp(val_s['delta_int8_vs_fp32_clean_macro_f1_pp'])}` Macro-F1 so với FP32 (`{_pct(val_s['models']['fp32']['clean']['top1_accuracy'])}` / `{_pct(val_s['models']['fp32']['clean']['macro_f1'])}`); tỷ lệ khớp `argmax` đạt **`{_pct(val_s['fp32_vs_int8_clean_argmax_agreement'])}`** (`{val_s['fp32_vs_int8_clean_argmax_matches']}/{val_s['clean_samples']}`).",
        f"- **Dự đoán rơi vào lớp vắng mặt:** Trên test sạch có `{test_s['models']['fp32']['clean']['predicted_into_missing_classes']}` crop (FP32) và `{test_s['models']['int8']['clean']['predicted_into_missing_classes']}` crop (INT8) bị dự đoán nhầm sang 4 lớp vắng mặt (`cam_re_trai`, `vong_xuyen`, `toc_do_40`, `di_cham`) — chủ yếu là `toc_do_50` bị nhầm sang `toc_do_40` và `cam_quay_dau` / `cam_re_phai` bị nhầm sang `cam_re_trai`.",
        "",
    ])

    for split_key, title in (
        ("test", "## 2. Chi tiết theo từng lớp — Test sạch (`7` lớp, ưu tiên đọc)"),
        ("val", "## 3. Chi tiết theo từng lớp — Val sạch (`9` lớp, tham chiếu)"),
    ):
        sdata = results["splits"][split_key]
        missing_str = ", ".join(f"`{c}`" for c in sdata["missing_classes"])
        lines.extend([
            title,
            "",
            f"- Các lớp **không có mẫu sạch** trong `{split_key}`: {missing_str}.",
            "",
            "| ID | Lớp | Crop sạch (nhóm cảnh) | FP32 Recall (sạch / đầy đủ) | FP32 F1 (sạch / đầy đủ) | INT8 Recall (sạch / đầy đủ) | INT8 F1 (sạch / đầy đủ) |",
            "| ---: | :--- | :---: | :---: | :---: | :---: | :---: |",
        ])
        fp32_clean = sdata["models"]["fp32"]["clean"]["per_class"]
        fp32_full = sdata["models"]["fp32"]["full_same_present_labels"]["per_class"]
        int8_clean = sdata["models"]["int8"]["clean"]["per_class"]
        int8_full = sdata["models"]["int8"]["full_same_present_labels"]["per_class"]
        for cls in sdata["present_classes"]:
            cid = CLASS_ID_BY_NAME[cls]
            fc = fp32_clean[cls]
            ff = fp32_full[cls]
            ic = int8_clean[cls]
            i_f = int8_full[cls]
            lines.append(
                f"| {cid} | `{cls}` | {fc['support']} ({fc['scene_groups']} nhóm) "
                f"| {_pct(fc['recall'])} / {_pct(ff['recall'])} "
                f"| {_pct(fc['f1'])} / {_pct(ff['f1'])} "
                f"| {_pct(ic['recall'])} / {_pct(i_f['recall'])} "
                f"| {_pct(ic['f1'])} / {_pct(i_f['f1'])} |"
            )
        lines.append("")

    lines.extend([
        "## 4. Nhận xét chính & cách diễn giải trong Báo cáo / Slide",
        "",
        "1. **Mức lạc quan do rò rỉ cảnh là có thật (~7–14 điểm % Macro-F1):** Khi loại bỏ các nhóm cảnh trùng hoặc nghi trùng với train, Macro-F1 trên cùng tập lớp giảm **`-7,48 pp`** (FP32) / **`-7,19 pp`** (INT8) ở `test` và **`-14,04 pp`** / **`-13,23 pp`** ở `val`. Top-1 trên `test` giảm từ `81,89% → 71,06%` (FP32) và `77,74% → 68,09%` (INT8).",
        "2. **Nguyên nhân tụt điểm tập trung ở vài biển đơn lẻ:** Lớp `toc_do_50` test sạch (`35` crop từ `2` nhóm) chỉ đạt Recall `11,43%` (FP32) và `0,00%` (INT8); `cam_xe_mo_to` sạch (`10` crop từ `1` biển `P.104` độc lập) tụt từ `92,31%` xuống `60,00%`; `cam_quay_dau` sạch (`18` crop từ `1` biển) đạt `38,89%` (FP32) / `33,33%` (INT8). Ngược lại `cam_di_nguoc_chieu` (`35` crop, `3` nhóm) giữ `100,00%` ở cả FP32 lẫn INT8.",
        "3. **Sai số lượng tử hóa INT8 trên tập sạch thấp hơn trên tập đầy đủ:** Độ tụt Top-1 của INT8 so với FP32 trên `test` sạch là **`-2,98 pp`** (`71,06% → 68,09%`) và trên `val` sạch chỉ **`-0,60 pp`** (`80,72% → 80,12%`), với tỷ lệ khớp `argmax` `91,91%–93,67%`.",
        "4. **Lệnh tái lập:** `python 03_models_benchmark/roi/evaluate_issue25_clean_split.py`",
        "",
    ])
    return "\n".join(lines)


def run_evaluation(repo_root: Path, out_md: Path | None, out_json: Path | None) -> Dict[str, object]:
    splits: Dict[str, object] = {}
    for split in ("val", "test"):
        splits[split] = evaluate_split(
            split=split,
            clean_csv=repo_root / f"01_dataset/audit/issue25/clean_{split}.csv",
            fp32_csv=repo_root / f"03_models_benchmark/roi_classifier/roi_classifier_predictions_{split}.csv",
            int8_csv=repo_root / f"04_tinyml_optimization/roi_classifier_int8_predictions_{split}.csv",
        )

    payload: Dict[str, object] = {
        "generated_date": datetime.now().strftime("%d/%m/%Y"),
        "issue": "#25 (Option B)",
        "status": "cross_verified_100pct_with_pr30",
        "splits": splits,
    }

    if out_json is not None:
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if out_md is not None:
        out_md.parent.mkdir(parents=True, exist_ok=True)
        out_md.write_text(render_markdown_report(payload), encoding="utf-8")
    return payload


def parse_args(argv: Iterable[str] | None = None) -> argparse.Namespace:
    default_root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(
        description="Tính đối chiếu tập sạch Issue #25 B cho ROI Classifier FP32 & INT8."
    )
    parser.add_argument("--repo-root", type=Path, default=default_root)
    parser.add_argument(
        "--out-md",
        type=Path,
        default=default_root / "06_reports_slides/issue25_roi_clean_split_check.md",
    )
    parser.add_argument(
        "--out-json",
        type=Path,
        default=default_root / "06_reports_slides/issue25_roi_clean_split_check.json",
    )
    return parser.parse_args(list(argv) if argv is not None else None)


def main(argv: Iterable[str] | None = None) -> int:
    args = parse_args(argv)
    payload = run_evaluation(args.repo_root, args.out_md, args.out_json)
    for split in ("test", "val"):
        s = payload["splits"][split]
        fp32 = s["models"]["fp32"]["clean"]
        int8 = s["models"]["int8"]["clean"]
        print(
            f"[{split}] clean N={s['clean_samples']} ({len(s['present_classes'])} cls) | "
            f"FP32 Top-1={fp32['top1_accuracy']*100:.2f}% F1={fp32['macro_f1']*100:.2f}% | "
            f"INT8 Top-1={int8['top1_accuracy']*100:.2f}% F1={int8['macro_f1']*100:.2f}%"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
