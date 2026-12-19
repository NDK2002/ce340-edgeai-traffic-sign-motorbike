"""Cắt các đoạn có biển đã duyệt (+ vài đoạn nền) từ bản quay, ghép thành clip demo và sinh gt.csv theo mốc của clip mới.

Đầu vào: picks.csv với cột src,t_best,class_id,note (class_id = -1 là đoạn nền, không có biển mục tiêu).
"""
import argparse
import csv
import os
import subprocess
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("picks")
    ap.add_argument("--codec", default="h264_videotoolbox" if sys.platform == "darwin" else "libx264")
    ap.add_argument("--pre", type=float, default=6.0, help="giây trước lúc biển to nhất")
    ap.add_argument("--post", type=float, default=2.0, help="giây sau lúc biển to nhất")
    ap.add_argument("--out", default="demo")
    ap.add_argument("--hold", type=float, default=3.0, help="giữ khung đầu mỗi đoạn đứng yên (giây)")
    ap.add_argument("--cooldown", type=float, default=11.0, help="khoảng cách tối thiểu giữa 2 biển cùng lớp")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rows = list(csv.DictReader(open(a.picks, encoding="utf-8")))
    segs = []
    for r in rows:
        t = float(r["t_best"])
        segs.append({"src": r["src"], "a": max(0.0, t - a.pre), "b": t + a.post, "marks": [(t, int(r["class_id"]), r.get("note", ""))]})
    merged = []
    for s in sorted(segs, key=lambda s: (s["src"], s["a"])):
        if merged and merged[-1]["src"] == s["src"] and s["a"] <= merged[-1]["b"]:
            merged[-1]["b"] = max(merged[-1]["b"], s["b"])
            merged[-1]["marks"] += s["marks"]
        else:
            merged.append(s)
    ordered, last, cursor = [], {}, 0.0
    pool = merged[:]
    while pool:
        def wait(s):
            w = 0.0
            for t, c, _ in s["marks"]:
                if c >= 0 and c in last:
                    w = max(w, last[c] + a.cooldown - (cursor + a.hold + t - s["a"]))
            return w
        pool.sort(key=lambda s: (wait(s) > 0, wait(s)))
        s = pool.pop(0)
        ordered.append(s)
        for t, c, _ in s["marks"]:
            if c >= 0:
                last[c] = cursor + a.hold + t - s["a"]
        cursor += a.hold + s["b"] - s["a"]
    merged = ordered
    parts, gt, timeline, cursor = [], [], [], 0.0
    for i, s in enumerate(merged):
        dur = s["b"] - s["a"]
        part = os.path.join(a.out, f"seg_{i:02d}.mp4")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{s['a']:.3f}", "-i", s["src"], "-t", f"{dur + a.hold:.3f}",
                        "-an", "-r", "30", "-vf", f"tpad=start_mode=clone:start_duration={a.hold}", "-c:v", a.codec, "-b:v", "12M", "-pix_fmt", "yuv420p", part], check=True)
        parts.append(part)
        for t, c, note in s["marks"]:
            if c >= 0:
                gt.append((cursor + a.hold + (t - s["a"]), c, note))
        timeline.append((i, s["src"], s["a"], s["b"], cursor, ";".join(f"{c}:{n}" for _, c, n in s["marks"])))
        cursor += dur + a.hold
    lst = os.path.join(a.out, "list.txt")
    with open(lst, "w") as f:
        for p in parts:
            f.write(f"file '{os.path.abspath(p)}'\n")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                    os.path.join(a.out, "demo_pvd.mp4")], check=True)
    with open(os.path.join(a.out, "gt.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["video_s", "class_id", "note"])
        last, skipped = {}, []
        for t, c, n in sorted(gt):
            if c in last and t - last[c] < 10.0:
                skipped.append((t, c, n))
                continue
            last[c] = t
            w.writerow([f"{t:.2f}", c, n])
    with open(os.path.join(a.out, "gt_cooldown_skipped.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["video_s", "class_id", "note"])
        for t, c, n in skipped:
            w.writerow([f"{t:.2f}", c, n or "cung lop, cach <10 s trong cung doan: firmware chan theo cooldown"])
    with open(os.path.join(a.out, "timeline.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["seg", "src", "src_from_s", "src_to_s", "demo_from_s", "marks"])
        w.writerows([(i, os.path.basename(s), f"{x:.2f}", f"{y:.2f}", f"{c:.2f}", m) for i, s, x, y, c, m in timeline])
    print(f"{len(merged)} đoạn, {cursor:.1f} s, {len(gt)} mốc GT")


if __name__ == "__main__":
    main()
