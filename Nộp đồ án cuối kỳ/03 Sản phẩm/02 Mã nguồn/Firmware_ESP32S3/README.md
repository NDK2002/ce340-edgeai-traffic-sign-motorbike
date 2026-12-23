# Firmware_ESP32S3 - Phần cứng, Ngoại vi và Firmware TFLite Micro

- Phương án phần cứng: mạch breadboard tối giản, cảnh báo qua màn hình OLED SH1106, LED đỏ và còi buzzer passive.
- Demo chính thực hiện bằng cách phát video/ảnh mẫu trước camera đặt cố định trên bàn.

## Danh sách thành phần

| File / thư mục | Nội dung |
| :--- | :--- |
| [`bom_and_hardware_specs.md`](./bom_and_hardware_specs.md) | Cấu hình bo `ESP32-S3-CAM N16R8`, danh mục linh kiện (BOM), sơ đồ chân (tránh `GPIO 33-37` của PSRAM) và ngân sách bộ nhớ. |
| [`images/`](./images/) | Sơ đồ đấu dây và hình minh họa linh kiện. |
| [`mock_inference_test/`](./mock_inference_test/README.md) | Firmware đo hiệu năng: kiểm tra Flash/PSRAM, Tensor Arena và thời gian `Invoke()` trên các model trong `models.h`, đo thời gian chụp QVGA/VGA, pipeline A/B/C/C2 và soak test 30 phút. |
| [`traffic_sign_alert/`](./traffic_sign_alert/README.md) | Firmware cảnh báo chính: chụp ảnh -> cắt ROI -> suy luận TFLite Micro (classifier hoặc SSD) -> chống báo nhầm (3 khung liên tiếp, tự hạ còn 2 khi dưới 4 FPS, cooldown) -> OLED + LED + buzzer; kèm `host_tests/` và cấu hình mô phỏng Wokwi. |
| [`peripherals_test/`](./peripherals_test/README.md) | Driver và chương trình kiểm thử ngoại vi OLED SH1106, buzzer PWM, LED đỏ và nút mute. |
| [`tools/`](./tools/) | Các script Python phân tích log Serial (`bench_report.py`, `alert_report.py`, `d8_roi_gate.py`), kiểm tra header model (`d8_roi_preflight.py`) và tạo fixture kiểm thử. |
| [`pio.sh`](./pio.sh) | Script hỗ trợ build/nạp PlatformIO khi đường dẫn thư mục chứa dấu cách. |
| [`release_artifacts/`](./release_artifacts/) | File nhị phân firmware bản mô phỏng Wokwi (`traffic_sign_alert_wokwi_2026-12-13.bin`). |
