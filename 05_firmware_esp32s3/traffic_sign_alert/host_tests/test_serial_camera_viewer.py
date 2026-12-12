import base64
from io import BytesIO
from pathlib import Path
import sys

import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from serial_camera_viewer import parse_view_record


def make_record(
    *,
    roi: tuple[int, int, int, int] = (480, 0, 160, 160),
    box: tuple[int, int, int, int] = (500, 20, 50, 60),
    has_box: int = 1,
    class_id: int = 3,
    score: float = 0.9,
) -> str:
    image = Image.new("RGB", (320, 240), "white")
    buffer = BytesIO()
    image.save(buffer, format="JPEG")
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    return (
        f"CSV,view,7,640,480,{roi[0]},{roi[1]},{roi[2]},{roi[3]},"
        f"{has_box},{box[0]},{box[1]},{box[2]},{box[3]},"
        f"{class_id},{score:.5f},{encoded}"
    )


def test_parse_ssd_record_with_roi_and_box() -> None:
    frame = parse_view_record(make_record())

    assert frame.sequence == 7
    assert (frame.frame_width, frame.frame_height) == (640, 480)
    assert frame.roi == (480, 0, 160, 160)
    assert frame.box == (500, 20, 50, 60)
    assert frame.class_id == 3
    assert frame.score == pytest.approx(0.9)
    assert frame.jpeg.startswith(b"\xff\xd8")


def test_parse_classifier_record_without_box() -> None:
    frame = parse_view_record(
        make_record(
            roi=(0, 0, 160, 160),
            box=(0, 0, 0, 0),
            has_box=0,
            class_id=10,
        )
    )

    assert frame.roi == (0, 0, 160, 160)
    assert frame.box is None
    assert frame.class_id == 10


@pytest.mark.parametrize(
    "record",
    [
        make_record(roi=(600, 0, 100, 160)),
        make_record(box=(620, 0, 50, 40)),
        make_record(score=float("nan")),
        make_record(class_id=11),
    ],
)
def test_reject_invalid_prediction_metadata(record: str) -> None:
    with pytest.raises(ValueError):
        parse_view_record(record)


def test_reject_invalid_jpeg() -> None:
    fields = make_record().split(",", maxsplit=16)
    fields[16] = base64.b64encode(b"not a jpeg").decode("ascii")
    record = ",".join(fields)

    with pytest.raises(ValueError, match="JPEG"):
        parse_view_record(record)
