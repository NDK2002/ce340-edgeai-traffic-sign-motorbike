import importlib.util
from pathlib import Path
import unittest


TOOLS_DIR = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("bench_report", TOOLS_DIR / "bench_report.py")
bench_report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bench_report)


class BenchReportTests(unittest.TestCase):
    def test_selects_lowest_latency_when_rounded_fps_ties(self):
        csv_path = (
            TOOLS_DIR.parent / "mock_inference_test" / "results"
            / "bench_2026-12-04_ssd_soak30m.csv"
        )
        run = bench_report.parse_runs(csv_path.read_text(encoding="utf-8").splitlines())[0]
        result = bench_report.report(run, 0, 1)
        self.assertIn("Nhanh nhất: **B_qvga_roi160** - 1.3 FPS (767.1 ms/khung).", result)

    def test_rejects_invalid_pipeline_latency(self):
        run = {section: [] for section in bench_report.SECTIONS}
        run["pipeline"] = [{
            "model": "model", "cfg": "bad", "frame": "QVGA", "roi": "160x160",
            "capture_ms": "1", "preproc_ms": "1", "invoke_ms": "1",
            "total_ms": "nan", "fps": "1",
        }]
        with self.assertRaisesRegex(ValueError, "total_ms"):
            bench_report.report(run, 0, 1)


if __name__ == "__main__":
    unittest.main()
