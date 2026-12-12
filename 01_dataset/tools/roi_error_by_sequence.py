"""Per-sequence accuracy of the ROI classifier ([K5]-3, hypotheses H1-H5).

Joins the per-crop prediction files (FP32 and INT8) with ``sign_sequences.csv``
and the leak-free val/test lists of Issue #25, then writes:

- ``errors_by_sequence.csv``: one row per sign sequence with correct counts,
  error breakdown and whether its crops belong to the clean set;
- ``errors_by_sequence.md``: per class, accuracy on clean vs leaked crops.
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

SEQ_FIELDS = [
    "split", "sequence_id", "class_id", "class_name", "source", "clip", "frames", "n", "clean",
]


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def parse_named(values: list[str]) -> dict[str, list[Path]]:
    """``fp32=a.csv,b.csv`` -> {"fp32": [a.csv, b.csv]}"""
    out = {}
    for value in values:
        name, _, paths = value.partition("=")
        if not name or not paths:
            raise ValueError(f"expected name=path[,path...], got {value!r}")
        out[name] = [Path(p) for p in paths.split(",")]
    return out


def load_predictions(paths: list[Path]) -> dict[str, dict]:
    preds = {}
    for path in paths:
        for row in read_csv(path):
            preds[row["file"]] = row
    return preds


def load_clean(clean_dir: Path) -> set[str]:
    files = set()
    for split in ("val", "test"):
        files |= {r["path"] for r in read_csv(clean_dir / f"clean_{split}.csv") if r["type"] == "roi"}
    return files


def _fmt_counter(counter: Counter) -> str:
    return ";".join(f"{k}:{v}" for k, v in counter.most_common())


def by_sequence(sequences: list[dict], models: dict[str, dict], clean: set[str]) -> list[dict]:
    groups: dict[str, list[dict]] = defaultdict(list)
    for row in sequences:
        groups[row["sequence_id"]].append(row)

    rows = []
    for sid in sorted(groups):
        members = sorted(groups[sid], key=lambda r: (int(r["frame"] or 0), r["file"]))
        first = members[0]
        n_clean = sum(m["file"] in clean for m in members)
        frames = [m["frame"] for m in members if m["frame"] and int(m["frame"]) >= 0]
        row = {
            "split": first["split"], "sequence_id": sid, "class_id": first["class_id"],
            "class_name": first["class_name"], "source": first["source"], "clip": first["clip"],
            "frames": f"{frames[0]}-{frames[-1]}" if frames else "", "n": len(members),
            "clean": "yes" if n_clean == len(members) else ("no" if n_clean == 0 else "partial"),
        }
        for name, preds in models.items():
            missing = [m["file"] for m in members if m["file"] not in preds]
            if missing:
                raise ValueError(f"{name}: no prediction for {missing[0]}")
            for m in members:
                pred = preds[m["file"]]
                if pred.get("true") and pred["true"] != m["class_name"]:
                    raise ValueError(
                        f"{name}: label mismatch for {m['file']} ({pred['true']} != {m['class_name']})"
                    )
            wrong = [preds[m["file"]] for m in members if preds[m["file"]]["pred"] != preds[m["file"]]["true"]]
            row[f"{name}_correct"] = len(members) - len(wrong)
            row[f"{name}_errors"] = _fmt_counter(Counter(p["pred"] for p in wrong))
            row[f"{name}_wrong_conf"] = (
                f"{sum(float(p['conf']) for p in wrong) / len(wrong):.2f}" if wrong else ""
            )
        rows.append(row)
    return rows


def class_table(sequences: list[dict], models: dict[str, dict], clean: set[str], split: str) -> list[str]:
    names = list(models)
    stats: dict[tuple, Counter] = defaultdict(Counter)
    seqs: dict[tuple, set] = defaultdict(set)
    for row in sequences:
        if row["split"] != split:
            continue
        key = (int(row["class_id"]), row["class_name"], row["file"] in clean)
        stats[key]["n"] += 1
        seqs[key].add(row["sequence_id"])
        for name in names:
            pred = models[name][row["file"]]
            stats[key][name] += pred["pred"] == pred["true"]

    def cell(key, name):
        c = stats.get(key)
        if not c:
            return "—"
        return f"{c[name]}/{c['n']} ({100 * c[name] / c['n']:.0f}%)"

    header = "| ID | Lớp | " + " | ".join(
        f"{name} sạch | {name} trùng/chưa chắc" for name in names) + " | Chuỗi sạch / trùng |"
    lines = [header, "| ---: | :--- | " + " | ".join("---: | ---:" for _ in names) + " | ---: |"]
    for cid, cname in sorted({(k[0], k[1]) for k in stats}):
        cells = []
        for name in names:
            cells += [cell((cid, cname, True), name), cell((cid, cname, False), name)]
        n_seq = f"{len(seqs.get((cid, cname, True), ()))} / {len(seqs.get((cid, cname, False), ()))}"
        lines.append(f"| {cid} | `{cname}` | " + " | ".join(cells) + f" | {n_seq} |")
    return lines


def write_outputs(rows: list[dict], sequences, models, clean, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    fields = SEQ_FIELDS + [f"{n}_{k}" for n in models for k in ("correct", "errors", "wrong_conf")]
    with (out / "errors_by_sequence.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    md = [
        "# Độ chính xác ROI Classifier theo lớp: crop sạch và crop trùng cảnh",
        "",
        "> Sinh tự động bởi `01_dataset/tools/roi_error_by_sequence.py`. Chỉ tính crop biển (lớp 0–9).",
        "> \"Sạch\" = crop thuộc `clean_val.csv` / `clean_test.csv` (Issue #25); \"trùng/chưa chắc\" = còn lại.",
        "> Ô ghi `đúng/tổng (%)`. Chi tiết từng chuỗi ở `errors_by_sequence.csv`.",
        "",
    ]
    for split in ("test", "val"):
        md += [f"## {split}", ""] + class_table(sequences, models, clean, split) + [""]
    (out / "errors_by_sequence.md").write_text("\n".join(md), encoding="utf-8")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    data = Path(__file__).resolve().parents[1]
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--sequences", type=Path, default=data / "audit/roi_sequences/sign_sequences.csv")
    p.add_argument("--clean", type=Path, default=data / "audit/issue25")
    p.add_argument("--out", type=Path, default=data / "audit/roi_sequences")
    p.add_argument(
        "--pred", action="append",
        help="name=val.csv,test.csv (repeatable). Default: FP32 (PR #21) and INT8 (PR #23) files in the repo",
    )
    args = p.parse_args(argv)
    args.pred = args.pred or default_predictions()
    return args


def default_predictions() -> list[str]:
    """Per-crop predictions committed in 1817477: FP32 (PR #21) and full INT8 (PR #23)."""
    root = Path(__file__).resolve().parents[2]
    fp32 = (root / "03_models_benchmark/roi_classifier/roi_classifier_predictions_{}.csv").as_posix()
    int8 = (root / "04_tinyml_optimization/roi_classifier_int8_predictions_{}.csv").as_posix()
    return [f"{name}={tpl.format('val')},{tpl.format('test')}" for name, tpl in (("fp32", fp32), ("int8", int8))]


def main(argv: list[str] | None = None) -> None:
    for stream in (sys.stdout, sys.stderr):  # console Windows cp1252 không in được đường dẫn tiếng Việt
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = parse_args(argv)
    models = {name: load_predictions(paths) for name, paths in parse_named(args.pred).items()}
    sequences = read_csv(args.sequences)
    clean = load_clean(args.clean)
    rows = by_sequence(sequences, models, clean)
    write_outputs(rows, sequences, models, clean, args.out)
    print(f"{len(rows)} sequences -> {args.out / 'errors_by_sequence.csv'}")


if __name__ == "__main__":
    main()
