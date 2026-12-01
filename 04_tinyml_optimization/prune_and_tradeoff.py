"""[S6] Structured Pruning (20%-40%) & Pareto Trade-off Analysis for TinyML (CE340).

Hỗ trợ 2 chế độ:
  1. `prune`: Khảo sát độ nhạy Structured Filter Pruning bằng L1-norm filter masking trên Conv2D
     ở các mức cắt tỉa 20%, 30%, 40% để đo mức suy giảm độ chính xác trước khi thu gọn vật lý.
     Lưu ý quan trọng: việc đặt trọng số kênh về 0 chỉ dùng cho bước đo sensitivity; để thực sự
     giảm dung lượng Flash (`.tflite`/`.h`), Tensor Arena và Latency trên ESP32-S3 (`ESP-NN`),
     cần thu nhỏ số kênh vật lý bằng `alpha` (width multiplier) trên MobileNetV2 hoặc
     `torch_pruning` trên YOLO rồi fine-tune và đưa qua `quantize_real_model.py`.
  2. `pareto`: Đọc bảng kết quả benchmark (CSV/JSON) gồm dung lượng (KB), mAP@0.5 (%),
     và độ trễ trên ESP32-S3 (ms), tính tập điểm tối ưu Pareto (Pareto frontier),
     xuất bảng Markdown đối chiếu và vẽ biểu đồ Pareto (`pareto_tradeoff.png`).
"""

from __future__ import annotations

import argparse
import csv
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

os.environ.setdefault("TF_USE_LEGACY_KERAS", "1")


@dataclass(frozen=True)
class TradeoffPoint:
    """Một điểm cấu hình mô hình trong không gian đánh đổi TinyML."""

    variant: str
    model_size_kb: float
    map_05: float
    latency_ms: float
    pruning_ratio: float = 0.0
    quantized: str = "FP32"

    @property
    def fps(self) -> float:
        return 1000.0 / self.latency_ms if self.latency_ms > 0 else 0.0


def compute_pareto_frontier(points: Iterable[TradeoffPoint]) -> list[TradeoffPoint]:
    """Trả về các điểm không bị trội (tối đa mAP@0.5, tối thiểu size_kb & latency_ms)."""
    pts = list(points)
    frontier: list[TradeoffPoint] = []
    for candidate in pts:
        dominated = False
        for other in pts:
            if other == candidate:
                continue
            better_or_equal = (
                other.map_05 >= candidate.map_05
                and other.model_size_kb <= candidate.model_size_kb
                and other.latency_ms <= candidate.latency_ms
            )
            strictly_better = (
                other.map_05 > candidate.map_05
                or other.model_size_kb < candidate.model_size_kb
                or other.latency_ms < candidate.latency_ms
            )
            if better_or_equal and strictly_better:
                dominated = True
                break
        if not dominated:
            frontier.append(candidate)
    return sorted(frontier, key=lambda p: p.model_size_kb)


def load_tradeoff_csv(csv_path: Path) -> list[TradeoffPoint]:
    """Đọc dữ liệu benchmark từ file CSV."""
    points: list[TradeoffPoint] = []
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            points.append(
                TradeoffPoint(
                    variant=row["variant"].strip(),
                    model_size_kb=float(row["model_size_kb"]),
                    map_05=float(row["map_05"]),
                    latency_ms=float(row["latency_ms"]),
                    pruning_ratio=float(row.get("pruning_ratio", 0.0) or 0.0),
                    quantized=str(row.get("quantized", "INT8")).strip(),
                )
            )
    if not points:
        raise ValueError(f"File CSV rỗng: {csv_path}")
    return points


def format_markdown_table(points: list[TradeoffPoint], frontier: set[str]) -> str:
    """Tạo bảng Markdown đối chiếu FP32 / INT8 / Structured Pruning."""
    baseline_size = max(p.model_size_kb for p in points)
    baseline_map = max(p.map_05 for p in points if p.quantized.upper() == "FP32") if any(
        p.quantized.upper() == "FP32" for p in points
    ) else points[0].map_05

    lines = [
        "| Cấu hình mô hình | Định dạng | Tỉ lệ cắt tỉa | Kích thước (KB) | Nén so với FP32 | mAP@0.5 (%) | Suy giảm mAP | Latency (ms) | FPS | Pareto |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for p in points:
        comp_pct = (1.0 - p.model_size_kb / baseline_size) * 100.0 if baseline_size > 0 else 0.0
        map_drop = p.map_05 - baseline_map
        is_pareto = "✅" if p.variant in frontier else "—"
        lines.append(
            f"| `{p.variant}` | {p.quantized} | {p.pruning_ratio * 100:.0f}% | "
            f"{p.model_size_kb:.1f} | {comp_pct:.1f}% | {p.map_05:.2f}% | "
            f"{map_drop:+.2f}% | {p.latency_ms:.1f} | {p.fps:.2f} | {is_pareto} |"
        )
    return "\n".join(lines)


def plot_pareto_chart(points: list[TradeoffPoint], frontier: list[TradeoffPoint], out_png: Path) -> bool:
    """Vẽ biểu đồ Pareto Trade-off (Accuracy vs Model Size vs Latency)."""
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("[WARN] Chưa cài matplotlib; bỏ qua bước vẽ PNG.")
        return False

    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    frontier_names = {p.variant for p in frontier}
    sizes = [p.model_size_kb for p in points]
    maps = [p.map_05 for p in points]
    lats = [p.latency_ms for p in points]

    # Subplot 1: mAP@0.5 vs Model Size
    ax1 = axes[0]
    for p in points:
        marker = "*" if p.variant in frontier_names else "o"
        msize = 140 if p.variant in frontier_names else 70
        ax1.scatter(p.model_size_kb, p.map_05, marker=marker, s=msize, zorder=3)
        ax1.annotate(p.variant, (p.model_size_kb, p.map_05), xytext=(5, 4), textcoords="offset points", fontsize=8)
    f_sorted_size = sorted(frontier, key=lambda p: p.model_size_kb)
    ax1.plot([p.model_size_kb for p in f_sorted_size], [p.map_05 for p in f_sorted_size], "--", color="tab:red", label="Pareto Frontier")
    ax1.set_title("mAP@0.5 vs Model Size (KB)")
    ax1.set_xlabel("Model Size (KB) - nhỏ hơn là tốt")
    ax1.set_ylabel("mAP@0.5 (%) - cao hơn là tốt")
    ax1.grid(True, alpha=0.3)
    ax1.legend()

    # Subplot 2: mAP@0.5 vs Latency
    ax2 = axes[1]
    for p in points:
        marker = "*" if p.variant in frontier_names else "o"
        msize = 140 if p.variant in frontier_names else 70
        ax2.scatter(p.latency_ms, p.map_05, marker=marker, s=msize, zorder=3)
        ax2.annotate(p.variant, (p.latency_ms, p.map_05), xytext=(5, 4), textcoords="offset points", fontsize=8)
    f_sorted_lat = sorted(frontier, key=lambda p: p.latency_ms)
    ax2.plot([p.latency_ms for p in f_sorted_lat], [p.map_05 for p in f_sorted_lat], "--", color="tab:green", label="Pareto Frontier")
    ax2.set_title("mAP@0.5 vs Latency (ms trên ESP32-S3)")
    ax2.set_xlabel("Latency (ms) - nhỏ hơn là tốt")
    ax2.set_ylabel("mAP@0.5 (%) - cao hơn là tốt")
    ax2.grid(True, alpha=0.3)
    ax2.legend()

    fig.suptitle("CE340 TinyML Pareto Trade-off: Accuracy vs Size vs Latency", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(out_png, dpi=180)
    plt.close(fig)
    return True


def run_structured_pruning_keras(model_path: Path, ratios: list[float], out_dir: Path) -> list[dict]:
    """Khảo sát độ nhạy Structured L1-norm Filter Masking (20%-40%) trên model Keras.

    Cơ chế: đặt các filter Conv2D có L1-norm nhỏ nhất về 0 để đo nhanh độ suy giảm mAP
    theo từng tỉ lệ cắt tỉa (sensitivity analysis).
    Lưu ý kỹ thuật cho ESP32-S3: bước masking giữ nguyên shape tensor nên KHÔNG tự giảm
    kích thước `.tflite` hay độ trễ trên ESP-NN; sau khi chọn tỉ lệ phù hợp (ví dụ 20%-30%),
    cần thu nhỏ kênh vật lý bằng `alpha = 1 - ratio` (MobileNetV2) hoặc `torch_pruning`
    (YOLOv8n/YOLOv5u), fine-tune lại rồi mới chạy `quantize_real_model.py`.
    """
    import numpy as np
    import tensorflow as tf

    base_model = tf.keras.models.load_model(str(model_path), compile=False)
    total_params = base_model.count_params()
    out_dir.mkdir(parents=True, exist_ok=True)
    summaries: list[dict] = []

    for ratio in ratios:
        if not 0.0 < ratio < 1.0:
            raise ValueError(f"Tỉ lệ pruning phải trong khoảng (0, 1), nhận: {ratio}")
        cloned = tf.keras.models.clone_model(base_model)
        cloned.set_weights(base_model.get_weights())

        pruned_channels = 0
        total_channels = 0
        for layer in cloned.layers:
            if isinstance(layer, tf.keras.layers.Conv2D) and not isinstance(layer, tf.keras.layers.DepthwiseConv2D):
                weights = layer.get_weights()
                kernel = weights[0]  # shape: (kh, kw, in_c, out_c)
                out_c = kernel.shape[-1]
                n_prune = int(out_c * ratio)
                total_channels += out_c
                if n_prune <= 0 or n_prune >= out_c:
                    continue
                l1_norms = np.sum(np.abs(kernel), axis=(0, 1, 2))
                prune_idx = np.argsort(l1_norms)[:n_prune]
                kernel[:, :, :, prune_idx] = 0.0
                weights[0] = kernel
                if len(weights) > 1:
                    bias = weights[1]
                    bias[prune_idx] = 0.0
                    weights[1] = bias
                layer.set_weights(weights)
                pruned_channels += n_prune

        save_path = out_dir / f"{model_path.stem}_pruned_{int(ratio * 100)}.keras"
        cloned.save(save_path)
        summaries.append(
            {
                "ratio": ratio,
                "saved_model": str(save_path),
                "base_params": int(total_params),
                "pruned_conv_channels": int(pruned_channels),
                "total_conv_channels": int(total_channels),
            }
        )
        print(
            f"[Prune {ratio * 100:.0f}%] Pruned {pruned_channels}/{total_channels} Conv2D channels -> {save_path}"
        )
    return summaries


def _demo_points() -> list[TradeoffPoint]:
    """Dữ liệu mẫu minh họa cấu trúc Pareto khi chưa có kết quả đo thật."""
    return [
        TradeoffPoint("mobilenetv2_fp32", 4200.0, 81.50, 320.0, 0.0, "FP32"),
        TradeoffPoint("mobilenetv2_int8", 1080.0, 80.10, 118.0, 0.0, "INT8"),
        TradeoffPoint("mobilenetv2_prune20_int8", 860.0, 79.40, 96.0, 0.2, "INT8"),
        TradeoffPoint("mobilenetv2_prune30_int8", 740.0, 78.60, 84.0, 0.3, "INT8"),
        TradeoffPoint("mobilenetv2_prune40_int8", 630.0, 75.80, 73.0, 0.4, "INT8"),
    ]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="[S6] Structured Pruning & Pareto Trade-off Analysis")
    sub = parser.add_subparsers(dest="command", required=True)

    p_prune = sub.add_parser("prune", help="Chạy Structured L1 Filter Pruning trên model Keras")
    p_prune.add_argument("--model", type=Path, required=True, help="Đường dẫn file .keras đầu vào")
    p_prune.add_argument(
        "--ratios",
        type=float,
        nargs="+",
        default=[0.2, 0.3, 0.4],
        help="Các mức cắt tỉa cấu trúc (mặc định: 0.2 0.3 0.4)",
    )
    p_prune.add_argument(
        "--out-dir",
        type=Path,
        default=Path("04_tinyml_optimization/pruned_models"),
        help="Thư mục lưu model sau cắt tỉa",
    )

    p_pareto = sub.add_parser("pareto", help="Tính Pareto frontier, xuất bảng Markdown & vẽ biểu đồ")
    p_pareto.add_argument("--csv", type=Path, help="File CSV chứa benchmark thật")
    p_pareto.add_argument("--demo", action="store_true", help="Chạy kiểm thử với dữ liệu minh họa")
    p_pareto.add_argument(
        "--out-png",
        type=Path,
        default=Path("04_tinyml_optimization/pareto_tradeoff.png"),
        help="Đường dẫn ảnh biểu đồ Pareto đầu ra",
    )
    p_pareto.add_argument(
        "--out-json",
        type=Path,
        default=Path("04_tinyml_optimization/pareto_summary.json"),
        help="Đường dẫn JSON tóm tắt Pareto frontier",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.command == "prune":
        summaries = run_structured_pruning_keras(args.model, args.ratios, args.out_dir)
        summary_path = args.out_dir / "pruning_summary.json"
        summary_path.write_text(json.dumps(summaries, indent=2), encoding="utf-8")
        print(f"[Done] Saved pruning summary: {summary_path}")
        return

    if args.demo:
        points = _demo_points()
        print("[INFO] Đang chạy chế độ --demo (số liệu minh họa, không phải số liệu đo thật).")
    elif args.csv:
        points = load_tradeoff_csv(args.csv)
    else:
        raise SystemExit("Cần truyền --csv <file.csv> hoặc --demo cho lệnh pareto.")

    frontier = compute_pareto_frontier(points)
    frontier_names = {p.variant for p in frontier}
    print("\n=== BẢNG ĐỐI CHIẾU PARETO TRADE-OFF ===")
    print(format_markdown_table(points, frontier_names))
    print(f"\n[Pareto Frontier] {len(frontier)} cấu hình tối ưu: {[p.variant for p in frontier]}")

    if not args.demo:
        plotted = plot_pareto_chart(points, frontier, args.out_png)
        if plotted:
            print(f"[Done] Saved chart: {args.out_png}")
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(
            json.dumps([p.__dict__ for p in frontier], indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        print(f"[Done] Saved Pareto JSON: {args.out_json}")


if __name__ == "__main__":
    main()
