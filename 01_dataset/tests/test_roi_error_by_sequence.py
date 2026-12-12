import csv
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import roi_error_by_sequence as res  # noqa: E402


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def seq_row(file, sid, frame, class_id="7", class_name="toc_do_50", split="test"):
    return dict(file=file, split=split, class_id=class_id, class_name=class_name, source="roboflow_vn",
                clip="IMG_1", frame=str(frame), sequence_id=sid)


@pytest.fixture
def data(tmp_path):
    seqs = [seq_row(f"a{i}.jpg", "07-test-01", i) for i in range(1, 5)]
    seqs += [seq_row(f"b{i}.jpg", "07-test-02", i) for i in range(1, 3)]
    write_csv(tmp_path / "seq.csv", list(seqs[0]), seqs)
    clean_fields = ["type", "path", "source_image", "scene_group", "class_id", "class_name", "kind"]
    clean = [dict(type="roi", path=f"a{i}.jpg", source_image="", scene_group="g", class_id="7",
                  class_name="toc_do_50", kind="sign") for i in range(1, 5)]
    clean.append(dict(clean[0], path="b1.jpg"))  # 07-test-02 is only half clean
    write_csv(tmp_path / "clean_test.csv", clean_fields, clean)
    write_csv(tmp_path / "clean_val.csv", clean_fields, [])
    preds = {"a1.jpg": ("toc_do_50", "0.9"), "a2.jpg": ("toc_do_40", "0.8"), "a3.jpg": ("toc_do_40", "0.6"),
             "a4.jpg": ("background", "0.7"), "b1.jpg": ("toc_do_50", "0.9"), "b2.jpg": ("toc_do_50", "0.9")}
    write_csv(tmp_path / "pred.csv", ["file", "true", "pred", "conf"],
              [dict(file=f, true="toc_do_50", pred=p, conf=c) for f, (p, c) in preds.items()])
    return tmp_path


def run(tmp, pred_files="pred.csv"):
    paths = ",".join(str(tmp / p) for p in pred_files.split(","))
    res.main(["--sequences", str(tmp / "seq.csv"), "--clean", str(tmp), "--out", str(tmp / "out"),
              "--pred", f"fp32={paths}"])
    with (tmp / "out" / "errors_by_sequence.csv").open(encoding="utf-8") as f:
        return {r["sequence_id"]: r for r in csv.DictReader(f)}


def test_counts_errors_per_sequence_and_clean_status(data):
    rows = run(data)
    first = rows["07-test-01"]
    assert (first["n"], first["clean"], first["frames"]) == ("4", "yes", "1-4")
    assert first["fp32_correct"] == "1"
    assert first["fp32_errors"] == "toc_do_40:2;background:1"
    assert first["fp32_wrong_conf"] == "0.70"
    assert rows["07-test-02"]["clean"] == "partial"

    md = (data / "out" / "errors_by_sequence.md").read_text(encoding="utf-8")
    assert "| 7 | `toc_do_50` | 2/5 (40%) | 1/1 (100%) | 2 / 1 |" in md


def test_missing_prediction_is_an_error(data):
    with (data / "pred.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))[:-1]
    write_csv(data / "short.csv", ["file", "true", "pred", "conf"], rows)
    with pytest.raises(ValueError, match="no prediction for b2.jpg"):
        run(data, "short.csv")


def test_mismatched_true_label_is_an_error(data):
    with (data / "pred.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    rows[0]["true"] = "toc_do_40"
    write_csv(data / "mismatch.csv", ["file", "true", "pred", "conf"], rows)
    with pytest.raises(ValueError, match="label mismatch for a1.jpg"):
        run(data, "mismatch.csv")
