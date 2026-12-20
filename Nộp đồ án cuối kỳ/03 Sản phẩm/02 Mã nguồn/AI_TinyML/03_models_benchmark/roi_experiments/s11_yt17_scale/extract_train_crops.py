"""Cắt crop train từ các sự kiện YOLO đã kiểm bằng mắt (17/12) trong 2 video YouTube ngoài bộ test PVD.

Mỗi sự kiện: lấy mọi khung có box cùng lớp YOLO trong [t0, t1], cắt vuông quanh box với tỉ lệ biển/ô 0.45-0.85,
nhãn theo LABELS (đã sửa lỗi YOLO đọc 50 thành 40/60). Nền âm: biển cấm xe tải, biển quảng cáo, cờ.
Ra: extra_train/<lớp>/<video>_e<id>_<t>_<fill>.jpg + manifest.csv (group = video_e<id> để không chia lẫn).
"""
import csv
from pathlib import Path

import cv2
import numpy as np

CLASS_DIRS = ["00_cam_di_nguoc_chieu", "01_cam_re_trai", "02_cam_re_phai", "03_cam_quay_dau", "04_cam_xe_mo_to",
              "05_vong_xuyen", "06_toc_do_40", "07_toc_do_50", "08_toc_do_60", "09_di_cham", "10_background"]
NAMES = ["cam_di_nguoc_chieu", "cam_re_trai", "cam_re_phai", "cam_quay_dau", "cam_xe_mo_to",
         "vong_xuyen", "toc_do_40", "toc_do_50", "toc_do_60", "di_cham"]
# video -> {event id: nhãn đúng}. 50 bị cắt mép trên (DL #22, #34, #37, #57) bỏ qua.
LABELS = {
    "rec_dl_gZjGA7Xk_0655": {0: 8, 2: 7, 19: 7, 21: 7, 23: 7, 35: 7, 38: 7, 49: 7, 50: 7, 51: 7, 52: 7, 56: 7,
                             1: 0, 3: 10, 5: 10, 6: 10, 9: 10, 17: 10, 26: 10, 27: 10},
    "rec_DZpWmMoiXqo_0625": {4: 0, 26: 0, 5: 10, 10: 10, 22: 10, 23: 10, 7: 10, 33: 10, 35: 10, 11: 10, 19: 10},
}
FILLS = (0.45, 0.6, 0.75, 0.85)
STEP = 2  # lấy 1/2 số khung (10 fps -> 5 fps) để bớt ảnh gần trùng


def main():
    root = Path(__file__).parent
    out = root / "extra_train"
    rows = []
    for vid, labels in LABELS.items():
        scan = root / f"scan_{vid}"
        events = {int(r["id"]): r for r in csv.DictReader(open(scan / "events.csv"))}
        dets = list(csv.DictReader(open(scan / "dets.csv")))
        cap = cv2.VideoCapture(str(root / f"{vid}.mov"))
        for eid, label in labels.items():
            e = events[eid]
            t0, t1, cls = float(e["t0"]), float(e["t1"]), int(e["class_id"])
            sel = [d for d in dets if int(d["cls"]) == cls and t0 - 1e-6 <= float(d["t"]) <= t1 + 1e-6]
            sel = sorted(sel, key=lambda d: float(d["t"]))[::STEP]
            for d in sel:
                x0, y0, x1, y1 = (int(d[k]) for k in ("x0", "y0", "x1", "y1"))
                if max(x1 - x0, y1 - y0) < 24:
                    continue
                cap.set(cv2.CAP_PROP_POS_MSEC, float(d["t"]) * 1000)
                ok, fr = cap.read()
                if not ok:
                    continue
                h, w = fr.shape[:2]
                cx, cy, m = (x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, y1 - y0)
                for fill in FILLS:
                    side = int(m / fill)
                    a0, b0 = int(cx - side / 2), int(cy - side / 2)
                    if a0 < 0 or b0 < 0 or a0 + side > w or b0 + side > h:
                        continue
                    crop = cv2.resize(fr[b0:b0 + side, a0:a0 + side], (128, 128), interpolation=cv2.INTER_AREA)
                    d_out = out / CLASS_DIRS[label]
                    d_out.mkdir(parents=True, exist_ok=True)
                    name = f"yt_{vid[4:8]}_e{eid:02d}_{float(d['t']):06.2f}_f{int(fill * 100)}.jpg"
                    cv2.imwrite(str(d_out / name), crop, [cv2.IMWRITE_JPEG_QUALITY, 92])
                    rows.append({"file": f"{CLASS_DIRS[label]}/{name}", "class_id": label, "group": f"{vid}_e{eid}",
                                 "yolo_class": NAMES[cls], "t": d["t"], "fill": fill, "box_px": m})
    with open(out / "manifest.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    by = {}
    for r in rows:
        by[r["class_id"]] = by.get(r["class_id"], 0) + 1
    print(len(rows), {CLASS_DIRS[k]: v for k, v in sorted(by.items())})


if __name__ == "__main__":
    main()
