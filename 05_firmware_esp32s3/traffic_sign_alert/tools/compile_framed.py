"""Dựng clip demo 'khung theo từng biển' từ timeline của demo_right: mỗi đoạn cắt phóng quanh vị trí biển lúc to nhất,
để khi HUD phát ở zoom 1 thì biển rơi vào giữa ô ROI của bo với cỡ ~60% ô (hệ số căn trên bo 16/12, lượt aim_z7f).
GT và thời lượng giữ nguyên như demo_right.

Hệ số căn (aim_z7f, camera đã nâng cao): khung 1299 của demo_right, zoom 7 tâm (0.647, 0.077) -> biển 50 nằm giữa ROI
  ở vị trí (0.795, 0.493) của ô video HUD, rộng 0.146 ô (~40% ROI). Lấy biển rộng 0.22 ô (~60% ROI):
  zoom = 0.22 * 1612 / max_w_px = 355 / max_w_px, lệch ngang DX = 0.295, lệch dọc DY = -0.007.

--freeze: dừng hình HOLD giây tại khung biển to nhất mà còn nguyên (không chạm mép khung gốc), ghi vào demo_framed_freeze/.
  Khung to nhất thường là lúc biển sắp ra mép trên, ảnh đầu vào của bo bị cụt (đo 17/12) nên chọn khung sớm hơn.
  Phát thực, biển chỉ nằm trong ROI < 1 s nên bo 3.2 FPS + xác nhận 2 khung không kịp; bản dừng hình dùng để quay demo,
  bản không dừng là kết quả thời gian thực.
"""
import argparse
import csv
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

REF_W, REF_Z, DX, DY = 55.0, 355.0 / 55.0, 0.295, -0.007
PRE, HOLD, OUT_W, OUT_H, FPS = 6.0, 3.0, 1290, 688, 30
SCANS = {"rec_pvd_1x.mov": "scan_part1", "rec_pvd_1x_part2.mp4": "scan_part2"}


def best_whole_det(src, a, cx_frac, cls, margin=3):
    """Box YOLO lớn nhất trong [a, a+PRE] gần vị trí biển, không chạm mép khung gốc.
    Biển tốc độ nhận mọi lớp 40/50/60 vì YOLO hay đọc lẫn; lớp khác phải trùng lớp."""
    best = None
    speed = {6, 7, 8}
    for d in csv.DictReader(open(f"{SCANS[src]}/dets.csv")):
        dc = int(d["cls"])
        if not (dc == cls or (cls in speed and dc in speed)):
            continue
        t = float(d["t"])
        if not a <= t <= a + PRE + 0.05:
            continue
        x0, y0, x1, y1, W, H = (int(d[k]) for k in ("x0", "y0", "x1", "y1", "W", "H"))
        if abs((x0 + x1) / 2 / W - cx_frac) > 0.08 or y0 < margin or x1 > W - margin or y1 > H - margin:
            continue
        if best is None or x1 - x0 > best[3]:
            best = (t, (x0 + x1) / 2 / W, (y0 + y1) / 2 / H, x1 - x0)
    return best


def crop(frame, z, fx, fy):
    h, w = frame.shape[:2]
    cw, ch = int(w / z), int(h / z)
    x0, y0 = int(fx * w - cw / 2), int(fy * h - ch / 2)
    out = np.zeros((ch, cw, 3), frame.dtype)
    sx0, sy0, sx1, sy1 = max(0, x0), max(0, y0), min(w, x0 + cw), min(h, y0 + ch)
    if sx1 > sx0 and sy1 > sy0:
        out[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = frame[sy0:sy1, sx0:sx1]
    return cv2.resize(out, (OUT_W, OUT_H), interpolation=cv2.INTER_CUBIC)


def remap_gt(gt_rows, segs, freeze_segs):
    """Đổi mốc GT của demo_right sang clip dừng hình. freeze_segs: seg -> giây dừng hình tính từ đầu đoạn.
    Mốc GT của biển chính dời về lúc bắt đầu dừng hình, nội dung trước đó sớm lên HOLD giây."""
    out = []
    for r in gt_rows:
        g = float(r["video_s"])
        seg = max((s for s in segs if float(s["demo_from_s"]) <= g + 1e-6), key=lambda s: float(s["demo_from_s"]))
        s0 = float(seg["demo_from_s"])
        if seg["seg"] in freeze_segs:
            u, h = g - s0 - HOLD, freeze_segs[seg["seg"]]
            if abs(u - PRE) < 1e-6:
                g = s0 + h
            else:
                g = s0 + u if u < h else s0 + HOLD + u
        out.append({**r, "video_s": f"{g:.2f}"})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--freeze", action="store_true")
    ap.add_argument("--codec", default="h264_videotoolbox" if sys.platform == "darwin" else "libx264")
    args = ap.parse_args()
    freeze = args.freeze
    out_dir = Path("demo_framed_freeze" if freeze else "demo_framed")
    out_dir.mkdir(exist_ok=True)
    name = "demo_pvd_framed_freeze.mp4" if freeze else "demo_pvd_framed.mp4"
    cands = {(r["src"], round(float(r["t_best"]), 2)): r for r in csv.DictReader(open("candidates.csv"))}
    segs = list(csv.DictReader(open("demo_right/timeline.csv")))
    vw = cv2.VideoWriter(str(out_dir / "raw.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), FPS, (OUT_W, OUT_H))
    params, freeze_segs = [], {}
    for s in segs:
        src = {"rec_pvd_1x.mov": "rec_pvd_1x.mov", "rec_pvd_1x_part2.mp4": "rec_pvd_1x_part2.mp4"}[s["src"]]
        a, b = float(s["src_from_s"]), float(s["src_to_s"])
        mark = s["marks"].split(";")[0]
        cls = int(mark.split(":")[0])
        hold_s = PRE
        if cls >= 0:
            c = cands[(src, round(a + PRE, 2))]
            bx, by, bw = float(c["cx_frac"]), float(c["cy_frac"]), float(c["max_w_px"])
            if freeze:
                whole = best_whole_det(src, a, bx, cls)
                if whole:
                    hold_s, bx, by, bw = whole[0] - a, whole[1], whole[2], whole[3]
            z = float(np.clip(REF_Z * REF_W / bw, 3.0, 10.0))
            fx, fy = bx - DX / z, by - DY / z
        else:
            z, fx, fy = 4.0, 0.70, 0.10
        params.append((s["seg"], src, a, b, cls, round(z, 2), round(fx, 3), round(fy, 3), round(hold_s, 2)))
        hold_at = int(round(hold_s * FPS)) if (freeze and cls >= 0) else 0
        if hold_at:
            freeze_segs[s["seg"]] = hold_at / FPS
        cap = cv2.VideoCapture(src)
        cap.set(cv2.CAP_PROP_POS_MSEC, a * 1000)
        n = int(round((b - a) * FPS))
        for i in range(n):
            ok, f = cap.read()
            if not ok:
                break
            img = crop(f, z, fx, fy)
            if i == hold_at:
                for _ in range(int(HOLD * FPS)):
                    vw.write(img)
            vw.write(img)
    vw.release()
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(out_dir / "raw.mp4"), "-c:v", args.codec,
                    "-b:v", "10M", "-pix_fmt", "yuv420p", str(out_dir / name)], check=True)
    with open(out_dir / "framing.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["seg", "src", "src_from_s", "src_to_s", "class_id", "zoom", "center_x", "center_y", "hold_s"])
        w.writerows(params)
    gt_rows = list(csv.DictReader(open("demo_right/gt.csv")))
    with open(out_dir / "gt.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(gt_rows[0].keys()))
        w.writeheader()
        w.writerows(remap_gt(gt_rows, segs, freeze_segs) if freeze else gt_rows)
    print(len(params), "đoạn ->", out_dir / name)


if __name__ == "__main__":
    main()
