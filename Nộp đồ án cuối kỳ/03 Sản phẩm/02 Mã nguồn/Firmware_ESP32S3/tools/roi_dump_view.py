#!/usr/bin/env python3
"""Dựng lại ảnh từ log Serial của traffic_sign_alert env esp32s3_qvga_dump.

Mỗi dòng `DUMP,t_ms,w,h,roi_x,roi_y,roi_w,roi_h,<base64 RGB565>` thành 2 file PNG:
  frame_<t>.png  khung hình (thu nhỏ 1/2) có viền đỏ = vùng ROI model nhìn
  roi_<t>.png    riêng vùng ROI, phóng to để dễ nhìn
Ghép CSV,pred theo t_ms (top-2 và điểm nền), hỗ trợ CSV,probs cũ. Chỉ dùng thư viện chuẩn.

Dùng: python3 05_firmware_esp32s3/tools/roi_dump_view.py <log> -o <thư mục ảnh>
"""
from __future__ import annotations

import argparse
import base64
import struct
import zlib
from pathlib import Path

CLASSES = [
    "cam_di_nguoc_chieu", "cam_re_trai", "cam_re_phai", "cam_quay_dau", "cam_xe_mo_to",
    "vong_xuyen", "toc_do_40", "toc_do_50", "toc_do_60", "di_cham", "background",
]


def rgb565_to_rgb(raw: bytes, w: int, h: int) -> list[list[tuple[int, int, int]]]:
    img = []
    for y in range(h):
        row = []
        for x in range(w):
            hi, lo = raw[(y * w + x) * 2], raw[(y * w + x) * 2 + 1]
            row.append((hi & 0xF8, ((hi & 0x07) << 5) | ((lo & 0xE0) >> 3), (lo & 0x1F) << 3))
        img.append(row)
    return img


def write_png(path: Path, img: list[list[tuple[int, int, int]]]) -> None:
    h, w = len(img), len(img[0])
    data = b"".join(b"\x00" + bytes(c for px in row for c in px) for row in img)

    def chunk(tag: bytes, body: bytes) -> bytes:
        return struct.pack(">I", len(body)) + tag + body + struct.pack(">I", zlib.crc32(tag + body) & 0xFFFFFFFF)

    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(data, 9)) + chunk(b"IEND", b""))


def scale(img, k: int):
    return [[px for px in row for _ in range(k)] for row in img for _ in range(k)]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("log", type=Path)
    ap.add_argument("-o", "--out", type=Path, default=Path("roi_dump"))
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    predictions = {}
    probs: dict[str, list[float]] = {}
    dumps = []
    for line in args.log.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        i = line.find("DUMP,")
        if i >= 0:
            dumps.append(line[i:])
        elif "CSV,pred," in line:
            f = line[line.index("CSV,pred,"):].split(",")
            try:
                pairs = [(int(f[3]), float(f[4])), (int(f[5]), float(f[6]))]
                top = ", ".join(f"{CLASSES[i]}={v:.2f}" for i, v in pairs if 0 <= i < len(CLASSES))
                predictions[f[2]] = f"top2: {top}, bg={float(f[7]):.2f}"
            except (IndexError, ValueError):
                continue
        elif "CSV,probs," in line:
            f = line[line.index("CSV,probs,"):].split(",")
            try:
                probs[f[2]] = [float(v) for v in f[3:]]
            except ValueError:
                continue

    for d in dumps:
        f = d.split(",", 8)
        if len(f) < 9:
            continue
        t, w, h, rx, ry, rw, rh = f[1], *map(int, f[2:8])
        try:
            raw = base64.b64decode(f[8])
        except ValueError:
            print(f"t={t}: base64 hỏng (mất byte trên Serial), bỏ qua")
            continue
        if len(raw) != w * h * 2:
            print(f"t={t}: thiếu dữ liệu ({len(raw)}/{w * h * 2} B), bỏ qua")
            continue
        img = rgb565_to_rgb(raw, w, h)
        x0, y0, x1, y1 = rx // 2, ry // 2, min(w, (rx + rw) // 2) - 1, min(h, (ry + rh) // 2) - 1
        roi = [row[x0:x1 + 1] for row in img[y0:y1 + 1]]
        framed = [list(r) for r in img]
        for x in range(x0, x1 + 1):
            framed[y0][x] = framed[y1][x] = (255, 0, 0)
        for y in range(y0, y1 + 1):
            framed[y][x0] = framed[y][x1] = (255, 0, 0)
        write_png(args.out / f"frame_{t}.png", scale(framed, 2))
        write_png(args.out / f"roi_{t}.png", scale(roi, 3))
        p = probs.get(t)
        top = ""
        if p:
            top = ", ".join(f"{CLASSES[i] if i < len(CLASSES) else i}={p[i]:.2f}"
                            for i in sorted(range(len(p)), key=lambda i: -p[i])[:3])
        summary = predictions.get(t, f"top3: {top}" if top else "(không có dự đoán)")
        print(f"t={t} ms -> frame_{t}.png, roi_{t}.png  {summary}")
    if not dumps:
        print("Không thấy dòng DUMP - firmware có phải env esp32s3_qvga_dump không?")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
