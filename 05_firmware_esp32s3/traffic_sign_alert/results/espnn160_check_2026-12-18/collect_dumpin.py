"""Đứng hình HUD ở từng mốc GT của clip dừng hình, đọc 1 dòng DUMPIN (tensor đầu vào) + các CSV,pred của bo.
Firmware: env esp32s3_qvga_dumpin. Chạy: python collect_dumpin.py <out_dir>"""
import csv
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
HOLD_STARTS = {6.0, 17.0, 28.0, 40.8, 51.8, 69.6, 80.6, 113.6, 124.6, 135.6, 146.6}


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    ser = serial.Serial("/dev/cu.usbmodem5D2F0146331", 115200, timeout=1)
    rows = list(csv.DictReader(open(GT)))
    first = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    for i, r in enumerate(rows):
        if i < first:
            continue
        g = float(r["video_s"])
        t = g + 1.5 if round(g, 1) in HOLD_STARTS else g
        hud = subprocess.Popen([str(PY), str(HUD), "--video", str(CLIP), "--canvas", "1512x945", "--hud-width", "420",
                                "--fullscreen", "--start", f"{t:.2f}", "--end", f"{t + 0.2:.2f}", "--out", "/tmp/ce340_dumpin_hud"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(4.0)
        ser.reset_input_buffer()
        lines, got, t0 = [], None, time.time()
        while time.time() - t0 < 30:
            raw = ser.readline()
            if not raw:
                continue
            line = raw.decode("utf-8", "replace")
            lines.append(line)
            if line.startswith("DUMPIN,") and len(line) > 60000:
                got = line.split(",")[1]
            # dừng khi đã có cặp DUMPIN + DUMPOUT (đầu ra của chính khung đó) và vài dòng CSV,pred
            if got and any(x.startswith(f"DUMPOUT,{got},") for x in lines) and \
                    sum(1 for x in lines if x.startswith("CSV,pred")) >= 4:
                break
        hud.terminate()
        hud.wait(timeout=5)
        (out / f"gt{i:02d}_{t:06.2f}.log").write_text("".join(lines), encoding="utf-8")
        print(i, r["class_id"], f"t={t:.2f}", "DUMPIN" if got else "KHONG CO DUMPIN", flush=True)
    ser.close()


if __name__ == "__main__":
    main()
