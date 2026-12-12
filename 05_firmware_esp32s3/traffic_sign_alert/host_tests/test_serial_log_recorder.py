from datetime import datetime
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from serial_log_recorder import new_log_path, record_serial, write_log_line


def test_write_log_line_flushes_and_preserves_csv() -> None:
    class TrackingLog:
        def __init__(self) -> None:
            self.value = ""
            self.flushed = False

        def write(self, text: str) -> int:
            self.value += text
            return len(text)

        def flush(self) -> None:
            self.flushed = True

    log = TrackingLog()

    line = write_log_line(
        log, b"CSV,status,1000,25.0,3,0.91,120.0,45.0,0,-1\n"
    )

    assert line == "CSV,status,1000,25.0,3,0.91,120.0,45.0,0,-1\n"
    assert log.value == line
    assert log.flushed


def test_write_log_line_keeps_other_console_output() -> None:
    class TrackingLog:
        value = ""

        def write(self, text: str) -> int:
            self.value += text
            return len(text)

        def flush(self) -> None:
            pass

    log = TrackingLog()
    raw = b"I (1234) alert: camera ready\r\n"

    assert write_log_line(log, raw) == raw.decode("utf-8")
    assert log.value == raw.decode("utf-8")


def test_new_log_path_avoids_overwriting_existing_log(tmp_path: Path) -> None:
    now = datetime(2026, 12, 12, 18, 30, 0)
    first = new_log_path(tmp_path, now)
    first.touch()

    second = new_log_path(tmp_path, now)

    assert first.name == "esp32_20261212_183000.log"
    assert second.name == "esp32_20261212_183000_01.log"


def test_record_serial_saves_lines_until_interrupted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    class FakePort:
        def __init__(self) -> None:
            self.sent = False

        def __enter__(self) -> "FakePort":
            return self

        def __exit__(self, *args: object) -> None:
            pass

        def readline(self) -> bytes:
            if not self.sent:
                self.sent = True
                return b"CSV,status,1000,25.0,3,0.91\n"
            raise KeyboardInterrupt

    monkeypatch.setitem(
        sys.modules,
        "serial",
        SimpleNamespace(Serial=lambda *args, **kwargs: FakePort(), SerialException=OSError),
    )
    output = tmp_path / "run.log"

    result = record_serial("COM-test", 115200, output)

    assert result == 0
    assert output.read_bytes() == b"CSV,status,1000,25.0,3,0.91\n"
    assert "CSV,status,1000,25.0,3,0.91" in capsys.readouterr().out
