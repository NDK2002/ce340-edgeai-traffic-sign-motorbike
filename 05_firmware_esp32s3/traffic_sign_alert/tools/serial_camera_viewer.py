#!/usr/bin/env python3
"""Display camera preview frames and model regions received over the ESP32 serial port."""

from __future__ import annotations

import argparse
import base64
from dataclasses import dataclass
from io import BytesIO
import math
import queue
import threading
import tkinter as tk
from tkinter import ttk

from PIL import Image, ImageDraw, ImageTk


BAUD_RATE = 460800
FRAME_PREFIX = "CSV,view,"


@dataclass(frozen=True)
class ViewFrame:
    sequence: int
    frame_width: int
    frame_height: int
    roi: tuple[int, int, int, int] | None
    box: tuple[int, int, int, int] | None
    class_id: int
    score: float
    jpeg: bytes


def _parse_rectangle(fields: list[str], start: int) -> tuple[int, int, int, int]:
    return (
        int(fields[start]),
        int(fields[start + 1]),
        int(fields[start + 2]),
        int(fields[start + 3]),
    )


def _validate_rectangle(
    rectangle: tuple[int, int, int, int],
    frame_width: int,
    frame_height: int,
    name: str,
    *,
    allow_empty: bool = False,
) -> tuple[int, int, int, int] | None:
    x, y, width, height = rectangle
    if allow_empty and rectangle == (0, 0, 0, 0):
        return None
    if (
        x < 0
        or y < 0
        or width <= 0
        or height <= 0
        or x + width > frame_width
        or y + height > frame_height
    ):
        raise ValueError(f"{name} is outside the camera frame")
    return rectangle


def _preview_size(jpeg: bytes) -> tuple[int, int]:
    try:
        with Image.open(BytesIO(jpeg)) as image:
            image.verify()
            return image.size
    except (OSError, ValueError) as exc:
        raise ValueError("invalid JPEG preview") from exc


def parse_view_record(line: str) -> ViewFrame:
    """Parse and validate one CSV,view record from the firmware."""
    fields = line.rstrip("\r\n").split(",", maxsplit=16)
    if len(fields) != 17 or fields[0] != "CSV" or fields[1] != "view":
        raise ValueError("invalid CSV,view field count")

    try:
        sequence = int(fields[2])
        frame_width, frame_height = int(fields[3]), int(fields[4])
        roi_values = _parse_rectangle(fields, 5)
        has_box = int(fields[9])
        box_values = _parse_rectangle(fields, 10)
        class_id = int(fields[14])
        score = float(fields[15])
        jpeg = base64.b64decode(fields[16], validate=True)
    except ValueError as exc:
        raise ValueError("invalid CSV,view field value") from exc

    if sequence < 0 or frame_width <= 0 or frame_height <= 0:
        raise ValueError("invalid frame metadata")
    if has_box not in (0, 1) or class_id < -1 or class_id > 10:
        raise ValueError("invalid detection metadata")
    if not math.isfinite(score) or not 0.0 <= score <= 1.0:
        raise ValueError("invalid prediction score")

    roi = _validate_rectangle(
        roi_values, frame_width, frame_height, "ROI", allow_empty=True
    )
    box = (
        _validate_rectangle(box_values, frame_width, frame_height, "predicted box")
        if has_box
        else None
    )
    image_width, image_height = _preview_size(jpeg)

    if image_width <= 0 or image_height <= 0 or abs(
        image_width * frame_height - image_height * frame_width
    ) > max(frame_width, frame_height):
        raise ValueError("preview aspect ratio does not match the camera frame")

    return ViewFrame(
        sequence=sequence,
        frame_width=frame_width,
        frame_height=frame_height,
        roi=roi,
        box=box,
        class_id=class_id,
        score=score,
        jpeg=jpeg,
    )


def draw_dashed_rectangle(
    draw: ImageDraw.ImageDraw, bounds: tuple[int, int, int, int], fill: str
) -> None:
    left, top, right, bottom = bounds
    dash_length, gap = 8, 5
    for x in range(left, right + 1, dash_length + gap):
        draw.line((x, top, min(x + dash_length, right), top), fill=fill, width=2)
        draw.line(
            (x, bottom, min(x + dash_length, right), bottom), fill=fill, width=2
        )
    for y in range(top, bottom + 1, dash_length + gap):
        draw.line((left, y, left, min(y + dash_length, bottom)), fill=fill, width=2)
        draw.line(
            (right, y, right, min(y + dash_length, bottom)), fill=fill, width=2
        )


class SerialCameraViewer:
    def __init__(self, port_name: str) -> None:
        self.port_name = port_name
        self.stop_event = threading.Event()
        self.frames: queue.Queue[ViewFrame] = queue.Queue(maxsize=2)
        self.messages: queue.Queue[str] = queue.Queue()

        self.root = tk.Tk()
        self.root.title("CE340 - ESP32 camera / prediction viewer")
        self.root.geometry("1020x820")
        self.root.minsize(640, 480)

        self.status = ttk.Label(
            self.root, text=f"Đang mở {port_name} ở {BAUD_RATE} baud..."
        )
        self.status.pack(fill=tk.X, padx=12, pady=(12, 4))

        self.image_label = ttk.Label(
            self.root, text="Đang chờ ảnh từ ESP32...\nHãy nạp firmware và đóng Serial Monitor."
        )
        self.image_label.pack(expand=True, padx=12, pady=8)

        self.details = ttk.Label(self.root, text=" ")
        self.details.pack(fill=tk.X, padx=12, pady=(4, 12))

        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.reader = threading.Thread(target=self.read_serial, daemon=True)
        self.reader.start()
        self.root.after(100, self.update_ui)

    def read_serial(self) -> None:
        try:
            import serial
        except ImportError:
            self.messages.put(
                "Thiếu pyserial. Cài requirements-viewer.txt theo README của firmware."
            )
            return

        try:
            with serial.Serial(self.port_name, BAUD_RATE, timeout=1) as port:
                self.messages.put(
                    f"Đã kết nối {self.port_name}. Đang chờ frame camera..."
                )
                while not self.stop_event.is_set():
                    raw = port.readline()
                    if not raw:
                        continue
                    try:
                        line = raw.decode("ascii").rstrip("\r\n")
                    except UnicodeDecodeError:
                        continue
                    if not line.startswith(FRAME_PREFIX):
                        continue
                    try:
                        frame = parse_view_record(line)
                    except ValueError as exc:
                        self.messages.put(f"Bỏ qua frame lỗi: {exc}")
                        continue
                    self._offer_frame(frame)
        except serial.SerialException as exc:
            if not self.stop_event.is_set():
                self.messages.put(
                    f"Không đọc được {self.port_name}: {exc}. "
                    "Đóng Serial Monitor và kiểm tra lại cổng COM."
                )

    def _offer_frame(self, frame: ViewFrame) -> None:
        try:
            self.frames.put_nowait(frame)
        except queue.Full:
            try:
                self.frames.get_nowait()
            except queue.Empty:
                pass
            self.frames.put_nowait(frame)

    def update_ui(self) -> None:
        while True:
            try:
                self.status.configure(text=self.messages.get_nowait())
            except queue.Empty:
                break

        latest: ViewFrame | None = None
        while True:
            try:
                latest = self.frames.get_nowait()
            except queue.Empty:
                break
        if latest is not None:
            self.show_frame(latest)
        if not self.stop_event.is_set():
            self.root.after(100, self.update_ui)

    def show_frame(self, frame: ViewFrame) -> None:
        with Image.open(BytesIO(frame.jpeg)) as source:
            image = source.convert("RGB")
        draw = ImageDraw.Draw(image)
        scale_x = image.width / frame.frame_width
        scale_y = image.height / frame.frame_height

        if frame.roi is not None:
            x, y, width, height = frame.roi
            bounds = (
                round(x * scale_x),
                round(y * scale_y),
                round((x + width) * scale_x),
                round((y + height) * scale_y),
            )
            draw.rectangle(bounds, outline="#32e875", width=2)

        if frame.box is not None:
            x, y, width, height = frame.box
            bounds = (
                round(x * scale_x),
                round(y * scale_y),
                round((x + width) * scale_x),
                round((y + height) * scale_y),
            )
            draw_dashed_rectangle(draw, bounds, "#ff4545")

        display_width = min(960, image.width * 3)
        display_height = round(display_width * image.height / image.width)
        image = image.resize(
            (display_width, display_height), Image.Resampling.LANCZOS
        )
        photo = ImageTk.PhotoImage(image)
        self.image_label.configure(image=photo, text="")
        self.image_label.image = photo

        if frame.class_id < 0:
            prediction = "Chưa có dự đoán"
        elif frame.class_id == 10:
            prediction = f"Nền / không phải biển ({frame.score:.0%})"
        else:
            prediction = f"Lớp {frame.class_id} ({frame.score:.0%})"
        if frame.box is None:
            localization = "Classifier chỉ phân loại ROI, không xuất bounding box"
        else:
            localization = "Khung đỏ nét đứt: bounding box SSD"
        roi_text = "ROI chưa có"
        if frame.roi is not None:
            x, y, width, height = frame.roi
            roi_text = (
                f"ROI x={x}, y={y}, w={width}, h={height} "
                f"({x / frame.frame_width:.0%}, {y / frame.frame_height:.0%})"
            )
        self.details.configure(
            text=(
                f"Frame {frame.sequence} | {frame.frame_width}×{frame.frame_height} | "
                f"Dự đoán: {prediction}\n"
                f"Khung xanh lá: vùng đầu vào model | {localization}\n{roi_text}"
            )
        )
        self.status.configure(
            text=f"{self.port_name} · {BAUD_RATE} baud · khung xanh = ROI · khung đỏ = SSD"
        )

    def close(self) -> None:
        self.stop_event.set()
        self.root.destroy()

    def run(self) -> None:
        self.root.mainloop()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Xem ảnh camera ESP32 và vùng dự đoán qua cổng USB/Serial."
    )
    parser.add_argument("--port", required=True, help="Cổng Serial, ví dụ COM3")
    args = parser.parse_args()
    SerialCameraViewer(args.port).run()


if __name__ == "__main__":
    main()
