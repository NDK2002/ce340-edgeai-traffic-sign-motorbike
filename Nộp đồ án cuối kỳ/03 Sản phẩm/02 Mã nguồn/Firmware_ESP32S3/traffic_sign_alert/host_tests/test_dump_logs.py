"""Serial can drop a prediction or truncate the next frame."""
from pathlib import Path
import sys

APP = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(APP / "tools"), str(APP.parent / "tools")]
import dumpin_compare
import roi_dump_view


def test_missing_pred_does_not_borrow_next_timestamp(tmp_path):
    log = tmp_path / "serial.log"
    log.write_text("DUMPIN,1,1,1,3,0.01,-1,AAAA\n"
                   "CSV,pred,10,4,0.9,5,0.1,0.0,20\n"
                   "DUMPIN,2,1,1,3,0.01,-1,AAAA\n"
                   "CSV,pred,2,7,0.8,6,0.2,0.0,22\n"
                   "DUMPIN,3,1,\n")
    rows = dumpin_compare.parse_log(log)
    assert [r[-1] for r in rows] == [None, (7, 0.8, 6, 0.2)]


def test_viewer_matches_timestamp_and_legacy_probs(tmp_path, monkeypatch, capsys):
    log = tmp_path / "serial.log"
    log.write_text("DUMP,1,1,1,0,0,2,2,AAA=\n"
                   "CSV,pred,10,4,0.9,5,0.1,0.0,20\n"
                   "CSV,pred,1,7,0.8,6,0.1,0.1,20\n"
                   "DUMP,2,1,1,0,0,2,2,AAA=\nCSV,probs,2,0.1,0.9\n")
    monkeypatch.setattr(sys, "argv", ["viewer", str(log), "-o", str(tmp_path)])
    assert roi_dump_view.main() == 0
    first, second = capsys.readouterr().out.splitlines()
    assert "toc_do_50=0.80" in first and "bg=0.10" in first
    assert "cam_re_trai=0.90" in second
    assert (tmp_path / "roi_1.png").exists()
