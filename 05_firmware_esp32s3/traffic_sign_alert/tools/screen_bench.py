#!/usr/bin/env python3
"""Bench test tự động: chiếu ảnh biển lên màn laptop trước camera ESP32, đọc Serial cùng lúc.

Firmware: traffic_sign_alert (có CSV,view ~1 khung/s, 460800 baud).
  calibrate : bật lần lượt từng ô sáng trên màn hình, đo độ sáng trong ảnh CSV,view
              -> suy ra vùng màn hình nằm trong ROI của bo (calib.json).
  run       : chiếu từng ảnh trong danh sách vừa khít vùng ROI, giữ --hold giây, xen màn nền --gap giây.
              Ghi toàn bộ dòng Serial kèm thời gian máy tính vào <out>/serial.log và lịch chiếu vào
              <out>/timeline.csv để chấm bằng bench_score.py.
              Dòng có image = __BLACK__ : tắt màn (đen) để thử nhánh "camera bị che / quá tối".
              --label : in mã mẫu + lớp đúng ở đáy màn hình (ngoài ROI) cho người xem video.
"""
from __future__ import annotations

import argparse
import base64
import csv
import io
import json
import threading
import time
import tkinter as tk
from pathlib import Path

import serial
from PIL import Image, ImageTk


class SerialTap(threading.Thread):
    def __init__(self, port: str, baud: int, log_path: Path):
        super().__init__(daemon=True)
        self.ser = serial.Serial(port, baud, timeout=0.2)
        self.log = open(log_path, "w", encoding="utf-8")
        self.lock = threading.Lock()
        self.last_view: tuple[float, list[str]] | None = None
        self.stop = False

    def run(self) -> None:
        buf = b""
        while not self.stop:
            buf += self.ser.read(65536)
            while b"\n" in buf:
                raw, buf = buf.split(b"\n", 1)
                t = time.time()
                line = raw.decode("utf-8", "replace").strip()
                i = line.find("CSV,")
                if i < 0:
                    continue
                line = line[i:]
                if line.startswith("CSV,view,"):
                    with self.lock:
                        self.last_view = (t, line.split(",", 16))
                    self.log.write(f"{t:.3f} {','.join(line.split(',', 16)[:16])}\n")
                else:
                    self.log.write(f"{t:.3f} {line}\n")
                self.log.flush()

    def view_after(self, t0: float, timeout: float = 6.0):
        end = time.time() + timeout
        while time.time() < end:
            with self.lock:
                v = self.last_view
            if v and v[0] > t0:
                return v
            time.sleep(0.05)
        return None


def view_image(fields: list[str]) -> Image.Image:
    return Image.open(io.BytesIO(base64.b64decode(fields[16]))).convert("L")


class Screen:
    def __init__(self):
        self.root = tk.Tk()
        self.root.attributes("-fullscreen", True)
        self.root.configure(bg="black")
        self.root.update()
        time.sleep(1.5)  # macOS fullscreen animation
        self.root.update()
        self.W, self.H = self.root.winfo_width(), self.root.winfo_height()
        self.canvas = tk.Canvas(self.root, width=self.W, height=self.H, bg="black", highlightthickness=0)
        self.canvas.pack()
        self._img = None
        self._tex = None

    def texture(self) -> None:
        """Nền nhiễu tĩnh, tối (0-70): tránh khung phẳng làm firmware báo "camera bị che" khi calibrate."""
        import numpy as np
        rng = np.random.default_rng(0)
        blk = rng.integers(0, 70, (self.H // 24 + 1, self.W // 24 + 1), dtype=np.uint8)
        im = Image.fromarray(np.kron(blk, np.ones((24, 24), np.uint8))[: self.H, : self.W]).convert("RGB")
        self._tex = ImageTk.PhotoImage(im)

    def fill(self, color: str) -> None:
        self.canvas.delete("all")
        self.canvas.configure(bg="black" if color == "texture" else color)
        if color == "texture" and self._tex is not None:
            self.canvas.create_image(0, 0, image=self._tex, anchor="nw")
        self.root.update()

    def rect(self, x0, y0, x1, y1, color="white", bg="black") -> None:
        self.canvas.delete("all")
        self.canvas.configure(bg="black" if bg == "texture" else bg)
        if bg == "texture" and self._tex is not None:
            self.canvas.create_image(0, 0, image=self._tex, anchor="nw")
        self.canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline=color)
        self.root.update()

    def label(self, text: str) -> None:
        if text:
            self.canvas.create_text(self.W // 2, self.H - 30, text=text, fill="white",
                                    font=("Helvetica", 28, "bold"))
            self.root.update()

    def image(self, path: Path, box: tuple[int, int, int, int], bg="#808080") -> None:
        x0, y0, x1, y1 = box
        im = Image.open(path).convert("RGB").resize((x1 - x0, y1 - y0), Image.LANCZOS)
        self._img = ImageTk.PhotoImage(im)
        self.canvas.delete("all")
        self.canvas.configure(bg=bg)
        self.canvas.create_image(x0, y0, image=self._img, anchor="nw")
        self.root.update()

    def wait(self, sec: float) -> None:
        end = time.time() + sec
        while time.time() < end:
            self.root.update()
            time.sleep(0.03)


def calibrate(scr: Screen, tap: SerialTap, cols: int, rows: int, out: Path) -> dict:
    cw, ch = scr.W / cols, scr.H / rows
    scr.texture()
    scr.fill("texture"); scr.wait(2.5)
    v = tap.view_after(time.time() - 0.01)
    if not v:
        raise SystemExit("Không nhận được CSV,view - kiểm tra firmware/baud/cổng")
    dark = view_image(v[1])
    fw, fh = int(v[1][3]), int(v[1][4])
    roi = tuple(int(x) for x in v[1][5:9])
    sx, sy = dark.width / fw, dark.height / fh
    rx0, ry0, rx1, ry1 = roi[0] * sx, roi[1] * sy, (roi[0] + roi[2]) * sx, (roi[1] + roi[3]) * sy
    cells = []
    for r in range(rows):
        for c in range(cols):
            scr.rect(c * cw, r * ch, (c + 1) * cw, (r + 1) * ch, bg="texture")
            scr.wait(1.3)  # >1 khung camera + 1 khung view
            v = tap.view_after(time.time(), 4.0)
            if not v:
                continue
            img = view_image(v[1])
            px = img.load()
            tot = inroi = 0
            mx = my = 0.0
            for y in range(img.height):
                for x in range(img.width):
                    d = px[x, y] - dark.getpixel((x, y))
                    if d > 40:
                        tot += 1; mx += x; my += y
                        if rx0 <= x < rx1 and ry0 <= y < ry1:
                            inroi += 1
            cells.append({"c": c, "r": r, "bright_px": tot, "in_roi_px": inroi,
                          "cx": mx / tot if tot else None, "cy": my / tot if tot else None})
            print(f"cell {c},{r}: bright={tot} in_roi={inroi}", flush=True)
    scr.fill("black")
    # Ô màn hình có phần lớn điểm sáng rơi vào ROI -> hộp bao trên màn hình
    hit = [k for k in cells if k["bright_px"] > 30 and k["in_roi_px"] >= 0.5 * k["bright_px"]]
    calib = {"screen": [scr.W, scr.H], "grid": [cols, rows], "roi_frame": roi, "frame": [fw, fh],
             "cells": cells}
    if hit:
        x0 = min(k["c"] for k in hit) * cw; x1 = (max(k["c"] for k in hit) + 1) * cw
        y0 = min(k["r"] for k in hit) * ch; y1 = (max(k["r"] for k in hit) + 1) * ch
        calib["roi_screen"] = [round(x0), round(y0), round(x1), round(y1)]
    (out / "calib.json").write_text(json.dumps(calib, indent=1), encoding="utf-8")
    print("roi_screen:", calib.get("roi_screen"), flush=True)
    return calib


def run(scr: Screen, tap: SerialTap, samples: list[dict], img_dir: Path, box, hold: float, gap: float,
        out: Path, label: bool = False) -> None:
    with open(out / "timeline.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["order", "sample_id", "case", "class_id", "class_name", "image", "t_on", "t_off"])
        scr.fill("#808080"); scr.wait(gap)
        for s in samples:
            if s["image"] == "__BLACK__":
                scr.fill("black")
            else:
                scr.image(img_dir / s["image"], box)
                if label:
                    scr.label(f"{s['sample_id']}  ·  {s['class_name']}")
            t_on = time.time()
            scr.wait(hold)
            t_off = time.time()
            scr.fill("#808080")
            w.writerow([s["order"], s["sample_id"], s["case"], s["class_id"], s["class_name"], s["image"],
                        f"{t_on:.3f}", f"{t_off:.3f}"])
            f.flush()
            print(f"{s['order']:>3} {s['sample_id']} {s['class_name']}", flush=True)
            scr.wait(gap)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["calibrate", "run", "both"])
    ap.add_argument("--port", required=True)
    ap.add_argument("--baud", type=int, default=460800)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--samples", type=Path)
    ap.add_argument("--images", type=Path)
    ap.add_argument("--grid", default="8x6")
    ap.add_argument("--box", help="x0,y0,x1,y1 trên màn hình (bỏ qua calib)")
    ap.add_argument("--hold", type=float, default=5.0)
    ap.add_argument("--gap", type=float, default=2.0)
    ap.add_argument("--label", action="store_true", help="in mã mẫu + lớp đúng ở đáy màn hình")
    ap.add_argument("--only", help="lọc theo cột case, ví dụ de,nen")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    tap = SerialTap(a.port, a.baud, a.out / "serial.log")
    tap.start()
    scr = Screen()
    try:
        box = None
        if a.mode in ("calibrate", "both"):
            cols, rows = map(int, a.grid.split("x"))
            box = calibrate(scr, tap, cols, rows, a.out).get("roi_screen")
        if a.mode in ("run", "both"):
            if a.box:
                box = [int(x) for x in a.box.split(",")]
            if not box:
                box = json.loads((a.out / "calib.json").read_text())["roi_screen"]
            # vuông hoá, giữ tâm
            x0, y0, x1, y1 = box
            side = min(x1 - x0, y1 - y0)
            cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
            box = (cx - side // 2, cy - side // 2, cx + side // 2, cy + side // 2)
            rows = list(csv.DictReader(open(a.samples, encoding="utf-8")))
            if a.only:
                keep = set(a.only.split(","))
                rows = [r for r in rows if r["case"] in keep]
            run(scr, tap, rows, a.images, box, a.hold, a.gap, a.out, a.label)
    finally:
        tap.stop = True
        time.sleep(0.5)
        scr.root.destroy()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
