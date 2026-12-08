# Kết quả đo trên ESP32-S3 - lần chạy 1/1

## Phần cứng

| Thời điểm | Flash (MB) | PSRAM (MB) | SRAM trống (KB) | PSRAM trống (KB) | Nhiệt độ chip (°C) |
|---|---|---|---|---|---|
| boot | 16 | 8 | 314 | 8166 | 33.8 |
| after_models | 16 | 8 | 314 | 8166 | 35.8 |
| after_camera | 16 | 8 | 279 | 6966 | 35.8 |
| end | 16 | 8 | 279 | 7866 | 38.8 |

## Thẻ microSD

Ghi tuần tự 512 KB: 1646.6 KB/s.

## So sánh model (chỉ thời gian Invoke, input rỗng)

| Model | Input | Kiểu | Kích thước (KB) | Tensor Arena (KB) | Invoke PSRAM (ms) | Invoke SRAM (ms) | SRAM nhanh hơn | Invoke/s tối đa |
|---|---|---|---|---|---|---|---|---|
| traffic_sign_int8 | 160x160x3 | INT8 | 1889.8 | 657.3 | 719.0 | - | - | 1.4 |
| mock_int8_160 | 160x160x3 | INT8 | 5.8 | 95.2 | 50.2 | 49.5 | ×1.01 | 20.2 |

*"-" ở cột SRAM: arena không vừa SRAM trong, model buộc chạy trên PSRAM.*

## Camera

| Khung hình | Kích thước | Bytes/frame | Chụp TB (ms) | Frame OK |
|---|---|---|---|---|
| QVGA | 320×240 | 153600 | 90.0 | 20 |
| VGA | 640×480 | 614400 | 180.1 | 20 |

## Pipeline đầu-cuối (chụp → cắt ROI + resize → Invoke → argmax)

| Model | Phương án | Frame | Vùng cắt | Chụp (ms) | Tiền xử lý (ms) | Invoke (ms) | Tổng (ms) | FPS |
|---|---|---|---|---|---|---|---|---|
| traffic_sign_int8 | A_qvga_full | QVGA | 320x240 | 0.0 | 6.6 | 761.2 | 767.9 | 1.3 |
| traffic_sign_int8 | B_qvga_roi160 | QVGA | 160x160 | 0.0 | 6.1 | 760.9 | 767.1 | 1.3 |
| traffic_sign_int8 | C_vga_roi160 | VGA | 160x160 | 0.0 | 6.4 | 809.5 | 815.9 | 1.2 |
| traffic_sign_int8 | C2_vga_roi320 | VGA | 320x320 | 0.0 | 6.8 | 809.5 | 816.4 | 1.2 |

Nhanh nhất: **B_qvga_roi160** - 1.3 FPS (767.1 ms/khung).

## Soak (chạy liên tục)

| Model / phương án | Thời gian (phút) | FPS TB | FPS thấp nhất | Nhiệt độ cao nhất (°C) | PSRAM trống thấp nhất (KB) | Số lỗi |
|---|---|---|---|---|---|---|
| traffic_sign_int8 / B_qvga_roi160 | 30.0 | 1.3 | 1.3 | 39.8 | 7142.0 | 0 |

*Dòng tiêu thụ (mA) đọc trên USB tester trong lúc soak - ghi tay vào báo cáo.*

![model_latency](charts_2026-12-04_ssd/model_latency.png)

![pipeline_breakdown](charts_2026-12-04_ssd/pipeline_breakdown.png)

![soak](charts_2026-12-04_ssd/soak.png)
