"""Đứng hình HUD ở từng mốc biển của clip dừng hình, đọc CSV,pred của bo vài giây, tóm tắt lớp bo trả về.
python sign_loop.py <out.csv> [giây mỗi biển]"""
import collections
import csv
import glob
import subprocess
import sys
import time
from pathlib import Path

import serial

REPO = Path("/Users/duyvu/Downloads/CE340.G12.LT.TTNT - Trí tuệ nhân tạo cho hệ thống nhúng/ce340-edgeai-traffic-sign-motorbike")
HUD = REPO / "05_firmware_esp32s3/traffic_sign_alert/tools/demo_hud.py"
PY = Path.home() / "ce340-viewer-venv/bin/python"
CLIP = Path.home() / "ce340-data/pvd/demo_framed_freeze/demo_pvd_framed_freeze.mp4"
GT = Path.home() / "ce340-data/pvd/demo_framed_freeze/gt.csv"
HOLD = {5.6, 13.4, 27.2, 40.8, 51.6, 69.6, 80.6, 113.2, 124.6, 135.6, 146.6}
L = ["P.102", "P.123a", "P.123b", "P.124a", "P.104", "R.303", "40", "50", "60", "W.245", "nen"]

out, secs = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 6
ser = serial.Serial(sorted(glob.glob("/dev/cu.usbmodem*"))[0], 115200, timeout=0.5)
rows = []
for r in csv.DictReader(open(GT)):
    g, cls = float(r["video_s"]), int(r["class_id"])
    t = g + 1.0 if round(g, 1) in HOLD else g
    hud = subprocess.Popen([str(PY), str(HUD), "--video", str(CLIP), "--canvas", "1512x945", "--hud-width", "420",
                            "--fullscreen", "--start", f"{t:.2f}", "--end", f"{t + 0.2:.2f}", "--out", "/tmp/ce340_hud_loop"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(3.5)
    ser.reset_input_buffer()
    c, alerts, t0 = collections.Counter(), [], time.time()
    while time.time() - t0 < secs:
        line = ser.readline().decode("utf-8", "replace")
        if line.startswith("CSV,pred,"):
            p = line.split(",")
            c[int(p[3])] += 1
        elif line.startswith("CSV,alert,"):
            alerts.append(line.split(",")[4])
    hud.terminate()
    hud.wait(timeout=5)
    n = sum(c.values())
    top = c.most_common(1)[0][0] if n else -1
    rows.append({"t": f"{t:.2f}", "gt": L[cls], "frames": n, "top": L[top] if top >= 0 else "",
                 "top_share": f"{c[top] / n:.2f}" if n else "", "gt_share": f"{c[cls] / n:.2f}" if n else "",
                 "alerts": ";".join(alerts)})
    print(rows[-1], flush=True)
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print("đúng lớp đa số:", sum(r["top"] == r["gt"] for r in rows), "/", len(rows))
