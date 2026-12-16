import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest

TOOLS_DIR = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(name, TOOLS_DIR / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


gate = load("d8_roi_gate")
preflight = load("d8_roi_preflight")

HEADERS = [
    "CSV,#hw,stage,flash_mb,psram_mb,free_sram_kb,free_psram_kb,temp_c",
    "CSV,#model,name,input,dtype,size_kb,mem,arena_kb,avg_ms,max_ms,runs",
    "CSV,#pipeline,model,cfg,frame,roi,capture_ms,preproc_ms,invoke_ms,total_ms,fps,top_class",
    "CSV,#soak,model,cfg,elapsed_s,fps,total_ms,temp_c,free_psram_kb,errors",
    "CSV,#arena,model,mem,arena_kb,largest_free_sram_kb",
]


def roi_log(total_ms=120.0, soak_points=180, errors=0, psram_end=7000):
    lines = list(HEADERS)
    lines.append("CSV,model,traffic_sign_int8,128x128x3,INT8,1014.4,psram,343.8,100.00,100.10,20")
    lines.append("CSV,arena,traffic_sign_int8,psram,379.2,200.0")
    lines.append(f"CSV,pipeline,traffic_sign_int8,B_qvga_roi160,QVGA,160x160,0.02,3.00,{total_ms - 3.02:.2f},"
                 f"{total_ms:.2f},{1000 / total_ms:.1f},6")
    for i in range(1, soak_points + 1):
        err = errors if i == soak_points else 0
        lines.append(f"CSV,soak,traffic_sign_int8,B_qvga_roi160,{i * 10},{1000 / total_ms:.1f},{total_ms:.2f},"
                     f"40.0,{7000 if i < soak_points else psram_end},{err}")
    return lines


def verdicts(lines, **kw):
    run = gate.bench_report.parse_runs(lines)[-1]
    rows = gate.evaluate(run, "traffic_sign_int8", "B_qvga_roi160", gate.count_boots(lines), **kw)
    return {item: verdict for item, _, verdict, _ in rows}, gate.render(rows, "m", "c", "x")[1]


class GateTests(unittest.TestCase):
    def test_d6_ssd_log_fails_latency_but_passes_soak(self):
        csv_path = TOOLS_DIR.parent / "mock_inference_test" / "results" / "bench_2026-12-04_ssd_soak30m.csv"
        v, ok = verdicts(csv_path.read_text(encoding="utf-8").splitlines(), expect_input="160x160x3")
        self.assertFalse(ok)
        self.assertEqual(v["FPS B_qvga_roi160 (mục tiêu >= 5)"], gate.FAIL)
        self.assertEqual(v["Soak: thời lượng / số mốc"], gate.PASS)
        self.assertEqual(v["Soak: lỗi chụp/suy luận"], gate.PASS)

    def test_fast_roi_log_with_current_passes(self):
        v, ok = verdicts(roi_log(), ma_idle=90, ma_run=230)
        self.assertTrue(ok, v)

    def test_missing_current_is_not_a_pass(self):
        _, ok = verdicts(roi_log())
        self.assertFalse(ok)

    def test_short_soak_errors_and_psram_leak_fail(self):
        v, _ = verdicts(roi_log(soak_points=120, errors=2, psram_end=6900), ma_idle=1, ma_run=1)
        self.assertEqual(v["Soak: thời lượng / số mốc"], gate.FAIL)
        self.assertEqual(v["Soak: lỗi chụp/suy luận"], gate.FAIL)
        self.assertEqual(v["Soak: PSRAM trống đầu -> cuối (KB)"], gate.FAIL)

    def test_slow_pipeline_fails(self):
        v, ok = verdicts(roi_log(total_ms=220.0), ma_idle=1, ma_run=1)
        self.assertFalse(ok)
        self.assertEqual(v["Độ trễ 1 khung B_qvga_roi160 (mục tiêu < 150 ms)"], gate.FAIL)


class PreflightTests(unittest.TestCase):
    def write_header(self, data: bytes, declared=None):
        body = ", ".join(f"0x{b:02x}" for b in data)
        text = (f"alignas(16) const unsigned char traffic_sign_model_int8[] = {{\n  {body}\n}};\n"
                f"const unsigned int traffic_sign_model_int8_len = {declared if declared is not None else len(data)};\n"
                "#define g_traffic_sign_model_int8 traffic_sign_model_int8\n")
        tmp = tempfile.NamedTemporaryFile("w", suffix=".h", delete=False, encoding="utf-8")
        tmp.write(text)
        tmp.close()
        self.addCleanup(Path(tmp.name).unlink)
        return Path(tmp.name)

    def test_parse_roundtrip(self):
        data = b"\x1c\x00\x00\x00TFL3" + bytes(range(40))
        info = preflight.parse_header(self.write_header(data).read_text(encoding="utf-8"))
        self.assertEqual(info["data"], data)
        self.assertEqual(info["declared_len"], len(data))
        self.assertTrue(info["aligned16"])

    def test_unknown_model_returns_1_and_truncated_returns_2(self):
        data = b"\x1c\x00\x00\x00TFL3" + b"x" * 20
        self.assertNotIn(hashlib.sha256(data).hexdigest(), preflight.known_models())
        self.assertEqual(preflight.main(["--header", str(self.write_header(data))]), 1)
        self.assertEqual(preflight.main(["--header", str(self.write_header(data, declared=999))]), 2)

    def test_official_s8_hash_is_known(self):
        self.assertIn("8400f48a34ba4e07510359de775f36e4246b88b9a706599ee981534f333af1ad", preflight.known_models())


if __name__ == "__main__":
    unittest.main()
