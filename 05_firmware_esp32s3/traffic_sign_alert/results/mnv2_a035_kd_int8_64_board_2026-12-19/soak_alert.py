"""Ghi log traffic_sign_alert trong N giây rồi tóm tắt FPS, ms/khung, reset, lỗi. python soak_alert.py <giây> <log>"""
import glob
import statistics
import sys
import time

import serial

secs, out = float(sys.argv[1]), sys.argv[2]
port = sorted(glob.glob("/dev/cu.usbmodem*"))[0]
s = serial.Serial(port, 115200, timeout=1)
s.dtr = False
s.rts = True
time.sleep(0.1)
s.rts = False  # reset bo để lấy cả log khởi động (CSV,model, CSV,arena)
t0 = time.time()
with open(out, "w", encoding="utf-8") as f:
    while time.time() - t0 < secs:
        raw = s.readline()
        if raw:
            f.write(f"{time.time():.3f} " + raw.decode("utf-8", "replace"))
lines = open(out, encoding="utf-8", errors="replace").read().splitlines()
st = [l.split(" ", 1)[1].split(",") for l in lines if " CSV,status," in l]
st = st[5:]
fps = [float(r[3]) for r in st]
ms = [float(r[14]) for r in st if len(r) > 14]
pred_ms = [float(l.split(",")[-1]) for l in lines if " CSV,pred," in l]
print(f"status {len(st)} dòng | FPS TB {statistics.mean(fps):.2f} min {min(fps):.1f} max {max(fps):.1f}")
if pred_ms:
    print(f"ms/khung (CSV,pred) TB {statistics.mean(pred_ms):.1f} max {max(pred_ms):.1f} ({len(pred_ms)} khung)")
print("rst:", sum("rst:" in l for l in lines), "| Guru/abort:", sum(("Guru" in l or "abort" in l) for l in lines),
      "| task_wdt:", sum("task_wdt: Task watchdog" in l for l in lines), "| stack overflow:",
      sum("stack overflow" in l.lower() for l in lines))
print([l.split(" ", 1)[1] for l in lines if " CSV,arena," in l or " CSV,model," in l or "Arena c" in l][:3])
