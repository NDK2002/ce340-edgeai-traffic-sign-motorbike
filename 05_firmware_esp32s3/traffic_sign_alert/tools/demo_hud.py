#!/usr/bin/env python3
"""Phát video đường phố cho camera ESP32 nhìn, đồng thời đọc Serial và vẽ HUD số liệu bên cạnh.

- Vùng video (trái) là thứ camera nhìn vào. HUD (phải) nằm ngoài khung camera, dùng để quay màn hình làm bằng chứng.
- Mỗi dòng Serial được gắn thời điểm video lúc nhận → chấm đúng / sai lớp / sót / báo nhầm theo ground truth.
- Phím: Space dừng/chạy, 0-9 đánh dấu biển lớp đó ở thời điểm hiện tại (tạo GT), x xoá mốc cuối,
  , . tua -5/+5 giây, n / b nhảy tới biển GT kế tiếp / trước và dừng (để căn camera), q hoặc Esc thoát.
"""

from __future__ import annotations

import argparse
import csv
import json
import threading
import time
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

CLASS_LABELS = [
    "P.102 cam nguoc chieu",
    "P.123a cam re trai",
    "P.123b cam re phai",
    "P.124a cam quay dau",
    "P.104 cam xe may",
    "R.303 vong xuyen",
    "P.127 toc do 40",
    "P.127 toc do 50",
    "P.127 toc do 60",
    "W.245 di cham",
    "nen (khong bien)",
]
NUM_SIGNS = 10


def label(cls: int) -> str:
    return CLASS_LABELS[cls] if 0 <= cls < len(CLASS_LABELS) else "--"


def fmt_t(sec: float) -> str:
    sec = max(0.0, sec)
    return f"{int(sec // 60):02d}:{sec % 60:04.1f}"


# ---------- Chấm điểm (thuần Python, có test) ----------

@dataclass
class GtEvent:
    video_s: float
    cls: int


@dataclass
class Alert:
    video_s: float
    cls: int
    score: float
    verdict: str = ""


def load_gt(path: Path) -> list[GtEvent]:
    events = []
    with path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            events.append(GtEvent(float(row["video_s"]), int(row["class_id"])))
    return sorted(events, key=lambda e: e.video_s)


def score_events(gt: list[GtEvent], alerts: list[Alert], pre: float, post: float, now_s: float | None = None) -> dict:
    """Mỗi mốc GT có cửa sổ [t-pre, t+post]. Cảnh báo đúng lớp trong cửa sổ = đúng, khác lớp = sai lớp,
    không có = sót. Cảnh báo không rơi vào cửa sổ nào = báo nhầm. now_s: chỉ chấm mốc đã hết cửa sổ."""
    used: set[int] = set()
    res = {"dung": 0, "sai_lop": 0, "sot": 0, "bao_nham": 0, "cho": 0}
    for a in alerts:
        a.verdict = ""
    for g in gt:
        lo, hi = g.video_s - pre, g.video_s + post
        if now_s is not None and now_s < hi:
            res["cho"] += 1
            continue
        inside = [i for i, a in enumerate(alerts) if i not in used and lo <= a.video_s <= hi]
        hit = next((i for i in inside if alerts[i].cls == g.cls), None)
        if hit is not None:
            res["dung"] += 1
            used.add(hit)
            alerts[hit].verdict = "DUNG"
        elif inside:
            res["sai_lop"] += 1
            used.add(inside[0])
            alerts[inside[0]].verdict = "SAI LOP"
        else:
            res["sot"] += 1
    in_any = lambda t: any(g.video_s - pre <= t <= g.video_s + post for g in gt)
    for i, a in enumerate(alerts):
        if i not in used and not in_any(a.video_s):
            res["bao_nham"] += 1
            a.verdict = "BAO NHAM"
    return res


# ---------- Trạng thái đọc từ Serial ----------

@dataclass
class HudState:
    fps: float = 0.0
    frame_ms: float = 0.0
    frame_max_ms: float = 0.0
    confirm: int = 0
    blur_skipped: int = 0
    sharpness: float = 0.0
    brightness: float = 0.0
    pred: tuple = (-1, 0.0, -1, 0.0, 0.0)
    pred_host_t: float = 0.0
    arena: str = ""
    model: str = ""
    cfg: str = ""
    aim: bool = False
    marks: int = 0
    lines: int = 0
    alerts: list = field(default_factory=list)
    fps_hist: deque = field(default_factory=lambda: deque(maxlen=600))
    sign_score_hist: deque = field(default_factory=lambda: deque(maxlen=600))
    status_rows: list = field(default_factory=list)


def apply_line(st: HudState, line: str, video_s: float, host_t: float) -> None:
    if not line.startswith("CSV,") or line.startswith("CSV,#"):
        return
    p = line.strip().split(",")
    kind = p[1]
    try:
        if kind == "status" and len(p) >= 12:
            st.fps, st.sharpness, st.brightness = float(p[3]), float(p[7]), float(p[6])
            st.frame_ms, st.frame_max_ms = float(p[10]), float(p[11])
            if len(p) >= 18:
                st.blur_skipped, st.confirm = int(p[16]), int(p[17])
            st.fps_hist.append((host_t, st.fps))
            st.status_rows.append((st.fps, st.frame_ms))
        elif kind == "pred" and len(p) >= 9:
            st.pred = (int(p[3]), float(p[4]), int(p[5]), float(p[6]), float(p[7]))
            st.pred_host_t = host_t
            sign = st.pred[1] if 0 <= st.pred[0] < NUM_SIGNS else 0.0
            st.sign_score_hist.append((host_t, sign))
        elif kind == "alert" and len(p) >= 6:
            st.alerts.append(Alert(video_s, int(p[3]), float(p[5])))
        elif kind == "arena" and len(p) >= 5:
            st.arena = f"arena {int(p[3]) // 1024} KB {p[4]}"
        elif kind == "model" and len(p) >= 5:
            st.model = f"{p[2]} {p[3]} {p[4]}"
        elif kind == "cfg" and len(p) >= 4:
            st.cfg = f"{p[2]} ROI{p[3]}" + (" auto_roi" if p[4:5] == ["1"] else "")
        elif kind == "aim" and len(p) >= 4:
            st.aim = p[3] == "1"
        elif kind == "mark" and len(p) >= 4:
            st.marks = int(p[3])
    except (ValueError, IndexError):
        pass


# ---------- Serial ----------

class SerialReader(threading.Thread):
    def __init__(self, port: str, baud: int, st: HudState, lock: threading.Lock, clock, raw_log, events_csv):
        super().__init__(daemon=True)
        self.port, self.baud, self.st, self.lock, self.clock = port, baud, st, lock, clock
        self.raw_log, self.events = raw_log, events_csv
        self.error = ""
        self.stop = threading.Event()

    def run(self) -> None:
        import serial

        try:
            ser = serial.Serial(self.port, self.baud, timeout=0.2)
        except serial.SerialException as exc:
            self.error = str(exc)
            return
        with ser:
            while not self.stop.is_set():
                raw = ser.readline()
                if not raw:
                    continue
                line = raw.decode("utf-8", errors="replace")
                host_t = time.time()
                video_s = self.clock()
                self.raw_log.write(line)
                self.raw_log.flush()
                if line.startswith("CSV,") and not line.startswith("CSV,#"):
                    self.events.writerow([f"{host_t:.3f}", f"{video_s:.2f}", line.strip()])
                with self.lock:
                    self.st.lines += 1
                    apply_line(self.st, line, video_s, host_t)


# ---------- Vẽ ----------

def crop_zoom(frame, zoom: float, fx: float, fy: float):
    """Cắt vùng 1/zoom quanh (fx, fy). Phần vượt ra ngoài khung được tô đen, để dời biển vào đúng ô ROI của bo."""
    if zoom <= 1.0:
        return frame
    import numpy as np

    h, w = frame.shape[:2]
    cw, ch = int(w / zoom), int(h / zoom)
    x0, y0 = int(fx * w - cw / 2), int(fy * h - ch / 2)
    out = np.zeros((ch, cw, 3), frame.dtype)
    sx0, sy0 = max(0, x0), max(0, y0)
    sx1, sy1 = min(w, x0 + cw), min(h, y0 + ch)
    if sx1 > sx0 and sy1 > sy0:
        out[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = frame[sy0:sy1, sx0:sx1]
    return out


def draw_hud(cv2, np, panel, st: HudState, video_s: float, args, res: dict | None, gt_n: int, err: str):
    panel[:] = (24, 24, 24)
    W = panel.shape[1]
    y = 0

    def text(s, size=0.55, color=(230, 230, 230), bold=1, dy=26, x=16):
        nonlocal y
        y += dy
        cv2.putText(panel, s, (x, y), cv2.FONT_HERSHEY_SIMPLEX, size, color, bold, cv2.LINE_AA)

    text("ESP32-S3 + OV3660 | TFLite Micro INT8", 0.5, (150, 200, 255))
    text(f"{st.model or 'model ?'} | {st.cfg or 'cfg ?'}", 0.45, (170, 170, 170), dy=22)
    text(f"{st.arena or 'arena ?'} | serial {st.lines} dong", 0.45, (170, 170, 170), dy=22)
    text(f"FPS {st.fps:4.1f}", 1.3, (90, 255, 120), 2, dy=52)
    text(f"xu ly khung {st.frame_ms:5.0f} ms (max {st.frame_max_ms:4.0f})", 0.55, dy=30)
    text(f"xac nhan {st.confirm} khung | bo khung nhoe {st.blur_skipped}/s", 0.5, (180, 180, 180), dy=24)
    text(f"do net {st.sharpness:4.1f} | do sang {st.brightness:4.0f}", 0.5, (180, 180, 180), dy=24)

    c1, s1, c2, s2, bg = st.pred
    stale = time.time() - st.pred_host_t > 2.0
    text("MODEL DANG THAY (moi khung)", 0.5, (150, 200, 255), dy=36)
    col = (120, 120, 120) if stale else ((90, 220, 255) if 0 <= c1 < NUM_SIGNS else (200, 200, 200))
    text(f"{label(c1)}", 0.65, col, 2, dy=28)
    bx, by, bw = 16, y + 10, W - 32
    cv2.rectangle(panel, (bx, by), (bx + bw, by + 14), (80, 80, 80), 1)
    cv2.rectangle(panel, (bx, by), (bx + int(bw * min(1.0, s1)), by + 14), col, -1)
    y += 24
    text(f"diem {s1:.2f} | thu 2: {label(c2)} {s2:.2f} | nen {bg:.2f}", 0.45, (190, 190, 190), dy=24)

    gx0, gy0, gw, gh = 16, y + 14, W - 32, 60
    cv2.rectangle(panel, (gx0, gy0), (gx0 + gw, gy0 + gh), (70, 70, 70), 1)
    now = time.time()
    pts = [(gx0 + int(gw * (1 - (now - t) / 15.0)), gy0 + gh - int(gh * v)) for t, v in st.sign_score_hist if now - t < 15]
    if len(pts) > 1:
        cv2.polylines(panel, [np.array(pts, np.int32)], False, (90, 220, 255), 1, cv2.LINE_AA)
    thr_y = gy0 + gh - int(gh * 0.6)
    cv2.line(panel, (gx0, thr_y), (gx0 + gw, thr_y), (60, 60, 160), 1)
    y = gy0 + gh
    text("diem bien 15 s gan nhat (vach do = nguong 0.6)", 0.4, (150, 150, 150), dy=18)

    text(f"CANH BAO ({len(st.alerts)})", 0.5, (150, 200, 255), dy=32)
    for a in st.alerts[-6:][::-1]:
        vc = {"DUNG": (90, 255, 120), "SAI LOP": (0, 165, 255), "BAO NHAM": (80, 80, 255)}.get(a.verdict, (230, 230, 230))
        text(f"{fmt_t(a.video_s)}  {label(a.cls)}  {a.score:.2f}  {a.verdict}", 0.45, vc, dy=22)
    if res is not None:
        y = max(y, panel.shape[0] - 120)
        text(f"GT {gt_n} bien | dung {res['dung']}  sai lop {res['sai_lop']}  sot {res['sot']}", 0.55, (255, 255, 255), dy=26)
        text(f"bao nham {res['bao_nham']} | dang cho {res['cho']}", 0.55, (255, 255, 255), dy=26)
    y = panel.shape[0] - 46
    mode = f"zoom {args.zoom:.1f}x" + (f" | toc do {args.speed:.2f}x" if args.speed != 1.0 else "")
    text(f"video {fmt_t(video_s)} | {mode}" + (" | NGAM" if st.aim else ""), 0.45, (170, 170, 170), dy=20)
    if err:
        text(f"SERIAL: {err[:48]}", 0.45, (80, 80, 255), dy=20)


# ---------- Chương trình chính ----------

def write_summary(out: Path, args, st: HudState, gt: list[GtEvent], res: dict | None) -> None:
    rows = st.status_rows
    mean = lambda xs: sum(xs) / len(xs) if xs else 0.0
    summary = {
        "thoi_diem": datetime.now().isoformat(timespec="seconds"),
        "video": str(args.video),
        "zoom": args.zoom,
        "toc_do_phat": args.speed,
        "model": st.model,
        "cfg": st.cfg,
        "arena": st.arena,
        "fps_tb": round(mean([r[0] for r in rows]), 2),
        "xu_ly_khung_tb_ms": round(mean([r[1] for r in rows]), 1),
        "so_giay_status": len(rows),
        "canh_bao": [{"video_s": round(a.video_s, 2), "lop": a.cls, "diem": a.score, "ket_qua": a.verdict}
                     for a in st.alerts],
        "gt": str(args.gt) if args.gt else None,
        "cua_so_gt_s": [args.pre, args.post],
        "ket_qua": res,
    }
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [
        f"# Lượt chạy {out.name}",
        "",
        f"- Video: `{args.video}`, zoom {args.zoom}x, tốc độ phát {args.speed}x",
        f"- Model: {st.model} | {st.cfg} | {st.arena}",
        f"- FPS trung bình {summary['fps_tb']}, xử lý khung trung bình {summary['xu_ly_khung_tb_ms']} ms "
        f"({len(rows)} dòng CSV,status)",
        f"- Cảnh báo: {len(st.alerts)}",
    ]
    if res is not None:
        lines.append(f"- GT {len(gt)} biển, cửa sổ [-{args.pre}, +{args.post}] s: đúng {res['dung']}, "
                     f"sai lớp {res['sai_lop']}, sót {res['sot']}, báo nhầm {res['bao_nham']}")
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--video", type=Path, required=True, help="file video đã quay màn hình (.mov/.mp4)")
    ap.add_argument("--port", help="cổng Serial của bo, ví dụ /dev/cu.usbmodem1101 hoặc COM3")
    ap.add_argument("--baud", type=int, default=115200)
    ap.add_argument("--gt", type=Path, help="CSV video_s,class_id để chấm điểm (tạo bằng phím 0-9)")
    ap.add_argument("--pre", type=float, default=2.0, help="cửa sổ GT: giây trước mốc")
    ap.add_argument("--post", type=float, default=3.0, help="cửa sổ GT: giây sau mốc")
    ap.add_argument("--zoom", type=float, default=1.0, help=">1: cắt phóng vùng video (mô phỏng ống kính góc hẹp)")
    ap.add_argument("--center", default="0.70,0.35", help="tâm vùng zoom theo tỉ lệ x,y của khung (chỉ dùng khi --zoom > 1)")
    ap.add_argument("--speed", type=float, default=1.0, help="tốc độ phát (khác 1 phải ghi rõ khi báo cáo)")
    ap.add_argument("--start", type=float, default=0.0, help="giây bắt đầu")
    ap.add_argument("--end", type=float, default=0.0, help="giây kết thúc (0 = hết video)")
    ap.add_argument("--canvas", default="1800x900", help="kích thước cửa sổ WxH")
    ap.add_argument("--hud-width", type=int, default=470)
    ap.add_argument("--fullscreen", action="store_true")
    ap.add_argument("--pos", help="vị trí góc trái-trên cửa sổ x,y (màn ngoài trên macOS thường là 1512,0)")
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parent.parent / "logs")
    args = ap.parse_args()

    import cv2
    import numpy as np

    cap = cv2.VideoCapture(str(args.video))
    if not cap.isOpened():
        print(f"Không mở được video {args.video}")
        return 2
    vfps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    nframes = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    end_s = args.end if args.end > 0 else (nframes / vfps if nframes else 1e9)
    fx, fy = (float(v) for v in args.center.split(","))
    cw, ch = (int(v) for v in args.canvas.lower().split("x"))
    vw = cw - args.hud_width
    vh = min(ch, int(vw * 9 / 16))

    out = args.out / f"hud_{datetime.now():%Y%m%d_%H%M%S}"
    out.mkdir(parents=True, exist_ok=True)
    gt = load_gt(args.gt) if args.gt else []
    marks: list[GtEvent] = []
    st, lock = HudState(), threading.Lock()
    pos = {"s": args.start}

    raw_log = (out / "serial.log").open("w", encoding="utf-8", newline="")
    ev_file = (out / "events.csv").open("w", encoding="utf-8", newline="")
    events = csv.writer(ev_file)
    events.writerow(["host_time", "video_s", "line"])
    reader = None
    if args.port:
        reader = SerialReader(args.port, args.baud, st, lock, lambda: pos["s"], raw_log, events)
        reader.start()

    win = "CE340 demo"
    cv2.namedWindow(win, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(win, cw, ch)
    if args.pos:
        px, py = (int(v) for v in args.pos.split(","))
        cv2.moveWindow(win, px, py)
    if args.fullscreen:
        cv2.setWindowProperty(win, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
    canvas = np.zeros((ch, cw, 3), np.uint8)

    def seek(sec: float) -> int:
        idx = max(0, int(sec * vfps))
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        return idx

    idx = seek(args.start)
    wall0, pos0 = time.monotonic(), args.start
    paused, finished, frame, dirty, shown_once = False, False, None, False, False
    summary_done = False
    print(f"Ghi log vào {out}")
    while True:
        if not paused and not finished:
            target = pos0 + (time.monotonic() - wall0) * args.speed
            skipped = 0
            while (idx + 1) / vfps < target and skipped < 30:
                cap.grab()
                idx += 1
                skipped += 1
            if idx / vfps <= target:
                ok, f = cap.read()
                if not ok or idx / vfps >= end_s:
                    finished = True
                else:
                    frame = f
                    pos["s"] = idx / vfps
                    idx += 1
        if frame is not None:
            view = crop_zoom(frame, args.zoom, fx, fy)
            canvas[:] = 0
            y0 = (ch - vh) // 2
            canvas[y0:y0 + vh, :vw] = cv2.resize(view, (vw, vh), interpolation=cv2.INTER_AREA)
        with lock:
            res = score_events(gt, st.alerts, args.pre, args.post, None if finished else pos["s"]) if gt else None
            draw_hud(cv2, np, canvas[:, vw:], st, pos["s"], args, res, len(gt), reader.error if reader else "")
        if finished and not summary_done:
            # ghi kết quả ngay khi hết video, không phụ thuộc người bấm q
            with lock:
                write_summary(out, args, st, gt, score_events(gt, st.alerts, args.pre, args.post) if gt else None)
            summary_done = True
        if finished:
            cv2.putText(canvas, "HET VIDEO - q de thoat", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 255), 2)
        cv2.imshow(win, canvas)
        if args.fullscreen and not shown_once:
            # macOS: phải đặt lại toàn màn sau khi cửa sổ đã hiện, nếu không cửa sổ bị thu nhỏ và lệch khung đã căn
            cv2.waitKey(300)
            cv2.setWindowProperty(win, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
            cv2.waitKey(1500)
            shown_once = True
        key = cv2.waitKey(1) & 0xFF
        if key in (ord("q"), 27):
            break
        if key == ord(" "):
            paused = not paused
            wall0, pos0 = time.monotonic(), pos["s"]
        elif key in (ord(","), ord(".")):
            pos0 = max(0.0, pos["s"] + (-5 if key == ord(",") else 5))
            idx, wall0, finished = seek(pos0), time.monotonic(), False
        elif key in (ord("n"), ord("b")) and gt:
            # căn camera: nhảy tới mốc GT kế tiếp / trước đó và dừng ngay lúc biển to nhất
            if key == ord("n"):
                nxt = [g.video_s for g in gt if g.video_s > pos["s"] + 0.5]
                target = nxt[0] if nxt else gt[0].video_s
            else:
                prv = [g.video_s for g in gt if g.video_s < pos["s"] - 0.5]
                target = prv[-1] if prv else gt[-1].video_s
            idx, finished = seek(target), False
            ok, f = cap.read()
            if ok:
                frame, pos["s"], idx = f, target, idx + 1
            paused = True
        elif ord("0") <= key <= ord("9"):
            marks.append(GtEvent(pos["s"], key - ord("0")))
            dirty = True
            print(f"GT {fmt_t(pos['s'])} lớp {key - ord('0')} {label(key - ord('0'))}")
        elif key == ord("x") and marks:
            print(f"Xoá mốc {fmt_t(marks.pop().video_s)}")
            dirty = True
        if dirty:
            dirty = False
            with (out / "gt_marks.csv").open("w", encoding="utf-8", newline="") as f:
                w = csv.writer(f)
                w.writerow(["video_s", "class_id"])
                for m in sorted(marks, key=lambda e: e.video_s):
                    w.writerow([f"{m.video_s:.2f}", m.cls])

    if reader:
        reader.stop.set()
        reader.join(timeout=1)
    if not summary_done:
        with lock:
            res = score_events(gt, st.alerts, args.pre, args.post) if gt else None
            write_summary(out, args, st, gt, res)
    raw_log.close()
    ev_file.close()
    cap.release()
    cv2.destroyAllWindows()
    print((out / "summary.md").read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
