#!/usr/bin/env python3
"""[D8]-2 Kiểm tra trước khi nạp: header model đang đặt ở 04_tinyml_optimization là bản nào.

firmware mock_inference_test và traffic_sign_alert tự lấy 04_tinyml_optimization/traffic_sign_model_int8.h
(không commit). Cùng một tên file đã từng chứa SSD035 ([D6]), bản ROI Duy tự nén để đo trước, và bản
ROI 11 lớp chính thức của Sơn ([S8], PR #23). Script đọc mảng C trong header, tính SHA-256 của
.tflite bên trong và so với metadata đã commit, để số đo trên bo ghi đúng model.

Dùng (từ gốc repo):
    python3 05_firmware_esp32s3/tools/d8_roi_preflight.py
    python3 05_firmware_esp32s3/tools/d8_roi_preflight.py --header path/to/traffic_sign_model_int8.h

Mã thoát: 0 = bản [S8] chính thức; 1 = bản khác (vẫn in ra là bản nào); 2 = không đọc được header.
Chỉ dùng thư viện chuẩn của Python.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TINYML = REPO / "04_tinyml_optimization"
DEFAULT_HEADER = TINYML / "traffic_sign_model_int8.h"

# Bản Duy tự nén từ mobilenetv2_roi_cls.keras để đo trước (d8_2026-12-09_model_options.md).
DUY_PRECHECK_TFLITE_SHA256 = "3a2f75802833558a6ad742fded3284d30f9521c93cffb47aff57b88f8c7489cd"

ARRAY_RE = re.compile(r"const\s+unsigned\s+char\s+(\w+)\s*\[\]\s*=\s*\{(.*?)\};", re.S)
LEN_RE = re.compile(r"const\s+unsigned\s+int\s+(\w+)_len\s*=\s*(\d+)\s*;")
G_RE = re.compile(r"#define\s+g_traffic_sign_model_int8\s+(\w+)")


def known_models():
    """SHA-256 của .tflite -> (nhãn, file metadata, dict metadata)."""
    out = {}
    for name, label in (
        ("roi_classifier_model_int8.json", "ROI 11 lớp INT8 chính thức [S8] (PR #23)"),
        ("traffic_sign_model_int8.json", "SSD035 INT8 cũ [D6] - KHÔNG phải ROI"),
    ):
        path = TINYML / name
        if path.exists():
            meta = json.loads(path.read_text(encoding="utf-8"))
            if meta.get("quantized_sha256"):
                out[meta["quantized_sha256"]] = (label, name, meta)
    out.setdefault(DUY_PRECHECK_TFLITE_SHA256, ("ROI 11 lớp Duy tự nén để đo trước (chưa phải [S8])", None, {}))
    return out


def parse_header(text: str):
    m = ARRAY_RE.search(text)
    if not m:
        raise ValueError("không thấy mảng 'const unsigned char ...[] = {...};'")
    array_name, body = m.group(1), m.group(2)
    data = bytes(int(tok, 16) for tok in re.findall(r"0x([0-9a-fA-F]{1,2})", body))
    declared = {name: int(n) for name, n in LEN_RE.findall(text)}
    return {
        "array": array_name,
        "data": data,
        "declared_len": declared.get(array_name),
        "aligned16": "alignas(16)" in text[: m.start() + 200],
        "g_symbol": (G_RE.search(text) or [None, None])[1],
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--header", type=Path, default=DEFAULT_HEADER)
    args = ap.parse_args(argv)

    if not args.header.exists():
        print(f"LỖI: không có {args.header}. Lấy header [S8] từ Sơn/Drive và đặt đúng chỗ này.")
        return 2
    raw = args.header.read_bytes()
    try:
        info = parse_header(raw.decode("utf-8", errors="replace"))
    except ValueError as exc:
        print(f"LỖI: {args.header}: {exc}")
        return 2

    data = info["data"]
    tfl_sha = hashlib.sha256(data).hexdigest()
    hdr_sha = hashlib.sha256(raw).hexdigest()
    label, meta_file, meta = known_models().get(tfl_sha, ("KHÔNG RÕ - không khớp metadata nào trong repo", None, {}))

    checks = [
        ("Header", str(args.header)),
        ("SHA-256 header", hdr_sha),
        ("SHA-256 .tflite bên trong", tfl_sha),
        ("Kích thước .tflite", f"{len(data):,} B (khai báo _len = {info['declared_len']})"),
        ("Định danh FlatBuffer", "TFL3" if data[4:8] == b"TFL3" else f"SAI ({data[4:8]!r})"),
        ("alignas(16)", "có" if info["aligned16"] else "KHÔNG (TFLM cần buffer căn 16 byte)"),
        ("Macro g_traffic_sign_model_int8", info["g_symbol"] or "KHÔNG có - models.h sẽ không biên dịch"),
        ("Nhận diện", label),
    ]
    if meta:
        exp_hdr = meta.get("header_sha256")
        if exp_hdr:
            checks.append(("Khớp header_sha256 trong " + meta_file, "có" if exp_hdr == hdr_sha else f"KHÔNG (chờ {exp_hdr[:12]}…)"))
        if meta.get("num_classes"):
            checks.append(("Lớp / ảnh vào (metadata)", f"{meta['num_classes']} lớp, "
                           f"{'x'.join(str(d) for d in meta['inputs'][0]['shape'])} {meta.get('preprocessing', '')}"))

    width = max(len(k) for k, _ in checks)
    for k, v in checks:
        print(f"{k.ljust(width)} : {v}")

    problems = []
    if info["declared_len"] is not None and info["declared_len"] != len(data):
        problems.append("độ dài mảng khác _len (header bị cắt?)")
    if data[4:8] != b"TFL3":
        problems.append("không phải file TFLite")
    if not info["g_symbol"]:
        problems.append("thiếu #define g_traffic_sign_model_int8")
    for p in problems:
        print("LỖI:", p)
    if problems:
        return 2

    official = meta_file == "roi_classifier_model_int8.json"
    print()
    if official:
        print("OK: đúng bản [S8] chính thức. Nhớ build sạch (-t clean) trước lần nạp đầu.")
        return 0
    print("CHÚ Ý: không phải bản [S8] chính thức. Nếu vẫn đo, ghi rõ nhận diện ở trên vào báo cáo kết quả.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
