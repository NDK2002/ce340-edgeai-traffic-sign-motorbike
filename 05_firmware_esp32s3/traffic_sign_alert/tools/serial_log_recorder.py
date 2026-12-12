#!/usr/bin/env python3
"""Record ESP32 console output over USB serial without decoding or buffering frames."""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
import sys
from typing import TextIO


DEFAULT_BAUD_RATE = 115200


def new_log_path(log_dir: Path, now: datetime | None = None) -> Path:
    timestamp = (now or datetime.now()).strftime("%Y%m%d_%H%M%S")
    base = log_dir / f"esp32_{timestamp}"
    candidate = base.with_suffix(".log")
    suffix = 1
    while candidate.exists():
        candidate = base.with_name(f"{base.name}_{suffix:02d}").with_suffix(".log")
        suffix += 1
    return candidate


def write_log_line(log_file: TextIO, raw_line: bytes) -> str:
    line = raw_line.decode("utf-8", errors="replace")
    log_file.write(line)
    log_file.flush()
    return line


def record_serial(port_name: str, baud_rate: int, output_path: Path) -> int:
    try:
        import serial
    except ImportError:
        print(
            "Thiếu pyserial. Cài bằng: "
            "python -m pip install -r "
            ".\\05_firmware_esp32s3\\traffic_sign_alert\\requirements-logger.txt",
            file=sys.stderr,
        )
        return 2

    output_path.parent.mkdir(parents=True, exist_ok=True)
    line_count = 0
    try:
        with output_path.open("x", encoding="utf-8", newline="") as log_file, serial.Serial(
            port_name, baud_rate, timeout=1
        ) as port:
            print(
                f"Đang ghi {port_name} ({baud_rate} baud) vào {output_path}. "
                "Ctrl+C để dừng."
            )
            while True:
                raw_line = port.readline()
                if not raw_line:
                    continue
                line = write_log_line(log_file, raw_line)
                sys.stdout.write(line)
                sys.stdout.flush()
                line_count += 1
    except KeyboardInterrupt:
        print(f"\nĐã ghi {line_count} dòng vào {output_path}", file=sys.stderr)
        return 0
    except serial.SerialException as exc:
        print(
            f"Lỗi cổng {port_name}: {exc}. Đóng Serial Monitor và kiểm tra lại COM.",
            file=sys.stderr,
        )
        return 1
    except OSError as exc:
        print(f"Không ghi được log {output_path}: {exc}", file=sys.stderr)
        return 1


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(
        description="Ghi log Serial ESP32 realtime ra màn hình và file."
    )
    parser.add_argument("--port", required=True, help="Cổng Serial, ví dụ COM3")
    parser.add_argument(
        "--baud",
        type=int,
        default=DEFAULT_BAUD_RATE,
        help=f"Tốc độ Serial (mặc định {DEFAULT_BAUD_RATE})",
    )
    default_log_dir = Path(__file__).resolve().parents[1] / "logs"
    parser.add_argument(
        "--output",
        type=Path,
        help=f"File log đích; mặc định tạo file theo thời gian trong {default_log_dir}",
    )
    args = parser.parse_args()
    if args.baud <= 0:
        parser.error("--baud phải lớn hơn 0")

    output_path = args.output or new_log_path(default_log_dir)
    return record_serial(args.port, args.baud, output_path)


if __name__ == "__main__":
    raise SystemExit(main())
