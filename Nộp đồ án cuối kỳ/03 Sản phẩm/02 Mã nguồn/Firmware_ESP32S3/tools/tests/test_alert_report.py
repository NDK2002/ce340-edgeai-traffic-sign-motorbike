import importlib.util
from pathlib import Path
import unittest


TOOLS_DIR = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("alert_report", TOOLS_DIR / "alert_report.py")
alert_report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(alert_report)

LOG = """\
I (900) alert: boot
CSV,#cfg,frame,roi_side,auto_roi
CSV,cfg,QVGA,160,0
CSV,model,traffic_sign_int8,classifier,128x128,0,970000
CSV,status,1000,6.0,-1,0.00,120.0,20.0,0,-1
CSV,status,2000,5.5,0,0.91,118.0,21.0,0,-1
CSV,alert,2100,0,P.102,0.91
CSV,alert,6500,1,P.123a,0.72
CSV,blocked,8000,1
CSV,blocked,9000,0
CSV,alert,12500,7,P.127,0.65
CSV,status,13000,6.5,-1,0.00,119.0,20.0,0,-1
"""


class AlertReportTests(unittest.TestCase):
    def setUp(self):
        self.log = alert_report.parse(LOG.splitlines())

    def test_parse(self):
        self.assertEqual(self.log["cfg"]["frame"], "QVGA")
        self.assertEqual(len(self.log["alert"]), 3)
        self.assertEqual(len(self.log["status"]), 3)

    def test_score(self):
        windows = [
            {"start": 1500, "end": 4000, "expect": "0"},       # đúng
            {"start": 5000, "end": 7000, "expect": "none"},    # nhầm (P.123a)
            {"start": 10000, "end": 11000, "expect": "6"},     # sót
            {"start": 12000, "end": 13000, "expect": "6"},     # tốc độ 50 (lớp 7) khi chờ 40 (lớp 6): nhầm + sót
        ]
        s = alert_report.score(self.log["alert"], windows)
        self.assertEqual((s["hit"], s["miss"], len(s["wrong"]), len(s["outside"])), (1, 2, 2, 0))

    def test_report_mentions_counts(self):
        text = alert_report.report(self.log, [{"start": 1500, "end": 4000, "expect": "0"}])
        self.assertIn("**Đúng: 1**", text)
        self.assertIn("Số lần báo camera bị che: 1", text)


if __name__ == "__main__":
    unittest.main()
