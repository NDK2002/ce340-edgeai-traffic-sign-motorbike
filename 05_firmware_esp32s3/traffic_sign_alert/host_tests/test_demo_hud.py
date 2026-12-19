from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from demo_hud import Alert, GtEvent, HudState, apply_line, crop_zoom, score_events


def test_apply_line_parses_firmware_csv() -> None:
    st = HudState()
    apply_line(st, "CSV,cfg,QVGA,160,0\n", 0, 0)
    apply_line(st, "CSV,arena,roi_cls,406118,PSRAM\n", 0, 0)
    apply_line(st, "CSV,status,1000,3.3,7,0.81,120.0,14.5,0,-1,301.700,305.100,0.000,0.000,0,0,1,2\n", 0, 1.0)
    apply_line(st, "CSV,pred,1200,7,0.810,6,0.120,0.040,298.4\n", 0, 1.2)
    apply_line(st, "CSV,alert,1500,7,P.127,0.81\n", 12.5, 1.5)
    apply_line(st, "CSV,#status,t_ms,fps\n", 0, 0)
    apply_line(st, "CSV,status,garbage\n", 0, 0)
    assert st.cfg == "QVGA ROI160"
    assert st.arena == "arena 396 KB PSRAM"
    assert (st.fps, st.frame_ms, st.blur_skipped, st.confirm) == (3.3, 301.7, 1, 2)
    assert st.pred == (7, 0.81, 6, 0.12, 0.04)
    assert len(st.alerts) == 1 and st.alerts[0].video_s == 12.5 and st.alerts[0].cls == 7


def test_score_events_counts_each_outcome() -> None:
    gt = [GtEvent(10.0, 7), GtEvent(20.0, 0), GtEvent(30.0, 9)]
    alerts = [Alert(11.0, 7, 0.9), Alert(21.5, 6, 0.8), Alert(45.0, 3, 0.7)]
    res = score_events(gt, alerts, pre=2.0, post=3.0)
    assert res == {"dung": 1, "sai_lop": 1, "sot": 1, "bao_nham": 1, "cho": 0}
    assert [a.verdict for a in alerts] == ["DUNG", "SAI LOP", "BAO NHAM"]


def test_score_events_waits_for_open_windows() -> None:
    gt = [GtEvent(10.0, 7), GtEvent(20.0, 0)]
    res = score_events(gt, [Alert(11.0, 7, 0.9)], pre=2.0, post=3.0, now_s=15.0)
    assert res["dung"] == 1 and res["cho"] == 1 and res["sot"] == 0


def test_crop_zoom_1_ignores_center():
    import numpy as np

    frame = np.full((40, 80, 3), 200, np.uint8)
    out = crop_zoom(frame, 1.0, 0.70, 0.35)
    assert out.shape == frame.shape and int(out.min()) == 200
