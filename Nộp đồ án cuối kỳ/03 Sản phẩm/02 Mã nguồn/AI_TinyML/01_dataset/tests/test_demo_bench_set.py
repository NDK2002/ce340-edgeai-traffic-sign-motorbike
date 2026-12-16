import csv
import sys
from pathlib import Path

import cv2
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import demo_bench_set as dbs  # noqa: E402


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


SEL_FIELDS = ["sample_id", "case", "sequence_id", "frame_from", "frame_to", "n", "file", "reason"]


def sel(sample_id, case, sequence_id="", frame_from="", frame_to="", n="", file="", reason="r"):
    return dict(sample_id=sample_id, case=case, sequence_id=sequence_id, frame_from=frame_from,
                frame_to=frame_to, n=n, file=file, reason=reason)


@pytest.fixture
def data(tmp_path):
    roi = tmp_path / "roi"
    clean_rows, seq_rows = [], []
    for frame in range(1, 11):
        f = f"test/07_toc_do_50/clip_{frame:02d}__0.jpg"
        seq_rows.append(dict(file=f, sequence_id="07-test-01", frame=str(frame), box_w_px=str(10 + frame)))
        if frame <= 8:  # frames 9-10 belong to a leaked scene group
            clean_rows.append(dict(type="roi", path=f, source_image="", scene_group="g1",
                                   class_id="7", class_name="toc_do_50", kind="sign"))
    bg = "test/10_background/clip_01__neg0.jpg"
    sign_crop = "test/07_toc_do_50/clip_01__0.jpg"
    clean_rows.append(dict(type="roi", path=bg, source_image="", scene_group="g1",
                           class_id="", class_name="", kind="other_sign"))
    for row in clean_rows:
        (roi / row["path"]).parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(roi / row["path"]), np.full((128, 128, 3), 120, np.uint8))
    fields = ["type", "path", "source_image", "scene_group", "class_id", "class_name", "kind"]
    write_csv(tmp_path / "clean_test.csv", fields, clean_rows)
    write_csv(tmp_path / "clean_val.csv", fields, [])
    write_csv(tmp_path / "seq.csv", ["file", "sequence_id", "frame", "box_w_px"], seq_rows)
    return dict(tmp=tmp_path, roi=roi, bg=bg, sign_crop=sign_crop)


def run(data, selection_rows, export=False, pred="none"):
    write_csv(data["tmp"] / "selection.csv", SEL_FIELDS, selection_rows)
    argv = ["--selection", str(data["tmp"] / "selection.csv"), "--sequences", str(data["tmp"] / "seq.csv"),
            "--clean", str(data["tmp"]), "--roi-dir", str(data["roi"]), "--out", str(data["tmp"] / "out"),
            "--pred", pred]
    if export:
        argv += ["--export", str(data["tmp"] / "export"), "--hold", "0.2"]
    dbs.main(argv)
    with (data["tmp"] / "out" / "demo_samples.csv").open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_expands_frame_range_evenly_and_keeps_background(data):
    rows = run(data, [
        sel("E01", "de", "07-test-01", "2", "8", "3"),
        sel("N01", "nen", file=data["bg"]),
    ], export=True)

    assert [r["frame"] for r in rows[:3]] == ["2", "5", "8"]
    assert [r["order"] for r in rows] == ["1", "2", "3", "4"]
    assert [(r["video_start_s"], r["video_end_s"]) for r in rows[:2]] == [("0", "0.2"), ("0.2", "0.4")]
    assert rows[3]["class_id"] == "10" and rows[3]["case"] == "nen"
    assert (data["tmp"] / "out" / "contact_sheet.jpg").exists()
    assert len(list((data["tmp"] / "export" / "images").glob("*.jpg"))) == 4
    assert (data["tmp"] / "export" / "demo_bench.mp4").stat().st_size > 0


@pytest.mark.parametrize("bad_row, message", [
    (sel("E01", "de", "07-test-01", "", "", "3"), "not in the clean set"),  # range reaches frames 9-10
    (sel("E01", "de", "07-test-99", "", "", "3"), "unknown sequence"),
    (sel("N01", "nen", file="test/10_background/missing.jpg"), "not in the clean"),
    (sel("E01", "khac", "07-test-01", "", "", "3"), "case must be"),
])
def test_rejects_leaked_unknown_or_malformed_rows(data, bad_row, message):
    with pytest.raises(ValueError, match=message):
        run(data, [bad_row])


def test_rejects_sign_crop_listed_as_background(data):
    with pytest.raises(ValueError, match="is a sign crop"):
        run(data, [sel("N01", "nen", file=data["sign_crop"])])


def test_adds_prediction_columns_and_requires_every_crop(data):
    files = [f"test/07_toc_do_50/clip_{frame:02d}__0.jpg" for frame in (2, 5, 8)]
    pred_rows = [dict(file=f, true="toc_do_50", pred="toc_do_40", conf="0.912") for f in files]
    write_csv(data["tmp"] / "pred.csv", ["file", "true", "pred", "conf"], pred_rows)

    rows = run(data, [sel("E01", "de", "07-test-01", "2", "8", "3")], pred=f"fp32={data['tmp'] / 'pred.csv'}")
    assert [(r["pred_fp32"], r["conf_fp32"]) for r in rows] == [("toc_do_40", "0.91")] * 3

    with pytest.raises(ValueError, match="no prediction"):
        run(data, [sel("N01", "nen", file=data["bg"])], pred=f"fp32={data['tmp'] / 'pred.csv'}")

    bad_preds = [dict(pred_rows[0], true="toc_do_60")] + pred_rows[1:]
    write_csv(data["tmp"] / "bad_pred.csv", ["file", "true", "pred", "conf"], bad_preds)
    with pytest.raises(ValueError, match="label mismatch"):
        run(data, [sel("E01", "de", "07-test-01", "2", "8", "3")], pred=f"fp32={data['tmp'] / 'bad_pred.csv'}")


def test_rejects_requesting_more_frames_than_available(data):
    with pytest.raises(ValueError, match="exceeds"):
        run(data, [sel("E01", "de", "07-test-01", "2", "4", "5")])


def test_unicode_paths_and_background_slide_and_gap(data):
    uni_root = data["tmp"] / "thư_mục_tiếng_việt"
    uni_roi = uni_root / "roi_cls"
    for src in data["roi"].rglob("*.jpg"):
        dst = uni_roi / src.relative_to(data["roi"])
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(src.read_bytes())

    sel_path = uni_root / "selection.csv"
    sel_path.parent.mkdir(parents=True, exist_ok=True)
    write_csv(sel_path, SEL_FIELDS, [
        sel("E01", "de", "07-test-01", "2", "8", "2"),
        sel("N01", "nen", file=data["bg"]),
    ])
    out_dir = uni_root / "out"
    exp_dir = uni_root / "export"
    dbs.main([
        "--selection", str(sel_path), "--sequences", str(data["tmp"] / "seq.csv"),
        "--clean", str(data["tmp"]), "--roi-dir", str(uni_roi), "--out", str(out_dir),
        "--export", str(exp_dir), "--hold", "0.2", "--gap", "0.1", "--pred", "none",
    ])
    assert (out_dir / "contact_sheet.jpg").exists() and (out_dir / "contact_sheet.jpg").stat().st_size > 0
    assert len(list((exp_dir / "images").glob("*.jpg"))) == 3
    assert (exp_dir / "demo_bench.mp4").exists() and (exp_dir / "demo_bench.mp4").stat().st_size > 0

    with (out_dir / "demo_samples.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert [(r["video_start_s"], r["video_end_s"]) for r in rows] == [("0", "0.2"), ("0.3", "0.5"), ("0.6", "0.8")]
    # slide() must accept string 'order' from CSV and omit trailing 'f' on background rows
    bg_frame = dbs.slide(np.full((128, 128, 3), 120, np.uint8), rows[2])
    assert bg_frame.shape == (720, 1280, 3)
