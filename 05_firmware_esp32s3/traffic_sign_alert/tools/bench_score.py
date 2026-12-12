#!/usr/bin/env python3
"""Chấm một lượt screen_bench: mỗi mẫu -> lớp model trả nhiều nhất, độ ổn định, cảnh báo, độ trễ.

Nguồn dự đoán: dòng CSV,status (lớp của khung gần nhất, ~1 lần/s), CSV,view (cls của khung có ảnh xem
trước, ~1 lần/s) và CSV,pred (mọi khung, nếu firmware có in). Cảnh báo: CSV,alert.
"""
from __future__ import annotations

import argparse
import csv
from collections import Counter
from pathlib import Path

NAMES = ["cam_di_nguoc_chieu", "cam_re_trai", "cam_re_phai", "cam_quay_dau", "cam_xe_mo_to",
         "vong_xuyen", "toc_do_40", "toc_do_50", "toc_do_60", "di_cham", "background"]


def load(out: Path):
    obs, alerts, blocked, boots = [], [], [], 0
    for line in (out / "serial.log").read_text(encoding="utf-8", errors="replace").splitlines():
        t_s, _, rest = line.partition(" ")
        try:
            t = float(t_s)
        except ValueError:
            continue
        f = rest.split(",")
        try:
            if rest.startswith("CSV,status,"):
                obs.append((t, int(f[4]), float(f[5]), "status"))
            elif rest.startswith("CSV,view,"):
                obs.append((t, int(f[14]), float(f[15]), "view"))
            elif rest.startswith("CSV,pred,"):
                obs.append((t, int(f[3]), float(f[4]), "pred"))
            elif rest.startswith("CSV,alert,"):
                alerts.append((t, int(f[3]), float(f[5])))
            elif rest.startswith("CSV,blocked,"):
                blocked.append((t, int(f[3])))
            elif rest.startswith("CSV,cfg,"):
                boots += 1
        except (IndexError, ValueError):
            pass
    return obs, alerts, blocked, boots


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("out", type=Path)
    ap.add_argument("--settle", type=float, default=1.5, help="bỏ qua N giây đầu mỗi mẫu")
    ap.add_argument("--cooldown", type=float, default=10.0,
                    help="cooldown_ms/1000 của AlertPolicy: sót trong khoảng này sau cảnh báo cùng lớp = bị cooldown chặn")
    ap.add_argument("-o", "--report", type=Path)
    a = ap.parse_args()
    obs, alerts, blocked, boots = load(a.out)
    has_pred = any(o[3] == "pred" for o in obs)
    rows = list(csv.DictReader(open(a.out / "timeline.csv", encoding="utf-8")))
    lines = []
    agg = Counter()
    used_alerts = set()
    detail = []
    for r in rows:
        t_on, t_off = float(r["t_on"]), float(r["t_off"])
        exp = int(r["class_id"])
        src = [o for o in obs if t_on + a.settle <= o[0] <= t_off and (o[3] == "pred" if has_pred else o[3] != "pred")]
        tops = [o[1] for o in src]
        c = Counter(tops)
        maj, n = c.most_common(1)[0] if c else (-1, 0)
        stab = n / len(tops) if tops else 0.0
        al = [(i, x) for i, x in enumerate(alerts) if t_on <= x[0] <= t_off + 1.0]
        used_alerts.update(i for i, _ in al)
        first = al[0][1] if al else None
        exp_alert = exp if exp < 10 else None
        if r["case"] == "che":
            bl = [x for x in blocked if t_on <= x[0] <= t_off + 1.0 and x[1] == 1]
            verdict = f"CSV,blocked sau {bl[0][0] - t_on:.1f}s" if bl else "KHONG bao camera bi che"
            agg["che_ok" if bl else "che_sot"] += 1
        elif exp_alert is None:
            verdict = "dung (im lang)" if not al else f"BAO NHAM {NAMES[first[1]]}"
            agg["nen_ok" if not al else "nen_bao_nham"] += 1
        elif first is None:
            prev = [x for x in alerts if x[1] == exp and t_on - a.cooldown <= x[0] < t_on]
            if prev and maj == exp:
                verdict = f"cooldown (cảnh báo {NAMES[exp]} {t_on - prev[-1][0]:.1f}s trước)"
                agg["cooldown"] += 1
            else:
                verdict = "SOT"
                agg["sot"] += 1
        elif first[1] == exp:
            verdict = f"dung, tre {first[0] - t_on:.1f}s"
            agg["dung"] += 1
        else:
            verdict = f"SAI -> {NAMES[first[1]]}"
            agg["sai"] += 1
        agg["frames"] += len(tops)
        agg["stable_frames"] += n
        agg[f"maj_ok_{r['case']}"] += int(maj == exp)
        agg[f"n_{r['case']}"] += 1
        detail.append((r["order"], r["sample_id"], r["case"], r["class_name"],
                       NAMES[maj] if 0 <= maj < len(NAMES) else "-", f"{stab:.2f}", len(tops),
                       ",".join(NAMES[t][:10] for t in tops), verdict))
    stray = [x for i, x in enumerate(alerts) if i not in used_alerts]
    lines.append(f"# Bench màn hình - {a.out.name}\n")
    lines.append(f"- Nguồn dự đoán: {'CSV,pred (mọi khung)' if has_pred else 'CSV,status + CSV,view (~2 mẫu/s)'}; bỏ {a.settle}s đầu mỗi mẫu")
    lines.append(f"- Số lần khởi động trong log: {boots}; CSV,blocked: {len(blocked)}; cảnh báo ngoài cửa sổ mẫu: {len(stray)}")
    lines.append(f"- Lớp chiếm đa số đúng: " + ", ".join(
        f"{k}: {agg['maj_ok_' + k]}/{agg['n_' + k]}" for k in ("de", "kho", "nen") if agg['n_' + k]))
    lines.append(f"- Cảnh báo: đúng {agg['dung']}, sai lớp {agg['sai']}, sót {agg['sot']}, bị cooldown chặn (lớp đúng, đã báo <{a.cooldown:g}s trước) {agg['cooldown']}; nền im lặng {agg['nen_ok']}, nền báo nhầm {agg['nen_bao_nham']}")
    if agg["che_ok"] + agg["che_sot"]:
        lines.append(f"- Che camera (màn đen): báo {agg['che_ok']}/{agg['che_ok'] + agg['che_sot']}")
    lines.append(f"- Độ ổn định (tỷ lệ khung trùng lớp đa số): {agg['stable_frames']}/{agg['frames']} = "
                 f"{agg['stable_frames'] / max(1, agg['frames']):.2f}\n")
    lines.append("| # | Mẫu | Nhóm | Lớp đúng | Đa số | Ổn định | n | Chuỗi dự đoán | Cảnh báo |")
    lines.append("| ---: | :--- | :--- | :--- | :--- | ---: | ---: | :--- | :--- |")
    for d in detail:
        lines.append("| " + " | ".join(str(x) for x in d) + " |")
    text = "\n".join(lines) + "\n"
    print(text)
    if a.report:
        a.report.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
