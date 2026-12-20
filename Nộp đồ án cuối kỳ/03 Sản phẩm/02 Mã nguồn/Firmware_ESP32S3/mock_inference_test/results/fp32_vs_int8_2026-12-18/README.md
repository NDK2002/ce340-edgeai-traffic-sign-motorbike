# FP32 so với INT8 trên ESP32-S3 – 18/12/2026

- **Bo:** ESP32-S3 N16R8 + OV3660, cổng `/dev/cu.usbmodem5D2F0146331`.
- **Firmware:** `mock_inference_test` env `esp32s3_n16r8`, build ở thư mục gương `~/ce340-build-fp32`. So với repo chỉ khác `src/models.h` (thêm `traffic_sign_fp32` sau `traffic_sign_int8`, bản chụp ở `models_mirror.h`). Header FP32 18 MB không commit.
- **Model:**
  - INT8: S8, `.tflite` 1.038.768 B (SHA `8400f48a…`).
  - FP32: gói của Sơn 18/12, `.tflite` 2.880.452 B (SHA `afb76f1e…`), convert từ `saved_model` của Trung.
- **Cách đo:** 2 model đo trong cùng một lượt, cùng bo, cùng input rỗng, arena ở PSRAM, 20 lần `Invoke()` bao bằng `esp_timer_get_time()`. Arena là `arena_used_bytes()` sau `AllocateTensors()`.
- **Thư viện:** đúng bản đã khoá trong repo (`dependencies.lock`: esp-nn 1.5.0, esp-tflite-micro 1.4.3), cùng bản dùng cho số đo 12/12.

## Kết quả (`bench.log`)

| | FP32 | INT8 | Thay đổi |
| :--- | ---: | ---: | :--- |
| Kích thước model | 2.812,9 KB | 1.014,4 KB | −63,9% |
| Arena dùng (`arena_used_bytes`) | 1.106,3 KB | 359,7 KB | −67,5% |
| `Invoke()` trung bình (max) | 4.745,5 ms (4.788,1) | 283,7 ms (283,7) | nhanh 16,7 lần |
| Arena nằm ở | PSRAM | PSRAM | khối SRAM trống lớn nhất 216 KB |

- INT8 lặp lại đúng số 12/12: `Invoke` 283,7 so với 283,6 ms, arena 359,7 KB, pipeline B 301,9 so với 301,7 ms (3,3 FPS).
- Arena cấp cho pipeline là 396,6 KB = 359,7 KB + 10% + 1 KB dự phòng (`arena_with_margin`).
- FP32 chạy bằng kernel float tham chiếu của TFLite Micro. ESP-NN chỉ tăng tốc phép int8, nên phần lớn chênh lệch 16,7 lần đến từ lượng tử INT8 + ESP-NN.
- 3 cảnh báo `task_wdt` (IDLE0) xuất hiện trong lúc `Invoke` FP32 kéo dài ~4,7 s. Chỉ là cảnh báo, bo không reset (0 dòng `rst:`), `CSV,hw,end` vẫn in.

## Phát hiện phụ: bản esp-nn mới nhanh hơn (`../fp32_vs_int8_2026-12-18_espnn160/`)

Lượt đầu build ở thư mục gương mới, trình quản lý thành phần tự lấy bản mới nhất (esp-nn 1.6.0, esp-tflite-micro 1.4.4, esp32-camera 2.2.0) vì `pio.sh` không chép `dependencies.lock` sang gương.

| | esp-nn 1.5.0 (khoá) | esp-nn 1.6.0 |
| :--- | ---: | ---: |
| INT8 `Invoke()` | 283,7 ms | 161,4 ms |
| INT8 arena dùng | 359,7 KB | 338,6 KB |
| Pipeline B (QVGA, ROI 160) | 301,9 ms / 3,3 FPS | 174,3 ms / 5,7 FPS |
| FP32 `Invoke()` | 4.745,5 ms | 4.744,5 ms |

- FP32 không đổi, đúng với việc ESP-NN chỉ tác động phép int8.
- Bản 1.6.0 đạt mục tiêu ≥ 5 FPS nhưng chưa đạt < 150 ms. Chưa kiểm tra độ chính xác và chưa chạy trên `traffic_sign_alert`, nên **chưa dùng cho demo**. Đổi thư viện sát ngày bảo vệ cần cả nhóm đồng ý.
- `pio.sh` chép `dependencies.lock` của gương ngược về repo. Lock trong repo đã được trả về bản khoá 1.5.0, bản 1.6.0 lưu ở `../fp32_vs_int8_2026-12-18_espnn160/dependencies.lock`.

## Tệp

- `bench.log`, `firmware_sha256.txt`, `models_mirror.h`: lượt esp-nn 1.5.0.
- `../fp32_vs_int8_2026-12-18_espnn160/`: lượt esp-nn 1.6.0.
- Lệnh chạy lại: `zsh ~/ce340-data/fw/run_fp32_bench.sh` (nạp firmware gương, ghi log vào thư mục này).
