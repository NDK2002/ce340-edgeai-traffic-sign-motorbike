"""Chấm ROI Classifier INT8 (đã đóng băng) trên tập kiểm tra ngoài tạo bởi
``01_dataset/tools/build_external_roi_test.py``.

    python 03_models_benchmark/roi/evaluate_external_roi.py \
        --model <đường dẫn>/roi_classifier_model_int8.tflite \
        --crops 01_dataset/external_roi/jbfbz \
        --out 03_models_benchmark/comparison/external_jbfbz

Quy tắc: không chỉnh checkpoint/ngưỡng theo tập này; argmax trực tiếp (chưa áp luật cảnh báo 3 khung),
tiền xử lý giống ``quantize_real_model.py``: PIL RGB -> resize -> x/127.5 - 1 -> lượng tử theo input.
Đầu ra:
    predictions.csv  cùng cột với roi_classifier_int8_predictions_{val,test}.csv (+ split, augmented, group)
    summary.md       recall theo lớp, tách ảnh sạch (valid/test của nguồn) và ảnh train đã augment,
                     số cụm cảnh độc lập, tỉ lệ nền bị nhận nhầm thành biển (báo nhầm)
"""

from __future__ import annotations

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import numpy as np

CLASS_NAMES = [
    "cam_di_nguoc_chieu", "cam_re_trai", "cam_re_phai", "cam_quay_dau", "cam_xe_mo_to",
    "vong_xuyen", "toc_do_40", "toc_do_50", "toc_do_60", "di_cham", "background",
]
BACKGROUND = "background"


def load_interpreter(model: Path):
    for module, attr in (("ai_edge_litert.interpreter", "Interpreter"),
                         ("tflite_runtime.interpreter", "Interpreter"),
                         ("tensorflow.lite", "Interpreter")):
        try:
            cls = getattr(__import__(module, fromlist=[attr]), attr)
        except ImportError:
            continue
        interpreter = cls(model_path=str(model))
        interpreter.allocate_tensors()
        return interpreter
    raise SystemExit("Cần ai-edge-litert, tflite-runtime hoặc tensorflow để chạy .tflite")


def _read_rgb(path: Path, size: int) -> np.ndarray:
    """PIL như quantize_real_model.py; không có PIL thì dùng OpenCV (crop đã đúng cỡ nên resize là no-op)."""
    try:
        from PIL import Image
    except ImportError:
        import cv2

        bgr = cv2.imdecode(np.fromfile(str(path), dtype=np.uint8), cv2.IMREAD_COLOR)
        if bgr.shape[:2] != (size, size):
            bgr = cv2.resize(bgr, (size, size), interpolation=cv2.INTER_LINEAR)
        return cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    with Image.open(path) as img:
        return np.asarray(img.convert("RGB").resize((size, size)))


def preprocess(path: Path, size: int, scale: float, zero_point: int, dtype) -> np.ndarray:
    arr = _read_rgb(path, size).astype(np.float32) / 127.5 - 1.0
    if dtype == np.float32:
        return arr[None]
    info = np.iinfo(dtype)
    return np.clip(np.round(arr / scale) + zero_point, info.min, info.max).astype(dtype)[None]


def predict(interpreter, image: np.ndarray) -> np.ndarray:
    inp = interpreter.get_input_details()[0]
    out = interpreter.get_output_details()[0]
    interpreter.set_tensor(inp["index"], image)
    interpreter.invoke()
    raw = interpreter.get_tensor(out["index"])[0]
    scale, zero_point = out["quantization"]
    return (raw.astype(np.float32) - zero_point) * scale if scale else raw.astype(np.float32)


def summarize(rows: list[dict], model: Path, sha: str, crops: Path) -> str:
    def block(subset: list[dict], title: str) -> list[str]:
        lines = [f"### {title}", "",
                 "| Lớp | Crop | Đúng | Recall | Cụm cảnh | Nhầm nhiều nhất |",
                 "| :--- | ---: | ---: | ---: | ---: | :--- |"]
        by_class = defaultdict(list)
        for r in subset:
            by_class[r["true"]].append(r)
        total = correct = 0
        for name in CLASS_NAMES:
            items = by_class.get(name)
            if not items:
                continue
            ok = sum(r["pred"] == r["true"] for r in items)
            if name != BACKGROUND:
                total += len(items)
                correct += ok
            wrong = Counter(r["pred"] for r in items if r["pred"] != r["true"]).most_common(2)
            wrong_text = ", ".join(f"`{k}` {v}" for k, v in wrong) or "-"
            groups = len({r["group"] for r in items})
            lines.append(f"| `{name}` | {len(items)} | {ok} | {ok / len(items):.1%} | {groups} | {wrong_text} |")
        if total:
            lines.append(f"| **Tổng lớp biển (không tính nền)** | **{total}** | **{correct}** "
                         f"| **{correct / total:.1%}** | | |")
        bg = by_class.get(BACKGROUND, [])
        if bg:
            alarms = sum(r["pred"] != BACKGROUND for r in bg)
            lines += ["", f"Nền bị nhận thành biển (báo nhầm nếu qua luật 3 khung): **{alarms}/{len(bg)}** "
                          f"({alarms / len(bg):.1%}). Theo lớp nguồn:", ""]
            by_source = defaultdict(list)
            for r in bg:
                by_source[r["source_class"]].append(r)
            for source, items in sorted(by_source.items()):
                wrong = Counter(r["pred"] for r in items if r["pred"] != BACKGROUND)
                top = ", ".join(f"`{k}` {v}" for k, v in wrong.most_common(2)) or "-"
                lines.append(f"- `{source}`: {sum(wrong.values())}/{len(items)} nhận thành biển ({top})")
        return lines + [""]

    clean = [r for r in rows if r["augmented"] == "0"]
    aug = [r for r in rows if r["augmented"] == "1"]
    out = [
        "# ROI Classifier INT8 trên tập kiểm tra ngoài",
        "",
        f"- Ngày chạy: `{date.today().isoformat()}`",
        f"- Model: `{model.name}` (SHA-256 `{sha[:8]}...`), argmax trực tiếp, chưa áp luật cảnh báo 3 khung.",
        f"- Crop: `{crops.as_posix()}` (`manifest.csv`), 1 crop cho mỗi biển của mỗi ảnh gốc.",
        "- **Ảnh sạch** = valid/test của nguồn (không augment). **Ảnh train** = bản train của nguồn,"
        " đã bị Roboflow thêm nhiễu/mờ/đổi sáng; chọn bản ít nhiễu nhất nhưng vẫn khác ảnh thật.",
        "- Mọi ảnh nguồn đã qua *auto-contrast* của Roboflow, khác ảnh camera thật.",
        "",
    ]
    out += block(clean, f"Ảnh sạch ({len(clean)} crop) - số chính")
    out += block(aug, f"Ảnh train đã augment ({len(aug)} crop) - tham khảo")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--crops", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)

    interpreter = load_interpreter(args.model)
    inp = interpreter.get_input_details()[0]
    size = int(inp["shape"][1])
    scale, zero_point = inp["quantization"]
    sha = hashlib.sha256(args.model.read_bytes()).hexdigest()

    manifest = list(csv.DictReader((args.crops / "manifest.csv").open(encoding="utf-8")))
    rows = []
    for item in manifest:
        probs = predict(interpreter, preprocess(args.crops / item["file"], size, scale, zero_point, inp["dtype"]))
        top = np.argsort(probs)[::-1][:2]
        rows.append({
            "file": item["file"], "true": item["class_name"], "pred": CLASS_NAMES[top[0]],
            "conf": f"{probs[top[0]]:.6f}", "pred2": CLASS_NAMES[top[1]], "conf2": f"{probs[top[1]]:.6f}",
            "source_class": item["source_class"], "split": item["split"],
            "augmented": item["augmented"], "group": item["group"],
        })

    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out / "predictions.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (args.out / "summary.md").write_text(summarize(rows, args.model, sha, args.crops), encoding="utf-8")
    print(f"{len(rows)} crop -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
