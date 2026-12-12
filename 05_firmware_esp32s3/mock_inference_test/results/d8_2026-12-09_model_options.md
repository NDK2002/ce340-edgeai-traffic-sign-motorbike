# `[D8]` Đánh giá khả năng chạy trên ESP32-S3: ROI 11 lớp, ESPDet-Pico, YOLOv8n VR-TSD (09/12/2026)

Trả lời yêu cầu của Trung ngày 09/12: xem khả năng nén INT8, tích hợp và tốc độ/RAM trên bo của 3 gói bàn giao. Bo chưa cắm nên số dưới đây là **phân tích trên máy tính**, chưa phải số đo trên bo.

Cách làm:
- Đếm phép nhân-cộng (MAC) và tham số trực tiếp từ đồ thị ONNX / TFLite của từng model.
- Với ROI 11 lớp: lượng tử full INT8 thật từ `mobilenetv2_roi_cls.keras` + 150 ảnh calibration trong gói, chạy bằng TFLite Micro (gói Python `tflite-micro`). Cách đo arena này lệch ~1% so với bo thật (đối chiếu SSD035: 663,5 KB trên máy tính, 657,3 KB trên bo).
- Ước lượng thời gian bằng tỷ lệ phép tính với SSD035 đã đo thật trên bo ở `[D6]` (101,7 MMAC → 719 ms, arena trên PSRAM, ~7 ms/MMAC). **Chỉ là ước lượng tuyến tính**: model khác cấu trúc, kernel khác, arena nằm SRAM hay PSRAM đều làm lệch kết quả.

## Bảng so sánh

| Model | Ảnh vào | Tham số | MMAC | Arena / bộ nhớ kích hoạt | Runtime cần | Ước lượng thời gian 1 khung | Độ chính xác nhóm báo cáo |
| :--- | :--- | ---: | ---: | :--- | :--- | ---: | :--- |
| SSD035 (`[D6]`, đối chiếu) | 160 | - | 101,7 | 657 KB đo trên bo (PSRAM) | TFLite Micro | **719 ms đo thật** | mAP@0,5 test 2,29% |
| **ROI MobileNetV2 alpha 0,5 (11 lớp)** | 128 | 0,7 M | 31,3 | **343,8 KB** (TFLite Micro, INT8 thật) | TFLite Micro, firmware hiện có | ~220 ms | Top-1 crop test 81,89% |
| ESPDet-Pico (1 lớp, chỉ tìm vị trí) | 320 | 0,35 M | 66 | ≥ 800 KB (riêng 1 tầng lớn nhất) | ESP-DL + ESP-PPQ (README gói) | ~470 ms, cộng ROI ~220 ms | AP50 test 18,71% (chỉ định vị) |
| YOLOv8n VR-TSD (10 lớp) | 640 | 3,01 M | **4.046** | ≥ 4,8 MB (riêng 1 tầng lớn nhất) | Cần chuyển ONNX → TFLite + decoder YOLO mới | **~29 giây** | mAP@0,5 test 73,69% |
| YOLOv8n nếu xuất lại ở 320 | 320 | 3,01 M | ~1.012 | ≥ 1,2 MB | Như trên | ~7 giây | Chưa đo, biển nhỏ sẽ giảm mạnh |

## ROI 11 lớp: đã sẵn sàng nạp bo

- Bản INT8 Duy tự nén để đo trước (bản chính thức vẫn là `[S8]` của Sơn): `.tflite` 995.152 byte, SHA256 `3a2f7580…`. Đầu vào `[1, 128, 128, 3]` int8, scale 1/127,5, zero point -1 (đúng chuẩn hóa [-1, 1] của firmware). Đầu ra `[1, 11]`.
- Op: `ADD`, `CONV_2D`, `DEPTHWISE_CONV_2D`, `FULLY_CONNECTED`, `MEAN`, `SOFTMAX`, đều có trong firmware.
- Arena 343,8 KB, **trùng khớp** lần kiểm tra trước bằng trọng số ngẫu nhiên ([`d8_2026-12-08_roi_precheck.md`](d8_2026-12-08_roi_precheck.md)). Lớn hơn SRAM trống ~279 KB sau khi bật camera nên sẽ chạy trên PSRAM.
- INT8 và FP32 cho cùng top-1 trên 144/150 ảnh calibration (ảnh lấy từ train, chưa phải validation). Sai lệch trên validation do `[S8]` đánh giá.
- TFLite Micro và TFLite thường cho cùng top-1 trên 16/16 ảnh thử.

> **Cập nhật 12/12 sau Issue #25 (PR #29, #30):** con số `81,89%` ở bảng trên là test đầy đủ, có rò rỉ cảnh `vn_dashcam` giữa train/val/test. Trên tập test sạch (`235` crop, `03_models_benchmark/comparison/issue25_clean_weather/roi_clean_metrics.json`): FP32 Top-1 `71,06%` / Macro-F1 `70,55%`, **INT8 `68,09%` / `66,32%`**. Khi trình bày độ chính xác của bản chạy trên bo, dùng số INT8 tập sạch.

## Nhận xét

- **YOLOv8n VR-TSD không chạy thời gian thực được trên ESP32-S3.** Khối lượng tính gấp ~40 lần SSD035, mà SSD035 đã mất 719 ms. Kể cả xuất lại ở 320 vẫn cỡ vài giây mỗi khung. Bộ nhớ kích hoạt riêng một tầng đã ≥ 4,8 MB ở 640. Ngoài ra còn phải chuyển ONNX → TFLite, thêm op (`SPLIT`, `RESIZE_NEAREST_NEIGHBOR`, `TRANSPOSE`, `STRIDED_SLICE`, `LOGISTIC`…) và viết decoder + NMS mới. Đề xuất: giữ YOLOv8n làm benchmark độ chính xác trên GPU, ghi rõ trong báo cáo là không triển khai lên bo, kèm số đo SSD035 làm căn cứ.
- **ESPDet-Pico + ROI khả thi về khối lượng tính** (66 MMAC, nhẹ hơn SSD035), nhưng:
  - Bộ định vị còn yếu (AP50 test 18,71%), tức là bỏ sót phần lớn biển trước khi tới bước phân loại.
  - Gói bàn giao yêu cầu ESP-DL + ESP-PPQ, khác runtime TFLite Micro đang dùng. Chạy 2 model trên 2 runtime trong cùng firmware là việc tích hợp mới, chưa có decoder.
  - Ước lượng tổng ~0,7 giây/khung (~1,4 FPS) nếu chạy qua TFLite Micro. Tốc độ thật của ESP-DL chưa đo.
  - Đề xuất: hướng phát triển sau đợt bảo vệ, không đưa vào demo 16/12.
- **Demo 16/12 dùng ROI 11 lớp + vùng cắt cố định góc trên-phải** như kế hoạch tuần 8. Đo trên bo bản 128 (đã có header), nếu chưa đạt < 150 ms thì so với bản 96×96 qua env `roi_sweep`.

## Đo trên bo khi cắm bo

```bash
./05_firmware_esp32s3/pio.sh mock_inference_test run -t upload
```

```bash
./05_firmware_esp32s3/pio.sh mock_inference_test run -e roi_sweep -t upload
```

```bash
./05_firmware_esp32s3/pio.sh traffic_sign_alert run -t upload
```

Header ROI 11 lớp đặt tại `04_tinyml_optimization/traffic_sign_model_int8.h` (không commit). Bản SSD035 cũ đã sao lưu ngoài repo.
