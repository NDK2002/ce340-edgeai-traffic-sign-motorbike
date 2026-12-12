"""Build the bench demo sample set ([K5]-3) from the leak-free val/test lists.

The hand-curated ``selection.csv`` names, for each demo sample, either a sign
sequence (``sequence_id`` + optional frame range + number of frames) or one
background crop (``file``). This script expands it to concrete ROI crops,
checks every crop belongs to the clean val/test set of Issue #25, and writes:

- ``demo_samples.csv``: one row per crop, in playback order;
- ``contact_sheet.jpg``: thumbnails of every crop, for review;
- optionally (``--export``) enlarged images and a slideshow video to play on a
  screen in front of the ESP32-S3 camera.

Predictions (FP32 / INT8 by default) are added as ``pred_<model>`` /
``conf_<model>`` columns for reference only: samples are chosen from image
conditions, never from what the model gets right.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import roi_error_by_sequence as res  # noqa: E402

CASES = ("de", "kho", "nen")
CASE_LABEL = {"de": "DE", "kho": "KHO", "nen": "NEN"}
SAMPLE_FIELDS = [
    "order", "sample_id", "case", "class_id", "class_name", "split",
    "sequence_id", "frame", "box_w_px", "scene_group", "file", "image",
    "video_start_s", "video_end_s", "reason",
]


def _configure_utf8_console() -> None:
    for stream in (sys.stdout, sys.stderr):  # console Windows cp1252 không in được đường dẫn tiếng Việt
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")


def _imread(path: Path) -> np.ndarray:
    """Read image supporting non-ASCII Windows paths (OpenCV cv2.imread fails silently on them)."""
    if not path.exists():
        raise FileNotFoundError(f"missing crop image: {path}")
    data = np.fromfile(str(path), dtype=np.uint8)
    img = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError(f"failed to decode image: {path}")
    return img


def _imwrite(path: Path, img: np.ndarray, quality: int = 92) -> None:
    """Write JPEG supporting non-ASCII Windows paths and raising on encode failure."""
    path.parent.mkdir(parents=True, exist_ok=True)
    ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, quality])
    if not ok:
        raise RuntimeError(f"failed to encode JPEG: {path}")
    buf.tofile(str(path))


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load_clean_crops(clean_dir: Path) -> dict[str, dict]:
    """ROI crops of the clean val/test lists, keyed by manifest ``file``."""
    crops = {}
    for split in ("val", "test"):
        for row in read_csv(clean_dir / f"clean_{split}.csv"):
            if row["type"] == "roi":
                crops[row["path"]] = {**row, "split": split}
    return crops


def load_selection(path: Path) -> list[dict]:
    rows = read_csv(path)
    seen = set()
    for row in rows:
        sid = row["sample_id"]
        if sid in seen:
            raise ValueError(f"duplicate sample_id {sid}")
        seen.add(sid)
        if row["case"] not in CASES:
            raise ValueError(f"{sid}: case must be one of {CASES}")
        if row["case"] == "nen":
            if not row["file"]:
                raise ValueError(f"{sid}: background row needs file")
        elif not row["sequence_id"] or int(row["n"] or 0) < 1:
            raise ValueError(f"{sid}: sign row needs sequence_id and n >= 1")
    return rows


def _frame(row: dict) -> int:
    return int(row["frame"]) if row["frame"] else 0


def evenly_spaced(items: list, n: int) -> list:
    if n >= len(items):
        return list(items)
    idx = np.linspace(0, len(items) - 1, n).round().astype(int)
    return [items[i] for i in idx]


def expand(selection: list[dict], sequences: list[dict], clean: dict[str, dict]) -> list[dict]:
    by_seq: dict[str, list[dict]] = {}
    for row in sequences:
        by_seq.setdefault(row["sequence_id"], []).append(row)

    out = []
    for sel in selection:
        sid = sel["sample_id"]
        if sel["case"] == "nen":
            crop = clean.get(sel["file"])
            if crop is None:
                raise ValueError(f"{sid}: {sel['file']} is not in the clean val/test set")
            if crop["kind"] == "sign":
                raise ValueError(f"{sid}: {sel['file']} is a sign crop, not background")
            picked = [{"file": sel["file"], "sequence_id": "", "frame": "", "box_w_px": ""}]
        else:
            members = by_seq.get(sel["sequence_id"])
            if not members:
                raise ValueError(f"{sid}: unknown sequence {sel['sequence_id']}")
            lo = int(sel["frame_from"]) if sel["frame_from"] else None
            hi = int(sel["frame_to"]) if sel["frame_to"] else None
            in_range = sorted(
                (m for m in members
                 if (lo is None or _frame(m) >= lo) and (hi is None or _frame(m) <= hi)),
                key=lambda m: (_frame(m), m["file"]),
            )
            if not in_range:
                raise ValueError(f"{sid}: no crop of {sel['sequence_id']} in frame range")
            leaked = [m["file"] for m in in_range if m["file"] not in clean]
            if leaked:
                raise ValueError(f"{sid}: {len(leaked)} crop(s) are not in the clean set, e.g. {leaked[0]}")
            wanted = int(sel["n"])
            if wanted > len(in_range):
                raise ValueError(f"{sid}: requested n={wanted} exceeds {len(in_range)} available crop(s)")
            picked = evenly_spaced(in_range, wanted)

        for item in picked:
            crop = clean[item["file"]]
            class_id = crop["class_id"] or "10"
            class_name = crop["class_name"] or crop["kind"]
            out.append({
                "order": len(out) + 1,
                "sample_id": sid,
                "case": sel["case"],
                "class_id": class_id,
                "class_name": class_name,
                "split": crop["split"],
                "sequence_id": item["sequence_id"],
                "frame": item["frame"],
                "box_w_px": item["box_w_px"],
                "scene_group": crop["scene_group"],
                "file": item["file"],
                "image": f"{len(out) + 1:02d}_{sid}_{class_name}.jpg",
                "reason": sel["reason"],
            })
    return out


def add_predictions(rows: list[dict], models: dict[str, dict]) -> list[str]:
    """Add pred_<name>/conf_<name> to every row; return the new column names."""
    fields = []
    for name, preds in models.items():
        fields += [f"pred_{name}", f"conf_{name}"]
        for row in rows:
            pred = preds.get(row["file"])
            if pred is None:
                raise ValueError(f"{name}: no prediction for {row['file']}")
            expected = row["class_name"] if row["case"] != "nen" else "background"
            if pred.get("true") and pred["true"] != expected:
                raise ValueError(f"{name}: label mismatch for {row['file']} ({pred['true']} != {expected})")
            row[f"pred_{name}"] = pred["pred"]
            row[f"conf_{name}"] = f"{float(pred['conf']):.2f}"
    return fields


def write_samples(rows: list[dict], path: Path, extra: list[str] = ()) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=SAMPLE_FIELDS + list(extra))
        writer.writeheader()
        writer.writerows(rows)


def _caption(row: dict) -> str:
    return f"{row['order']:>2} {row['sample_id']} {CASE_LABEL[row['case']]}"


def short_class(name: str) -> str:
    """toc_do_40 -> 40, background -> bg, cam_re_phai -> crp."""
    if name.startswith("toc_do_"):
        return name[len("toc_do_"):]
    if name == "background":
        return "bg"
    return "".join(word[0] for word in name.split("_"))


def _pred_line(row: dict, names: list[str]) -> str:
    """e.g. 'F:OK I:40' (first letter of each model; OK = matches the label)."""
    label = row["class_name"] if row["case"] != "nen" else "background"
    parts = []
    for name in names:
        pred = row[f"pred_{name}"]
        parts.append(f"{name[0].upper()}:{'OK' if pred == label else short_class(pred)}")
    return " ".join(parts)


def contact_sheet(rows: list[dict], roi_dir: Path, path: Path, models: list[str] = (),
                  thumb: int = 112, cols: int = 10) -> None:
    pad = 42 if models else 30
    n_rows = (len(rows) + cols - 1) // cols
    sheet = np.full((n_rows * (thumb + pad), cols * thumb, 3), 255, np.uint8)
    for i, row in enumerate(rows):
        y, x = divmod(i, cols)
        img = cv2.resize(_imread(roi_dir / row["file"]), (thumb, thumb), interpolation=cv2.INTER_AREA)
        top = y * (thumb + pad)
        sheet[top:top + thumb, x * thumb:(x + 1) * thumb] = img
        cv2.putText(sheet, _caption(row), (x * thumb + 2, top + thumb + 12), 0, 0.38, (0, 0, 160), 1)
        cv2.putText(sheet, row["class_name"][:16], (x * thumb + 2, top + thumb + 25), 0, 0.36, (0, 0, 0), 1)
        if models:
            label = row["class_name"] if row["case"] != "nen" else "background"
            line = _pred_line(row, list(models))
            all_ok = all(row[f"pred_{name}"] == label for name in models)
            color = (0, 120, 0) if all_ok else (0, 0, 220)
            cv2.putText(sheet, line, (x * thumb + 2, top + thumb + 38), 0, 0.34, color, 1)
    _imwrite(path, sheet, quality=85)


def slide(img: np.ndarray, row: dict, size: tuple[int, int] = (1280, 720), side: int = 600) -> np.ndarray:
    """Grey 16:9 frame: crop on the right, ground truth text on the left.

    The background is grey, not black: the firmware raises "CAMERA BI CHE"
    when mean frame brightness drops below ``dark_below`` (frame_quality.h).
    """
    w, h = size
    frame = np.full((h, w, 3), 64, np.uint8)
    x0, y0 = w - side - 40, (h - side) // 2
    frame[y0:y0 + side, x0:x0 + side] = cv2.resize(img, (side, side), interpolation=cv2.INTER_CUBIC)
    meta = (f"{row['split']} {row['sequence_id']} f{row['frame']}"
            if row.get("frame") else f"{row['split']} {row.get('scene_group', '')}").strip()
    lines = [
        f"{int(row['order']):02d}  {row['sample_id']}  {CASE_LABEL[row['case']]}",
        f"class {row['class_id']}: {row['class_name']}",
        meta,
    ]
    for i, text in enumerate(lines):
        cv2.putText(frame, text, (30, 80 + 50 * i), 0, 0.9, (255, 255, 255), 2)
    return frame


def gap_slide(size: tuple[int, int] = (1280, 720), side: int = 600) -> np.ndarray:
    """Neutral separator frame between crops to break AlertPolicy streaks.

    Draws high-contrast text/frame outside the right-hand crop box so whole-frame
    sharpness stays above ``flat_below = 4.0`` (frame_quality.h) while the ROI stays plain grey.
    """
    w, h = size
    frame = np.full((h, w, 3), 64, np.uint8)
    x0, y0 = w - side - 40, (h - side) // 2
    cv2.rectangle(frame, (24, 40), (x0 - 30, h - 40), (220, 220, 220), 3)
    for y in range(220, h - 70, 48):
        cv2.line(frame, (50, y), (x0 - 60, y), (160, 160, 160), 2)
    cv2.putText(frame, "NEXT SAMPLE", (50, 115), 0, 1.3, (255, 255, 255), 3)
    cv2.putText(frame, "Resetting AlertPolicy streak...", (50, 170), 0, 0.75, (220, 220, 220), 2)
    return frame


def export(rows: list[dict], roi_dir: Path, out: Path, side: int, fps: int, hold: float,
           gap: float = 0.0) -> None:
    images = out / "images"
    images.mkdir(parents=True, exist_ok=True)
    video_path = out / "demo_bench.mp4"
    video = cv2.VideoWriter(str(video_path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (1280, 720))
    if not video.isOpened():
        raise RuntimeError(f"failed to open video writer: {video_path}")
    hold_frames = max(1, round(hold * fps))
    gap_frames = max(0, round(gap * fps))
    sep = gap_slide() if gap_frames else None
    try:
        for i, row in enumerate(rows):
            img = _imread(roi_dir / row["file"])
            big = cv2.resize(img, (side, side), interpolation=cv2.INTER_CUBIC)
            _imwrite(images / row["image"], big, quality=92)
            frame = slide(img, row)
            for _ in range(hold_frames):  # same count as video_start_s/end_s in main()
                video.write(frame)
            if sep is not None and i + 1 < len(rows):
                for _ in range(gap_frames):
                    video.write(sep)
    finally:
        video.release()


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    root = Path(__file__).resolve().parents[1]
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--selection", type=Path, default=root / "audit/demo_bench/selection.csv")
    p.add_argument("--sequences", type=Path, default=root / "audit/roi_sequences/sign_sequences.csv")
    p.add_argument("--clean", type=Path, default=root / "audit/issue25")
    p.add_argument("--roi-dir", type=Path, default=root / "roi_cls")
    p.add_argument("--out", type=Path, default=root / "audit/demo_bench")
    p.add_argument("--export", type=Path, help="folder for enlarged images + demo_bench.mp4")
    p.add_argument("--side", type=int, default=512, help="exported image side in px")
    p.add_argument("--fps", type=int, default=10)
    p.add_argument("--hold", type=float, default=3.0, help="seconds each crop stays on screen")
    p.add_argument("--gap", type=float, default=0.0,
                   help="optional neutral separator seconds between crops (e.g. to reset AlertPolicy streak)")
    p.add_argument("--pred", action="append",
                   help="name=val.csv,test.csv (repeatable); default FP32 + INT8 files in the repo; 'none' to skip")
    args = p.parse_args(argv)
    if not args.pred:
        args.pred = res.default_predictions()
    elif args.pred == ["none"]:
        args.pred = []
    return args


def main(argv: list[str] | None = None) -> None:
    _configure_utf8_console()
    args = parse_args(argv)
    rows = expand(load_selection(args.selection), read_csv(args.sequences), load_clean_crops(args.clean))
    hold_frames = max(1, round(args.hold * args.fps))
    gap_frames = max(0, round(args.gap * args.fps))
    step_frames = hold_frames + gap_frames
    for row in rows:  # where each crop sits in demo_bench.mp4, to match CSV,status / CSV,alert lines
        start_f = (row["order"] - 1) * step_frames
        row["video_start_s"] = f"{start_f / args.fps:g}"
        row["video_end_s"] = f"{(start_f + hold_frames) / args.fps:g}"
    models = {name: res.load_predictions(paths) for name, paths in res.parse_named(args.pred).items()}
    extra = add_predictions(rows, models)
    write_samples(rows, args.out / "demo_samples.csv", extra)
    contact_sheet(rows, args.roi_dir, args.out / "contact_sheet.jpg", list(models))
    if args.export:
        export(rows, args.roi_dir, args.export, args.side, args.fps, args.hold, args.gap)
    counts = {c: sum(r["case"] == c for r in rows) for c in CASES}
    print(f"{len(rows)} crops ({counts}); wrote {args.out / 'demo_samples.csv'}")


if __name__ == "__main__":
    main()
