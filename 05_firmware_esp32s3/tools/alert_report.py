"""Tổng hợp log Serial của traffic_sign_alert: FPS, các lần cảnh báo, camera bị che, đếm đúng/nhầm/sót.

Đọc các dòng CSV,cfg / CSV,model / CSV,status / CSV,alert / CSV,blocked. Nếu có file kịch bản (--expect),
mỗi dòng `start_ms,end_ms,expect` (expect là class_id 0..9 theo 01_dataset/classes.yaml, hoặc `none` cho
đoạn không có biển). So theo class_id vì 3 lớp tốc độ 40/50/60 cùng mã QCVN P.127:
  - đúng: đoạn có biển và có ít nhất một cảnh báo đúng lớp trong đoạn
  - sót: đoạn có biển nhưng không có cảnh báo đúng lớp
  - nhầm: cảnh báo sai lớp, hoặc cảnh báo trong đoạn `none`
Mốc thời gian lấy theo cột t_ms của chính firmware (xem trên Serial monitor lúc đưa biển vào/ra).

    python3 05_firmware_esp32s3/tools/alert_report.py alert_demo_log.txt --expect kich_ban.csv -o alert_report.md
"""

from __future__ import annotations

import argparse
import csv
import statistics
import sys
from pathlib import Path


def parse(lines: list[str]) -> dict:
    out = {"cfg": None, "model": None, "status": [], "alert": [], "blocked": []}
    for raw in lines:
        line = raw.strip()
        if not line.startswith("CSV,") or line.startswith("CSV,#"):
            continue
        f = line.split(",")
        kind = f[1]
        try:
            if kind == "cfg":
                out["cfg"] = {"frame": f[2], "roi_side": f[3], "auto_roi": f[4]}
            elif kind == "model":
                out["model"] = {"name": f[2], "kind": f[3], "input": f[4]}
            elif kind == "status":
                out["status"].append({"t_ms": int(f[2]), "fps": float(f[3])})
            elif kind == "alert":
                out["alert"].append({"t_ms": int(f[2]), "cls": int(f[3]), "qcvn": f[4], "score": float(f[5])})
            elif kind == "blocked":
                out["blocked"].append({"t_ms": int(f[2]), "state": int(f[3])})
        except (IndexError, ValueError):
            continue
    return out


def load_expect(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8-sig") as handle:
        for r in csv.DictReader(handle):
            rows.append({"start": int(r["start_ms"]), "end": int(r["end_ms"]), "expect": r["expect"].strip()})
    return sorted(rows, key=lambda r: r["start"])


def score(alerts: list[dict], windows: list[dict]) -> dict:
    hit = miss = 0
    wrong = []
    outside = []
    for a in alerts:
        w = next((w for w in windows if w["start"] <= a["t_ms"] <= w["end"]), None)
        if w is None:
            outside.append(a)
        elif w["expect"] == "none" or str(a["cls"]) != w["expect"]:
            wrong.append({**a, "expect": w["expect"]})
    for w in windows:
        if w["expect"] == "none":
            continue
        ok = any(w["start"] <= a["t_ms"] <= w["end"] and str(a["cls"]) == w["expect"] for a in alerts)
        hit += ok
        miss += not ok
    return {"hit": hit, "miss": miss, "wrong": wrong, "outside": outside}


def report(log: dict, windows: list[dict] | None) -> str:
    md = ["# Tổng hợp log `traffic_sign_alert`", ""]
    if log["cfg"]:
        c = log["cfg"]
        md.append(f"- Cấu hình: khung {c['frame']}, ROI {c['roi_side']}, auto_roi={c['auto_roi']}")
    if log["model"]:
        m = log["model"]
        md.append(f"- Model: `{m['name']}` ({m['kind']}, input {m['input']})")
    fps = [s["fps"] for s in log["status"] if s["fps"] > 0]
    if fps:
        span = (log["status"][-1]["t_ms"] - log["status"][0]["t_ms"]) / 1000
        md.append(f"- Thời lượng: {span:.0f} s, FPS trung bình {statistics.mean(fps):.1f}, thấp nhất {min(fps):.1f}")
    covered = sum(1 for b in log["blocked"] if b["state"] == 1)
    md += [f"- Số lần cảnh báo: {len(log['alert'])}. Số lần báo camera bị che: {covered}", ""]
    if log["alert"]:
        md += ["| t_ms | Lớp | QCVN | Điểm |", "|---:|---:|:---|---:|"]
        md += [f"| {a['t_ms']} | {a['cls']} | {a['qcvn']} | {a['score']:.2f} |" for a in log["alert"]]
        md.append("")
    if windows is not None:
        s = score(log["alert"], windows)
        md += [
            "## Đối chiếu kịch bản",
            "",
            f"- Đoạn có biển: {s['hit'] + s['miss']}. **Đúng: {s['hit']}**. **Sót: {s['miss']}**",
            f"- **Nhầm: {len(s['wrong'])}** cảnh báo. Ngoài kịch bản (không tính): {len(s['outside'])}",
        ]
        for w in s["wrong"]:
            md.append(f"  - t={w['t_ms']} báo lớp {w['cls']} ({w['qcvn']}) trong đoạn chờ {w['expect']}")
        md.append("")
    return "\n".join(md)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("log", type=Path)
    parser.add_argument("--expect", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args()
    log = parse(args.log.read_text(encoding="utf-8", errors="replace").splitlines())
    text = report(log, load_expect(args.expect) if args.expect else None)
    if args.output:
        args.output.write_text(text, encoding="utf-8")
        print(f"Đã ghi {args.output}")
    else:
        sys.stdout.write(text + "\n")


if __name__ == "__main__":
    main()
