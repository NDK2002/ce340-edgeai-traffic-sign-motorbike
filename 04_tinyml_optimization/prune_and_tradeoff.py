"""[S6] Structured Pruning (20%-40%) & Pareto Trade-off Analysis for TinyML (CE340).

Hỗ trợ 2 chế độ:
  1. `prune`: Khảo sát độ nhạy Structured Filter Pruning bằng L1-norm filter masking trên Conv2D
     ở các mức cắt tỉa 20%, 30%, 40% để đo mức suy giảm độ chính xác trước khi thu gọn vật lý.
     - Tự động bảo toàn các head đầu ra detection (như `ssd_class_*`, `ssd_box_*`) để không làm
       hỏng logit lớp và tọa độ bounding box.
     - Tự động zero hóa `gamma`/`beta` của lớp `BatchNormalization` liền sau `Conv2D` bị mask để
       kênh đã cắt không phát bias hằng vào tầng kế tiếp.
     - Lưu ý quan trọng: bước masking giữ nguyên shape tensor nên chỉ dùng đo độ nhạy (sensitivity);
       để thực sự giảm dung lượng Flash (`.tflite`/`.h`), Tensor Arena và Latency trên ESP32-S3
       (`ESP-NN`), cần thu nhỏ kênh vật lý (ví dụ `alpha` trong tập pretrained `{0.75, 0.50, 0.35}`
       trên MobileNetV2 hoặc `torch_pruning` trên YOLO), fine-tune lại rồi mới chạy `quantize_real_model.py`.
  2. `pareto`: Đọc bảng kết quả benchmark (CSV) gồm dung lượng (KB), mAP@0.5 (%), độ trễ trên
     ESP32-S3 (ms) và các cột tùy chọn (`arena_kb`, `current_ma`), tính biên Pareto 3D/2D,
     xuất bảng Markdown đối chiếu, JSON tóm tắt và vẽ biểu đồ Pareto (`pareto_tradeoff.png`).
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

os.environ.setdefault("TF_USE_LEGACY_KERAS", "1")

DEFAULT_EXCLUDE_PREFIXES = ("ssd_class_", "ssd_box_")
_REQUIRED_CSV_COLUMNS = ("variant", "model_size_kb", "map_05", "latency_ms")
_PASSTHROUGH_HEAD_LAYERS = frozenset(
    {"Reshape", "Flatten", "Concatenate", "Activation", "Softmax", "Permute"}
)


def _configure_console_utf8() -> None:
    """Tránh lỗi UnicodeEncodeError trên console Windows mặc định (cp1252)."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


@dataclass(frozen=True)
class TradeoffPoint:
    """Một điểm cấu hình mô hình trong không gian đánh đổi TinyML."""

    variant: str
    model_size_kb: float
    map_05: float
    latency_ms: float
    pruning_ratio: float = 0.0
    quantized: str = "FP32"
    arena_kb: float | None = None
    current_ma: float | None = None
    esp32_latency_ms: float | None = None
    esp32_fps: float | None = None
    timing_source: str | None = None

    @property
    def fps(self) -> float:
        return 1000.0 / self.latency_ms if self.latency_ms > 0 else 0.0

    def to_dict(self, latency_label: str | None = None) -> dict[str, object]:
        data: dict[str, object] = {
            "variant": self.variant,
            "model_size_kb": self.model_size_kb,
            "map_05": self.map_05,
            "latency_ms": self.latency_ms,
            "fps": round(self.fps, 2),
            "pruning_ratio": self.pruning_ratio,
            "quantized": self.quantized,
        }
        if latency_label:
            data["latency_label"] = latency_label
        if self.arena_kb is not None:
            data["arena_kb"] = self.arena_kb
        if self.current_ma is not None:
            data["current_ma"] = self.current_ma
        if self.esp32_latency_ms is not None:
            data["esp32_latency_ms"] = self.esp32_latency_ms
        if self.esp32_fps is not None:
            data["esp32_fps"] = self.esp32_fps
        if self.timing_source:
            data["timing_source"] = self.timing_source
        return data


def compute_pareto_frontier(points: Iterable[TradeoffPoint]) -> list[TradeoffPoint]:
    """Trả về các điểm không bị trội trong không gian 3D (↑ mAP@0.5, ↓ size_kb, ↓ latency_ms)."""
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
    return sorted(frontier, key=lambda p: (p.model_size_kb, p.latency_ms, -p.map_05))


def compute_pareto_frontier_2d(points: Iterable[TradeoffPoint], x_attr: str) -> list[TradeoffPoint]:
    """Tính biên Pareto 2D đơn điệu (↓ x_attr, ↑ map_05) cho từng biểu đồ chiếu 2D."""
    pts = list(points)
    frontier: list[TradeoffPoint] = []
    for candidate in pts:
        cand_x = float(getattr(candidate, x_attr))
        dominated = False
        for other in pts:
            if other == candidate:
                continue
            other_x = float(getattr(other, x_attr))
            if (
                other.map_05 >= candidate.map_05
                and other_x <= cand_x
                and (other.map_05 > candidate.map_05 or other_x < cand_x)
            ):
                dominated = True
                break
        if not dominated:
            frontier.append(candidate)
    return sorted(frontier, key=lambda p: (float(getattr(p, x_attr)), p.map_05))


def _parse_optional_float(raw: str | None, field: str, row_num: int) -> float | None:
    if raw is None or not str(raw).strip():
        return None
    val = float(raw)
    if not math.isfinite(val) or val < 0:
        raise ValueError(f"Dòng {row_num}: '{field}' phải là số hữu hạn >= 0, nhận: {raw!r}")
    return val


def load_tradeoff_csv(csv_path: Path) -> list[TradeoffPoint]:
    """Đọc và kiểm định dữ liệu benchmark từ file CSV (hỗ trợ cả UTF-8 và UTF-8 BOM)."""
    points: list[TradeoffPoint] = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            raise ValueError(f"File CSV thiếu dòng tiêu đề: {csv_path}")
        reader.fieldnames = [name.strip() for name in reader.fieldnames]
        missing = [col for col in _REQUIRED_CSV_COLUMNS if col not in reader.fieldnames]
        if missing:
            raise ValueError(f"File CSV thiếu cột bắt buộc {missing}: {csv_path}")

        for row_num, row in enumerate(reader, start=2):
            if not any((v or "").strip() for v in row.values()):
                continue
            variant = (row.get("variant") or "").strip()
            if not variant:
                raise ValueError(f"Dòng {row_num}: cột 'variant' không được rỗng.")
            model_size_kb = float(row["model_size_kb"])
            map_05 = float(row["map_05"])
            latency_ms = float(row["latency_ms"])
            pruning_ratio = float(row.get("pruning_ratio") or 0.0)
            quantized = str(row.get("quantized") or "INT8").strip() or "INT8"

            if not (math.isfinite(model_size_kb) and model_size_kb > 0):
                raise ValueError(f"Dòng {row_num} ({variant}): model_size_kb phải > 0.")
            if not (math.isfinite(latency_ms) and latency_ms > 0):
                raise ValueError(f"Dòng {row_num} ({variant}): latency_ms phải > 0.")
            if not (math.isfinite(map_05) and 0.0 <= map_05 <= 100.0):
                raise ValueError(f"Dòng {row_num} ({variant}): map_05 phải thuộc [0, 100].")
            if not (math.isfinite(pruning_ratio) and 0.0 <= pruning_ratio <= 1.0):
                raise ValueError(
                    f"Dòng {row_num} ({variant}): pruning_ratio phải thuộc [0.0, 1.0] (vd: 0.2 cho 20%)."
                )

            arena_kb = _parse_optional_float(row.get("arena_kb"), "arena_kb", row_num)
            current_ma = _parse_optional_float(row.get("current_ma"), "current_ma", row_num)
            esp32_latency_ms = _parse_optional_float(row.get("esp32_latency_ms"), "esp32_latency_ms", row_num)
            esp32_fps = _parse_optional_float(row.get("esp32_fps"), "esp32_fps", row_num)
            timing_source = (row.get("timing_source") or "").strip() or None
            points.append(
                TradeoffPoint(
                    variant=variant,
                    model_size_kb=model_size_kb,
                    map_05=map_05,
                    latency_ms=latency_ms,
                    pruning_ratio=pruning_ratio,
                    quantized=quantized,
                    arena_kb=arena_kb,
                    current_ma=current_ma,
                    esp32_latency_ms=esp32_latency_ms,
                    esp32_fps=esp32_fps,
                    timing_source=timing_source,
                )
            )
    if not points:
        raise ValueError(f"File CSV rỗng: {csv_path}")

    max_map = max(p.map_05 for p in points)
    if 0.0 < max_map <= 1.0:
        print(
            "[WARN] Toàn bộ giá trị map_05 <= 1.0 (thang [0, 1] từ evaluate_benchmark.py?). "
            "Script kỳ vọng đơn vị phần trăm [0, 100] (ví dụ 81.50 cho 81.50%)."
        )
    return points


def select_baseline(points: list[TradeoffPoint], baseline_variant: str | None = None) -> TradeoffPoint:
    """Chọn duy nhất một mốc baseline FP32 để tính đồng bộ cả tỉ lệ nén và Δ mAP."""
    if not points:
        raise ValueError("Danh sách điểm đánh đổi rỗng.")
    if baseline_variant is not None:
        for p in points:
            if p.variant == baseline_variant:
                return p
        raise ValueError(f"Không tìm thấy cấu hình baseline '{baseline_variant}' trong bảng dữ liệu.")

    fp32_unpruned = [p for p in points if p.quantized.upper() == "FP32" and p.pruning_ratio == 0.0]
    if fp32_unpruned:
        return max(fp32_unpruned, key=lambda p: (p.model_size_kb, p.map_05))
    fp32_all = [p for p in points if p.quantized.upper() == "FP32"]
    if fp32_all:
        return max(fp32_all, key=lambda p: (p.model_size_kb, p.map_05))
    return points[0]


def format_markdown_table(
    points: list[TradeoffPoint],
    frontier: Iterable[TradeoffPoint] | set[str],
    baseline_variant: str | None = None,
) -> str:
    """Tạo bảng Markdown đối chiếu FP32 / INT8 / Structured Pruning."""
    baseline = select_baseline(points, baseline_variant=baseline_variant)
    baseline_size = baseline.model_size_kb
    baseline_map = baseline.map_05

    frontier_items = list(frontier)
    frontier_is_str = bool(frontier_items) and isinstance(frontier_items[0], str)
    frontier_set = set(frontier_items)

    has_arena = any(p.arena_kb is not None for p in points)
    has_current = any(p.current_ma is not None for p in points)

    headers = [
        "Cấu hình mô hình",
        "Định dạng",
        "Tỉ lệ cắt tỉa",
        "Kích thước (KB)",
        "Nén so với FP32",
        "mAP@0.5 (%)",
        "Δ mAP",
        "Latency (ms)",
        "FPS",
    ]
    aligns = [":---", ":---:", ":---:", ":---:", ":---:", ":---:", ":---:", ":---:", ":---:"]
    if has_arena:
        headers.append("Arena (KB)")
        aligns.append(":---:")
    if has_current:
        headers.append("Dòng (mA)")
        aligns.append(":---:")
    headers.append("Pareto")
    aligns.append(":---:")

    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(aligns) + " |",
    ]
    for p in points:
        comp_pct = (1.0 - p.model_size_kb / baseline_size) * 100.0 if baseline_size > 0 else 0.0
        map_delta = p.map_05 - baseline_map
        in_frontier = (p.variant in frontier_set) if frontier_is_str else (p in frontier_set)
        is_pareto = "Có" if in_frontier else "-"
        cells = [
            f"`{p.variant}`",
            p.quantized,
            f"{p.pruning_ratio * 100:.0f}%",
            f"{p.model_size_kb:.1f}",
            f"{comp_pct:.1f}%",
            f"{p.map_05:.2f}%",
            f"{map_delta:+.2f}%",
            f"{p.latency_ms:.1f}",
            f"{p.fps:.2f}",
        ]
        if has_arena:
            cells.append(f"{p.arena_kb:.1f}" if p.arena_kb is not None else "-")
        if has_current:
            cells.append(f"{p.current_ma:.1f}" if p.current_ma is not None else "-")
        cells.append(is_pareto)
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def _annotate_points_non_overlapping(ax: object, points: list[TradeoffPoint], x_attr: str) -> None:
    """Đặt nhãn điểm tránh tràn biên phải, tránh đè dấu chấm và tránh chồng chữ khi nhiều điểm cụm sát nhau."""
    if not points:
        return
    xs = [float(getattr(p, x_attr)) for p in points]
    ys = [float(p.map_05) for p in points]
    x_min, x_max = min(xs), max(xs)
    y_min, y_max = min(ys), max(ys)
    x_span = max(x_max - x_min, 1e-6)
    y_span = max(y_max - y_min, 1e-6)

    norm_pts = [((float(getattr(p, x_attr)) - x_min) / x_span, (float(p.map_05) - y_min) / y_span) for p in points]

    # Sắp theo trục y tăng dần để khi các điểm đứng gần nhau, nhãn trên được đẩy lên tuần tự.
    ordered = sorted(points, key=lambda p: (float(p.map_05), float(getattr(p, x_attr))))
    placed: list[tuple[float, float, str]] = []
    for p in ordered:
        px = float(getattr(p, x_attr))
        py = float(p.map_05)
        nx = (px - x_min) / x_span
        ny = (py - y_min) / y_span

        ha = "right" if nx >= 0.68 else "left"
        dx = -8 if ha == "right" else 6
        dy = 4

        # Đẩy lên nếu vùng nhãn có khả năng đè lên dấu chấm của điểm khác cùng phía.
        for ox, oy in norm_pts:
            in_text_x = (nx - 0.35 <= ox < nx - 0.01) if ha == "right" else (nx + 0.01 < ox <= nx + 0.35)
            if in_text_x and abs((ny + dy / 180.0) - oy) < 0.06:
                dy = max(dy, int(round((oy - ny + 0.085) * 180.0)))

        # Đẩy dần offset theo trục y nếu trùng vùng với nhãn đã đặt cùng phía.
        for prev_nx, prev_ny, prev_ha in placed:
            if prev_ha == ha and abs(nx - prev_nx) < 0.28 and abs((ny + dy / 180.0) - prev_ny) < 0.085:
                dy = max(dy + 14, int(round((prev_ny - ny + 0.09) * 180.0)))

        placed.append((nx, ny + dy / 180.0, ha))
        arrow = {"arrowstyle": "-", "color": "0.6", "lw": 0.7} if abs(dy) > 10 else None
        ax.annotate(
            p.variant,
            (px, py),
            xytext=(dx, dy),
            textcoords="offset points",
            ha=ha,
            va="center",
            fontsize=8,
            arrowprops=arrow,
        )


def plot_pareto_chart(
    points: list[TradeoffPoint],
    frontier: list[TradeoffPoint],
    out_png: Path,
    latency_label: str = "ms trên ESP32-S3",
) -> bool:
    """Vẽ biểu đồ Pareto Trade-off (Accuracy vs Model Size vs Latency)."""
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("[WARN] Chưa cài matplotlib; bỏ qua bước vẽ PNG.")
        return False

    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    frontier_3d = set(frontier)
    frontier_size_2d = compute_pareto_frontier_2d(points, "model_size_kb")
    frontier_lat_2d = compute_pareto_frontier_2d(points, "latency_ms")

    plot_specs = [
        (
            axes[0],
            "model_size_kb",
            frontier_size_2d,
            "tab:red",
            "mAP@0.5 vs Model Size (KB)",
            "Model Size (KB) - nhỏ hơn là tốt",
        ),
        (
            axes[1],
            "latency_ms",
            frontier_lat_2d,
            "tab:green",
            f"mAP@0.5 vs Latency ({latency_label})",
            f"Latency ({latency_label}) - nhỏ hơn là tốt",
        ),
    ]

    for ax, x_attr, f_2d, line_color, title, xlabel in plot_specs:
        opt_pts = [p for p in points if p in frontier_3d]
        dom_pts = [p for p in points if p not in frontier_3d]
        if opt_pts:
            ax.scatter(
                [getattr(p, x_attr) for p in opt_pts],
                [p.map_05 for p in opt_pts],
                marker="*",
                s=150,
                color=line_color,
                zorder=4,
                label="3D Pareto-optimal",
            )
        if dom_pts:
            ax.scatter(
                [getattr(p, x_attr) for p in dom_pts],
                [p.map_05 for p in dom_pts],
                marker="o",
                s=70,
                color="tab:gray",
                zorder=3,
                label="Dominated",
            )
        _annotate_points_non_overlapping(ax, points, x_attr)
        if f_2d:
            ax.plot(
                [getattr(p, x_attr) for p in f_2d],
                [p.map_05 for p in f_2d],
                "--",
                color=line_color,
                zorder=2,
                label="2D Pareto Frontier",
            )
        ax.margins(x=0.10, y=0.12)
        ax.set_title(title)
        ax.set_xlabel(xlabel)
        ax.set_ylabel("mAP@0.5 (%) - cao hơn là tốt")
        ax.grid(True, alpha=0.3)
        ax.legend()

    fig.suptitle("CE340 TinyML Pareto Trade-off: Accuracy vs Size vs Latency", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(out_png, dpi=180)
    plt.close(fig)
    return True


def _outbound_layers(layer: object) -> list[object]:
    """Lấy danh sách các layer liền sau trong đồ thị Keras 2 / Keras 3."""
    layers: list[object] = []
    for node in getattr(layer, "_outbound_nodes", []):
        target = getattr(node, "outbound_layer", None) or getattr(node, "operation", None)
        if target is not None:
            layers.append(target)
    return layers


def _is_prediction_head_conv(layer: object, output_layer_ids: set[int]) -> bool:
    """Kiểm tra Conv2D có phải head xuất dự đoán trực tiếp (không đi qua Conv/Dense nào nữa)."""
    if id(layer) in output_layer_ids:
        return True
    next_layers = _outbound_layers(layer)
    if not next_layers:
        return False
    visited: set[int] = set()
    stack = list(next_layers)
    reaches_output = False
    while stack:
        cur = stack.pop()
        if id(cur) in visited:
            continue
        visited.add(id(cur))
        if id(cur) in output_layer_ids:
            reaches_output = True
        if type(cur).__name__ not in _PASSTHROUGH_HEAD_LAYERS:
            return False
        stack.extend(_outbound_layers(cur))
    return reaches_output


def _find_following_batchnorm_layers(
    layer: object,
    all_layers: list[object],
    layer_idx: int,
    bn_cls: type,
    is_sequential: bool,
) -> list[object]:
    """Tìm lớp BatchNormalization đi liền sau Conv2D (hỗ trợ cả Functional và Sequential)."""
    bns = [nxt for nxt in _outbound_layers(layer) if isinstance(nxt, bn_cls)]
    if bns:
        return bns
    if is_sequential and layer_idx + 1 < len(all_layers) and isinstance(all_layers[layer_idx + 1], bn_cls):
        return [all_layers[layer_idx + 1]]
    return []


def _mask_batchnorm_channels(bn_layer: object, prune_idx: "np.ndarray") -> bool:
    """Đặt gamma/beta (và moving_mean nếu không dùng scale) của các kênh bị cắt về 0."""
    bn_weights = bn_layer.get_weights()
    if not bn_weights:
        return False
    idx = 0
    has_scale = bool(getattr(bn_layer, "scale", True))
    has_center = bool(getattr(bn_layer, "center", True))
    if has_scale and idx < len(bn_weights):
        gamma = bn_weights[idx].copy()
        gamma[prune_idx] = 0.0
        bn_weights[idx] = gamma
        idx += 1
    if has_center and idx < len(bn_weights):
        beta = bn_weights[idx].copy()
        beta[prune_idx] = 0.0
        bn_weights[idx] = beta
        idx += 1
    if not has_scale and idx < len(bn_weights):
        moving_mean = bn_weights[idx].copy()
        moving_mean[prune_idx] = 0.0
        bn_weights[idx] = moving_mean
    bn_layer.set_weights(bn_weights)
    return True


def _apply_l1_filter_masking_inplace(
    model: object,
    ratio: float,
    exclude_prefixes: tuple[str, ...] = DEFAULT_EXCLUDE_PREFIXES,
) -> dict[str, object]:
    """Áp dụng L1-norm structured filter masking lên các Conv2D không thuộc head dự đoán."""
    import numpy as np
    import tensorflow as tf

    output_layer_ids = {
        id(getattr(tensor, "_keras_history").layer)
        for tensor in getattr(model, "outputs", [])
        if hasattr(tensor, "_keras_history")
    }
    is_sequential = isinstance(model, tf.keras.Sequential)
    bn_cls = tf.keras.layers.BatchNormalization

    pruned_channels = 0
    total_channels = 0
    pruned_layers = 0
    masked_bn_layers = 0
    skipped_head_layers: list[str] = []

    def _visit_layers(layers: list[object], seq_mode: bool) -> None:
        nonlocal pruned_channels, total_channels, pruned_layers, masked_bn_layers
        for idx, layer in enumerate(layers):
            if isinstance(layer, tf.keras.Model):
                _visit_layers(layer.layers, isinstance(layer, tf.keras.Sequential))
                continue
            if not (
                isinstance(layer, tf.keras.layers.Conv2D)
                and not isinstance(layer, tf.keras.layers.DepthwiseConv2D)
            ):
                continue

            if any(layer.name.startswith(prefix) for prefix in exclude_prefixes) or _is_prediction_head_conv(
                layer, output_layer_ids
            ):
                skipped_head_layers.append(layer.name)
                continue

            weights = layer.get_weights()
            if not weights:
                continue
            kernel = weights[0].copy()  # shape: (kh, kw, in_c, out_c)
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
                bias = weights[1].copy()
                bias[prune_idx] = 0.0
                weights[1] = bias
            layer.set_weights(weights)
            pruned_channels += n_prune
            pruned_layers += 1

            for bn_layer in _find_following_batchnorm_layers(layer, layers, idx, bn_cls, seq_mode):
                if _mask_batchnorm_channels(bn_layer, prune_idx):
                    masked_bn_layers += 1

    _visit_layers(model.layers, is_sequential)
    return {
        "pruned_conv_layers": int(pruned_layers),
        "masked_bn_layers": int(masked_bn_layers),
        "skipped_head_layers": skipped_head_layers,
        "pruned_conv_channels": int(pruned_channels),
        "total_conv_channels": int(total_channels),
    }


def run_structured_pruning_keras(
    model_path: Path,
    ratios: list[float],
    out_dir: Path,
    exclude_prefixes: tuple[str, ...] = DEFAULT_EXCLUDE_PREFIXES,
) -> list[dict]:
    """Khảo sát độ nhạy Structured L1-norm Filter Masking (20%-40%) trên model Keras.

    Cơ chế: đặt các filter Conv2D (trừ các head dự đoán như `ssd_class_*`, `ssd_box_*`) có
    L1-norm nhỏ nhất về 0, đồng thời zero hóa `gamma`/`beta` ở lớp `BatchNormalization` liền sau
    để đo chính xác độ suy giảm mAP theo từng tỉ lệ cắt tỉa (sensitivity analysis).

    Lưu ý kỹ thuật cho ESP32-S3: bước masking giữ nguyên shape tensor nên KHÔNG tự giảm kích thước
    `.tflite` hay độ trễ trên ESP-NN; sau khi chọn tỉ lệ phù hợp, cần thu nhỏ kênh vật lý bằng
    `alpha` (lưu ý `tf.keras.applications.MobileNetV2` chỉ có pretrained ImageNet cho các mốc rời rạc
    `0.35`, `0.50`, `0.75`, `1.0`) hoặc `torch_pruning` (YOLOv8n/YOLOv5u), fine-tune lại rồi mới
    chạy `quantize_real_model.py`.
    """
    for ratio in ratios:
        if not 0.0 < ratio < 1.0:
            raise ValueError(f"Tỉ lệ pruning phải trong khoảng (0, 1), nhận: {ratio}")
    if not model_path.exists():
        raise FileNotFoundError(f"Không tìm thấy model đầu vào: {model_path}")

    import tensorflow as tf

    base_model = tf.keras.models.load_model(str(model_path), compile=False)
    total_params = base_model.count_params()
    out_dir.mkdir(parents=True, exist_ok=True)
    summaries: list[dict] = []

    for ratio in ratios:
        cloned = tf.keras.models.clone_model(base_model)
        cloned.set_weights(base_model.get_weights())
        stats = _apply_l1_filter_masking_inplace(cloned, ratio, exclude_prefixes=exclude_prefixes)

        ratio_pct = round(ratio * 100)
        save_path = out_dir / f"{model_path.stem}_pruned_{ratio_pct}.keras"
        cloned.save(str(save_path))
        summaries.append(
            {
                "ratio": ratio,
                "saved_model": str(save_path),
                "base_params": int(total_params),
                **stats,
            }
        )
        print(
            f"[Prune {ratio * 100:.0f}%] Pruned {stats['pruned_conv_channels']}/{stats['total_conv_channels']} "
            f"Conv2D channels ({stats['pruned_conv_layers']} conv, {stats['masked_bn_layers']} BN masked, "
            f"{len(stats['skipped_head_layers'])} head layers skipped) -> {save_path}"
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

    p_prune = sub.add_parser("prune", help="Chạy Structured L1 Filter Masking trên model Keras")
    p_prune.add_argument("--model", type=Path, required=True, help="Đường dẫn file .keras hoặc SavedModel đầu vào")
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
    p_prune.add_argument(
        "--exclude-prefixes",
        type=str,
        nargs="*",
        default=list(DEFAULT_EXCLUDE_PREFIXES),
        help="Tiền tố tên layer Conv2D không cắt (mặc định: ssd_class_ ssd_box_)",
    )

    p_pareto = sub.add_parser("pareto", help="Tính Pareto frontier, xuất bảng Markdown & vẽ biểu đồ")
    p_pareto.add_argument("--csv", type=Path, help="File CSV chứa benchmark thật")
    p_pareto.add_argument("--demo", action="store_true", help="Chạy kiểm thử với dữ liệu minh họa")
    p_pareto.add_argument(
        "--baseline",
        type=str,
        default=None,
        help="Tên variant làm mốc FP32 gốc để tính nén & Δ mAP (mặc định tự chọn FP32 chưa cắt tỉa)",
    )
    p_pareto.add_argument(
        "--out-png",
        type=Path,
        default=Path("04_tinyml_optimization/pareto_tradeoff.png"),
        help="Đường dẫn ảnh biểu đồ Pareto đầu ra",
    )
    p_pareto.add_argument(
        "--latency-label",
        type=str,
        default="ms trên ESP32-S3",
        help="Nhãn đơn vị/nguồn đo cho trục Latency (ví dụ: 'ms trên ESP32-S3' hoặc 'ms trên Host CPU')",
    )
    p_pareto.add_argument(
        "--out-json",
        type=Path,
        default=Path("04_tinyml_optimization/pareto_summary.json"),
        help="Đường dẫn JSON tóm tắt Pareto frontier",
    )
    return parser.parse_args()


def main() -> None:
    _configure_console_utf8()
    args = parse_args()
    if args.command == "prune":
        summaries = run_structured_pruning_keras(
            args.model,
            args.ratios,
            args.out_dir,
            exclude_prefixes=tuple(args.exclude_prefixes),
        )
        summary_path = args.out_dir / "pruning_summary.json"
        summary_path.write_text(json.dumps(summaries, indent=2, ensure_ascii=False), encoding="utf-8")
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
    frontier_set = set(frontier)
    print("\n=== BẢNG ĐỐI CHIẾU PARETO TRADE-OFF ===")
    print(format_markdown_table(points, frontier_set, baseline_variant=args.baseline))
    print(f"\n[Pareto Frontier] {len(frontier)} cấu hình tối ưu: {[p.variant for p in frontier]}")

    if not args.demo:
        plotted = plot_pareto_chart(points, frontier, args.out_png, latency_label=args.latency_label)
        if plotted:
            print(f"[Done] Saved chart: {args.out_png}")
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(
            json.dumps([p.to_dict(latency_label=args.latency_label) for p in frontier], indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        print(f"[Done] Saved Pareto JSON: {args.out_json}")


if __name__ == "__main__":
    main()
