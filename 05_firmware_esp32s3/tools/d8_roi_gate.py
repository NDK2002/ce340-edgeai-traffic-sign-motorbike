#!/usr/bin/env python3
"""[D8]-2 Chấm số đo ROI Classifier trên bo theo mục tiêu đồ án (đạt / không đạt / chưa đo).

Đầu vào giống bench_report.py: log Serial (pio device monitor | tee) hoặc /sdcard/bench.csv.
Chỉ đọc dòng "CSV,". Mặc định lấy lần chạy cuối trong file (--run N để chọn lần khác).

Mục tiêu (Kế hoạch Tuần 8, Đề cương): >= 5 FPS và < 150 ms/khung ở phương án B (QVGA + ROI 160);
soak 30 phút: đủ >= 180 mốc 10 giây, 0 lỗi, không khởi động lại, PSRAM trống không giảm dần.
Dòng điện (mA) đọc tay trên USB tester nên truyền qua --ma-idle / --ma-run; không truyền thì ghi "chưa đo".

Ví dụ (từ gốc repo):
    python3 05_firmware_esp32s3/tools/d8_roi_gate.py log_roi_soak.txt --ma-idle 95 --ma-run 240 -o gate.md

Mã thoát: 0 khi mọi mục bắt buộc đạt, 1 khi có mục không đạt hoặc chưa đo. Chỉ dùng thư viện chuẩn.
"""

from __future__ import annotations

import argparse
import importlib.util
import math
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("bench_report", TOOLS / "bench_report.py")
bench_report = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bench_report)
num = bench_report.num

TARGET_FPS = 5.0
TARGET_MS = 150.0
SOAK_SECONDS = 1800
SOAK_REPORT_SECONDS = 10
PASS, FAIL, NA = "ĐẠT", "KHÔNG ĐẠT", "CHƯA ĐO"


def count_boots(lines) -> int:
    """Mỗi lần app_main chạy in lại tiêu đề CSV,#hw - nhiều hơn 1 trong 1 log Serial là có khởi động lại."""
    return sum(1 for raw in lines if raw.strip().startswith("CSV,#hw,"))


def evaluate(run, model: str, cfg: str, boots: int, ma_idle=None, ma_run=None, expect_input="128x128x3"):
    rows = []  # (mục, giá trị, kết quả, bắt buộc)

    def add(item, value, verdict, required=True):
        rows.append((item, value, verdict, required))

    models = [r for r in run.get("model", []) if r.get("name") == model]
    if not models:
        add("Model nạp được và Invoke() chạy", f"không có dòng CSV,model cho '{model}'", FAIL)
    else:
        first = models[0]
        add("Ảnh vào / kiểu", f"{first.get('input')} {first.get('dtype')}",
            PASS if first.get("input") == expect_input and first.get("dtype", "").upper() == "INT8" else FAIL)
        add("Tensor Arena (KB)", first.get("arena_kb", "-"), PASS)
        for r in models:
            add(f"Invoke() arena {r.get('mem')} (ms, TB/max)", f"{r.get('avg_ms')} / {r.get('max_ms')}",
                PASS if num(r.get("avg_ms")) < TARGET_MS else FAIL, required=False)
        if not any(r.get("mem") == "sram" for r in models):
            add("Arena vừa SRAM trong (lúc benchmark)", "không - chỉ chạy được trên PSRAM", NA, required=False)

    arena = [r for r in run.get("arena", []) if r.get("model") == model]
    if arena:
        a = arena[-1]
        add("Arena của pipeline/soak nằm ở", f"{a.get('mem')} ({a.get('arena_kb')} KB, khối SRAM lớn nhất "
            f"{a.get('largest_free_sram_kb')} KB)", PASS, required=False)
    else:
        add("Arena của pipeline/soak nằm ở", "log không có dòng CSV,arena (firmware cũ?)", NA, required=False)

    pipes = [r for r in run.get("pipeline", []) if r.get("model") == model and r.get("cfg") == cfg]
    if not pipes:
        add(f"Pipeline {cfg}", "không có dòng CSV,pipeline", FAIL)
        add(f"FPS {cfg} (mục tiêu >= {TARGET_FPS:g})", "-", NA)
    else:
        p = pipes[-1]
        total = num(p.get("total_ms"))
        fps = 1000.0 / total if total > 0 else math.nan
        add(f"Độ trễ 1 khung {cfg} (mục tiêu < {TARGET_MS:g} ms)",
            f"{p.get('total_ms')} ms (chụp {p.get('capture_ms')} + cắt {p.get('preproc_ms')} + Invoke {p.get('invoke_ms')})",
            PASS if total < TARGET_MS else FAIL)
        add(f"FPS {cfg} (mục tiêu >= {TARGET_FPS:g})", f"{fps:.2f}", PASS if fps >= TARGET_FPS else FAIL)

    soak = [r for r in run.get("soak", []) if r.get("model") == model]
    if not soak:
        add("Soak 30 phút", "không có dòng CSV,soak (nạp env soak?)", NA)
    else:
        elapsed = max(num(r.get("elapsed_s"), 0) for r in soak)
        need = SOAK_SECONDS // SOAK_REPORT_SECONDS
        add("Soak: thời lượng / số mốc", f"{elapsed:.0f} s / {len(soak)} mốc (cần >= {SOAK_SECONDS} s, >= {need})",
            PASS if elapsed >= SOAK_SECONDS and len(soak) >= need else FAIL)
        errs = sum(int(num(r.get("errors"), 0)) for r in soak)
        add("Soak: lỗi chụp/suy luận", str(errs), PASS if errs == 0 else FAIL)
        fps_vals = [num(r.get("fps")) for r in soak if not math.isnan(num(r.get("fps")))]
        if fps_vals:
            add("Soak: FPS min - max", f"{min(fps_vals):.1f} - {max(fps_vals):.1f}", PASS, required=False)
        temps = [num(r.get("temp_c")) for r in soak if not math.isnan(num(r.get("temp_c")))]
        if temps:
            add("Soak: nhiệt độ chip (°C)", f"{min(temps):.1f} - {max(temps):.1f}", PASS, required=False)
        psram = [num(r.get("free_psram_kb")) for r in soak if not math.isnan(num(r.get("free_psram_kb")))]
        if psram:
            drift = psram[0] - psram[-1]
            add("Soak: PSRAM trống đầu -> cuối (KB)", f"{psram[0]:.0f} -> {psram[-1]:.0f}",
                PASS if drift <= 0 else FAIL)
    # bench.csv trên thẻ nhớ ghi nối mọi lần nạp nên chỉ để tham khảo; reset giữa soak đã làm mục thời lượng trượt.
    add("Số lần khởi động trong log", str(boots), PASS if boots == 1 else FAIL, required=False)

    for label, val in (("Dòng điện lúc chờ (mA, USB tester)", ma_idle), ("Dòng điện lúc chạy pipeline (mA)", ma_run)):
        add(label, "-" if val is None else f"{val:g}", NA if val is None else PASS)
    return rows


def render(rows, model, cfg, source):
    out = [f"# `[D8]-2` Chấm số đo `{model}` / `{cfg}`", "", f"Nguồn: `{source}`", "",
           "| Mục | Giá trị | Kết quả |", "| :--- | :--- | :--- |"]
    for item, value, verdict, required in rows:
        out.append(f"| {item}{'' if required else ' *(tham khảo)*'} | {value} | **{verdict}** |")
    bad = [r for r in rows if r[3] and r[2] != PASS]
    out += ["", "Kết luận: " + ("**đạt mọi mục bắt buộc.**" if not bad else
            "**chưa đạt** - " + "; ".join(f"{r[0]}: {r[2]}" for r in bad) + ".")]
    return "\n".join(out) + "\n", not bad


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("log", type=Path)
    ap.add_argument("--run", type=int, default=-1, help="chỉ số lần chạy trong file (mặc định: lần cuối)")
    ap.add_argument("--model", default="traffic_sign_int8")
    ap.add_argument("--cfg", default="B_qvga_roi160")
    ap.add_argument("--expect-input", default="128x128x3")
    ap.add_argument("--ma-idle", type=float)
    ap.add_argument("--ma-run", type=float)
    ap.add_argument("-o", "--output", type=Path)
    args = ap.parse_args(argv)

    lines = args.log.read_text(encoding="utf-8", errors="replace").splitlines()
    runs = bench_report.parse_runs(lines)
    if not runs:
        print("Không có dòng CSV, nào trong log.", file=sys.stderr)
        return 1
    rows = evaluate(runs[args.run], args.model, args.cfg, count_boots(lines), args.ma_idle, args.ma_run,
                    args.expect_input)
    text, ok = render(rows, args.model, args.cfg, args.log.name)
    if args.output:
        args.output.write_text(text, encoding="utf-8")
    print(text)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
