"""Lọc sự kiện từ events.csv của các phần, xuất candidates.csv và contact sheet lớn để duyệt nhãn."""
import csv
import sys

import cv2
import numpy as np

PARTS = [("rec_pvd_1x.mov", "scan_part1"), ("rec_pvd_1x_part2.mp4", "scan_part2")]
MIN_SCORE, MIN_W = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5, int(sys.argv[2]) if len(sys.argv) > 2 else 30
cands = []
for src, d in PARTS:
    dets = list(csv.DictReader(open(f"{d}/dets.csv")))
    for e in csv.DictReader(open(f"{d}/events.csv")):
        if float(e["max_score"]) < MIN_SCORE or int(e["max_w_px"]) < MIN_W:
            continue
        tb = float(e["t_best"])
        best = max((x for x in dets if abs(float(x["t"]) - tb) < 0.006 and int(x["cls"]) == int(e["class_id"])),
                   key=lambda x: int(x["w"]))
        cands.append({"src": src, **e, "box": [int(best[k]) for k in ("x0", "y0", "x1", "y1")]})
tiles = []
for i, c in enumerate(cands):
    cap = cv2.VideoCapture(c["src"])
    cap.set(cv2.CAP_PROP_POS_MSEC, float(c["t_best"]) * 1000)
    ok, fr = cap.read()
    x0, y0, x1, y1 = c["box"]
    m = int(max(x1 - x0, y1 - y0) * 1.4)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    crop = fr[max(0, cy - m):cy + m, max(0, cx - m):cx + m]
    t = cv2.resize(crop, (200, 200), interpolation=cv2.INTER_CUBIC)
    t = cv2.copyMakeBorder(t, 0, 40, 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    cv2.putText(t, f"C{i} p{c['src'][-5]} {float(c['t_best']):.0f}s", (3, 216), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
    cv2.putText(t, f"{c['class'][:14]} {c['max_w_px']}px {float(c['max_score']):.2f}", (3, 234), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 170), 1)
    tiles.append(t)
cols = 8
while len(tiles) % cols:
    tiles.append(np.full((240, 200, 3), 255, np.uint8))
cv2.imwrite("review_sheet.jpg", np.vstack([np.hstack(tiles[r:r + cols]) for r in range(0, len(tiles), cols)]))
with open("candidates.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["cid", "src", "t_best", "yolo_class_id", "yolo_class", "max_w_px", "max_score", "cx_frac", "cy_frac"])
    for i, c in enumerate(cands):
        w.writerow([i, c["src"], c["t_best"], c["class_id"], c["class"], c["max_w_px"], c["max_score"], c["cx_frac"], c["cy_frac"]])
print(len(cands), "candidates")
