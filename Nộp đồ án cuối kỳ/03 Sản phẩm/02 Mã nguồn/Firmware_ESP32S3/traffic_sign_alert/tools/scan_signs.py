"""Dò biển trong clip đã làm chậm về tốc độ thật bằng YOLOv8n VR-TSD 10 lớp, gom theo sự kiện, xuất CSV và contact sheet."""
import argparse
import csv
import os

import cv2
import numpy as np
from ultralytics import YOLO

NAMES = ["cam_di_nguoc_chieu", "cam_re_trai", "cam_re_phai", "cam_quay_dau", "cam_xe_mo_to",
         "vong_xuyen", "toc_do_40", "toc_do_50", "toc_do_60", "di_cham"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--weights", default=os.path.expanduser("~/ce340-precheck/trung_0912/yolo/weights/best.pt"))
    ap.add_argument("--device", default=None, help="Thiết bị YOLO: cpu, mps, 0... (mặc định tự chọn)")
    ap.add_argument("--fps", type=float, default=5.0)
    ap.add_argument("--imgsz", type=int, default=1280)
    ap.add_argument("--conf", type=float, default=0.25)
    ap.add_argument("--gap", type=float, default=1.5)
    ap.add_argument("--out", default="scan")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    model = YOLO(a.weights)
    cap = cv2.VideoCapture(a.video)
    vfps = cap.get(cv2.CAP_PROP_FPS)
    step = max(1, round(vfps / a.fps))
    dets, idx = [], 0
    while True:
        ok = cap.grab()
        if not ok:
            break
        if idx % step == 0:
            _, frame = cap.retrieve()
            r = model.predict(frame, imgsz=a.imgsz, conf=a.conf, verbose=False, device=a.device)[0]
            for b, c, s in zip(r.boxes.xyxy.cpu().numpy(), r.boxes.cls.cpu().numpy(), r.boxes.conf.cpu().numpy()):
                x0, y0, x1, y1 = map(int, b)
                dets.append({"t": idx / vfps, "cls": int(c), "score": float(s), "x0": x0, "y0": y0, "x1": x1, "y1": y1,
                             "w": x1 - x0, "W": frame.shape[1], "H": frame.shape[0]})
        idx += 1
    with open(f"{a.out}/dets.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(dets[0].keys()) if dets else ["t"])
        w.writeheader()
        w.writerows(dets)
    events = []
    for d in sorted(dets, key=lambda d: d["t"]):
        cx = (d["x0"] + d["x1"]) / 2
        hit = None
        for e in events:
            if e["cls"] == d["cls"] and 0 <= d["t"] - e["t1"] <= a.gap and abs(cx - e["cx"]) < 0.25 * d["W"]:
                hit = e
                break
        if hit is None:
            hit = {"cls": d["cls"], "t0": d["t"], "t1": d["t"], "n": 0, "best": d, "smax": 0, "cx": cx}
            events.append(hit)
        hit["t1"], hit["cx"], hit["n"] = d["t"], cx, hit["n"] + 1
        hit["smax"] = max(hit["smax"], d["score"])
        if d["w"] > hit["best"]["w"]:
            hit["best"] = d
    with open(f"{a.out}/events.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "class_id", "class", "t0", "t1", "t_best", "n_det", "max_score", "max_w_px", "frac_w", "cx_frac", "cy_frac"])
        for i, e in enumerate(events):
            b = e["best"]
            w.writerow([i, e["cls"], NAMES[e["cls"]], f"{e['t0']:.2f}", f"{e['t1']:.2f}", f"{b['t']:.2f}", e["n"],
                        f"{e['smax']:.2f}", b["w"], f"{b['w'] / b['W']:.3f}", f"{(b['x0'] + b['x1']) / 2 / b['W']:.2f}",
                        f"{(b['y0'] + b['y1']) / 2 / b['H']:.2f}"])
    tiles = []
    for i, e in enumerate(events):
        b = e["best"]
        cap.set(cv2.CAP_PROP_POS_MSEC, b["t"] * 1000)
        ok, fr = cap.read()
        if not ok:
            continue
        m = max(b["w"], b["y1"] - b["y0"])
        cx, cy = (b["x0"] + b["x1"]) // 2, (b["y0"] + b["y1"]) // 2
        x0, y0 = max(0, cx - m), max(0, cy - m)
        crop = fr[y0:cy + m, x0:cx + m]
        tile = cv2.resize(crop, (160, 160)) if crop.size else np.zeros((160, 160, 3), np.uint8)
        tile = cv2.copyMakeBorder(tile, 0, 34, 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255))
        cv2.putText(tile, f"#{i} {b['t']:.0f}s {e['smax']:.2f}", (2, 174), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 1)
        cv2.putText(tile, f"{NAMES[e['cls']][:16]} {b['w']}px", (2, 190), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 160), 1)
        tiles.append(tile)
    cols = 10
    while len(tiles) % cols:
        tiles.append(np.full((194, 160, 3), 255, np.uint8))
    if tiles:
        rows = [np.hstack(tiles[r:r + cols]) for r in range(0, len(tiles), cols)]
        cv2.imwrite(f"{a.out}/sheet.jpg", np.vstack(rows))
    print(f"frames {idx}, dets {len(dets)}, events {len(events)}")


if __name__ == "__main__":
    main()
