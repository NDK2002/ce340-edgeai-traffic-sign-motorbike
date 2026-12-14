# Báo cáo lượng tử hóa Full INT8 cho ROI Classifier 11 lớp & Đánh giá khả thi YOLOv8n VR-TSD (`[S8]`)

- **Dự án:** Nhận diện biển báo giao thông Việt Nam cho xe máy trên Edge AI (`CE340.G12.LT.TTNT` — Nhóm 007)
- **Phụ trách:** Hoàng Cao Sơn (`25730061`)
- **Ngày thực hiện:** `09/12/2026` *(cập nhật đối chiếu bo thật `[D8]-2` và tập sạch Issue #25 ngày `14/12/2026`)*
- **Đầu vào đã xác minh (`[T9]-1` / PR #21):**
  - Gói ROI 11 lớp từ Phạm Thành Trung: xác minh toàn vẹn **`165/165` SHA-256** (`0` lỗi).
  - Kiến trúc: `MobileNetV2 (α=0,50)`, input cố định `batch=1`, shape `[1, 128, 128, 3]`, chuẩn hóa `[-1, 1]`, đầu ra xác suất `[1, 11]` (10 lớp biển + `10_background`).
  - Hiệu chuẩn (calibration): `150` ảnh trong thư mục `calibration/` lấy đều từ tập `train` (không dùng `val`/`test`).

---

## 1. Kết quả nén Full INT8 (`quantize_real_model.py --branch tf`)

| Thông số | Giá trị xác nhận | Ghi chú |
| :--- | :--- | :--- |
| Kích thước FP32 (`.keras` gốc) | `3.470.542 B` (`3.389,2 KB` / `3,31 MB`) | SHA-256: `cd93e2b5...` |
| Kích thước FP32 (`.tflite` từ `saved_model`) | `2.880.452 B` (`2.812,9 KB` / `2,75 MB`) | `saved_model.pb` SHA-256: `c0dbe2ec...` |
| **Kích thước Full INT8 (`.tflite`)** | **`1.038.768 B` (`1.014,4 KB` / `0,99 MB`)** | SHA-256: `8400f48a34ba4e07510359de775f36e4246b88b9a706599ee981534f333af1ad` |
| **Kích thước C-array header (`.h`, `alignas(16)`)** | `6.493.105 B` | SHA-256: `6a44f2c9958374b68b5ae2ee78d5df6699d035f74ced4cacad908ddf91d4919d` |
| **Tỷ lệ nén dung lượng** | **`70,07%`** vs `.keras` (`63,94%` vs FP32 `.tflite`) | Đạt ngưỡng `>= 70%` so với bản `.keras`; vừa gọn phân vùng App Flash `6 MB` |
| **Input tensor (`#0`)** | `serving_default_images:0`, `[1, 128, 128, 3]`, **`int8`** | `scale = 0.0078431`, `zero_point = -1` |
| **Output tensor (`#0`)** | `StatefulPartitionedCall:0`, `[1, 11]`, **`int8`** | `scale = 0.0039062` (`1/256`), `zero_point = -128` |
| **Toán tử TFLite (6 ops)** | `ADD`, `CONV_2D`, `DEPTHWISE_CONV_2D`, `FULLY_CONNECTED`, `MEAN`, `SOFTMAX` | **100% thuộc tập hỗ trợ TFLM / `ESP-NN`**, `0` unsupported ops |
| **Ước tính tính toán** | `63,854 M` ops (`31,927 M` MACs) | Nhẹ hơn nhiều so với SSD `160×160` |
| **Trạng thái xác minh bo ESP32-S3** | `tflm_device_verified: true` *(đo `[D8]-2` ngày `12/12/2026`, trước PR #32)* | Khớp SHA-256 `8400f48a...` / `6a44f2c9...`; Pipeline B `301,7 ms` (`3,3 FPS`), Arena `396,6 KB` ở PSRAM, soak 30 phút `0` lỗi (`178/180` mốc Serial), dòng `mA`: chưa đo (`N/A`). Chưa có log đo lại sau PR #32 |

> **Ghi chú kỹ thuật:** Trên TensorFlow `2.22`, hàm `_convert_tf_branch` trong [`quantize_real_model.py`](./quantize_real_model.py) đã được cập nhật dùng `from_concrete_functions([loaded.signatures["serving_default"]], loaded)` kèm `experimental_enable_resource_variables = False` để tránh lỗi `READ_VARIABLE` khi chuyển `SavedModel` sang Full INT8.

---

## 2. Đối chiếu độ chính xác FP32 vs Full INT8 trên `ce340_roi_cls_v2`

Cả hai mô hình (`SavedModel FP32` và `traffic_sign_model_int8.tflite`) được đánh giá trên cùng bộ ảnh crop `128×128` (chuẩn hóa `[-1, 1]`, cùng quy trình `PIL.Image`, lấy `argmax` trực tiếp chưa áp ngưỡng cảnh báo 3 khung):

| Tập đánh giá | Phiên bản | Số ảnh | Top-1 Accuracy | Macro-F1 (11 lớp) | Nhầm nền → biển (BG FP) | Bỏ sót biển → nền (Sign FN) | Khớp argmax FP32/INT8 | MAE xác suất | Latency Host CPU (ms) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`val`** *(nghiệm thu `[S8]`)* | FP32 | 1.221 | `87,80%` | `86,85%` | `13,02%` | `5,90%` | — | — | `5,55` |
| **`val`** *(nghiệm thu `[S8]`)* | **INT8** | 1.221 | **`86,40%`** | **`84,01%`** | **`10,07%`** | `9,34%` | **`92,38%`** | `0,01422` | **`0,52`** |
| *Chênh lệch (`Δ = INT8 − FP32`)* | *val* | — | **`-1,40 pp`** ✅ | **`-2,84 pp`** ✅ | **`-2,95 pp`** | `+3,44 pp` | — | — | *Nhanh hơn `10,7×`* |
| `test` *(tham chiếu thêm)* | FP32 | 602 | `81,89%` | `77,00%` | `11,94%` | `4,49%` | — | — | `6,03` |
| `test` *(tham chiếu thêm)* | **INT8** | 602 | `77,57%` | `71,89%` | `9,95%` | `10,97%` | `90,70%` | `0,02010` | `0,53` |
| *Chênh lệch (`Δ = INT8 − FP32`)* | *test* | — | `-4,32 pp` | `-5,11 pp` | `-1,99 pp` | `+6,48 pp` | — | — | *Nhanh hơn `11,4×`* |

### Nhận xét đối chiếu
1. **Trên tập `val` đầy đủ (1.221 ảnh):** Cả Top-1 (`-1,40 pp`) và Macro-F1 (`-2,84 pp`) đều nằm trong ngưỡng cho phép `<= 3,0%`; đồng thời tỷ lệ báo nhầm nền giảm `-2,95 pp` (`13,02%` → `10,07%`).
2. **Trên tập `test` đầy đủ (602 ảnh):** Suy giảm cao hơn (`-4,32 pp` Top-1, `-5,11 pp` Macro-F1), chủ yếu do các mẫu biển ranh giới (độ tự tin thấp) bị dịch nhẹ sang lớp `background` (`Sign FN` tăng `+6,48 pp` trong khi `BG FP` giảm `-1,99 pp`). Cần ghi nhận trung thực giới hạn này trong báo cáo; hướng mở rộng để cải thiện độ chính xác INT8 là QAT (Quantization-Aware Training).
3. **Đối chiếu trên tập sạch Issue #25 (PR #29, PR #30 & [`issue25_roi_clean_split_check.md`](../06_reports_slides/issue25_roi_clean_split_check.md)):** Trên cùng bộ CSV đóng băng `roi_classifier_int8_predictions_{val,test}.csv` (commit `1817477`, khớp quy trình `quantize_tensor/lroundf` của firmware):
   - **`test` sạch (`235` crop, `7` lớp có mặt):** INT8 đạt **`68,09%` Top-1 / `66,32%` Macro-F1** (so với FP32 `71,06%` / `70,55%`, tức `Δ = -2,98 pp` Top-1 và `-4,24 pp` Macro-F1; tỷ lệ khớp `argmax` `91,91%`).
   - **`val` sạch (`332` crop, `9` lớp có mặt):** INT8 đạt **`80,12%` Top-1 / `74,48%` Macro-F1** (so với FP32 `80,72%` / `75,55%`, tức `Δ = -0,60 pp` Top-1 và `-1,07 pp` Macro-F1; tỷ lệ khớp `argmax` `93,67%`).
   - *Lưu ý:* Tập sạch chỉ bao phủ một phần lớp và cỡ mẫu nhỏ (`1–4` nhóm cảnh/lớp), dùng để ước lượng mức lạc quan do rò rỉ cảnh, không thay thế tập đầy đủ 10 lớp.
4. **Kết quả nạp & xác minh trên bo ESP32-S3 (`[D8]-2`, ngày `12/12/2026`, [`d8_2026-12-12_roi11.md`](../05_firmware_esp32s3/mock_inference_test/results/d8_2026-12-12_roi11.md)):** File `traffic_sign_model_int8.h` (`alignas(16)`, output `[1, 11]` `int8`) đã nạp chạy thật thành công với `6/6` ops ESP-NN, `Invoke()` = `283,6 ms`, Pipeline B = `301,7 ms` (`3,3 FPS`), Arena `359,7 KB` (benchmark) / `396,6 KB` (pipeline) trên **PSRAM** (do sau khi bật camera khối SRAM liên tiếp lớn nhất chỉ còn `216 KB`), soak 30 phút `0` lỗi/không reset (`178/180` mốc Serial), dòng điện `mA` chưa đo (`N/A` — chưa có USB tester). Kết quả này đo **trước PR #32** và chưa đạt mục tiêu tốc độ `< 150 ms` / `>= 5 FPS`.

---

## 3. Đánh giá khả thi trên ESP32-S3: `ROI Classifier 11 lớp INT8` vs `YOLOv8n VR-TSD (640×640)`

Phản hồi đề xuất của Phạm Thành Trung (PR #21) về việc so sánh khả năng nén INT8 và chạy trên `ESP32-S3-CAM N16R8` giữa **`YOLOv8n VR-TSD`** (đã xác minh `167/167` SHA-256, `best.onnx` = `12.245.888 B` / `11,68 MB`, `best.pt` = `30,52 MB`) và **`ROI Classifier 11 lớp INT8`**:

| Tiêu chí kỹ thuật | `ROI Classifier 11 lớp INT8` (`128×128`) | `MobileNetV2-SSD α=0,35 INT8` (`160×160`, `[D6]`) | `YOLOv8n VR-TSD` (`640×640`, PR #21) |
| :--- | :---: | :---: | :---: |
| **Kích thước INT8 (`.tflite`)** | **`0,99 MB`** *(đã nén, `1.014,4 KB`)* | `1,85 MB` *(đã nén)* | Ước tính `~3,1–3,4 MB` *(từ ONNX `11,68 MB`)* |
| **Tensor đầu vào (INT8)** | `128×128×3` = **`48 KB`** | `160×160×3` = `75 KB` | `640×640×3` = **`1.200 KB` (`1,17 MB`)** |
| **Tensor đầu ra** | `[1, 11]` (`11 B`) | `[1, 3752, 4] + [1, 3752, 13]` | `[1, 14, 8400]` (`117.600` phần tử) |
| **Khối lượng tính toán (MACs)** | **`31,9 M` MACs** | `~70–100 M` MACs | **`~4.350 M` MACs** *(gấp `~136×` ROI!)* |
| **Tensor Arena trên ESP32-S3** | **`359,7 KB`** (bench) / **`396,6 KB`** (pipe) — **PSRAM** *(đo `[D8]-2` 12/12; SRAM trống sau camera còn `216 KB`)* | `657,3 KB` *(chạy PSRAM)* | Ước tính **`~2,5–4,0 MB` (bắt buộc PSRAM)** |
| **Độ trễ trên ESP32-S3** | **`283,6 ms`** (`Invoke`) / **`301,7 ms`** (`3,3 FPS`, Pipe B, trước PR #32 — chưa đạt `< 150 ms`) | `767,1 ms` (`1,3 FPS`, không đạt) | Dự kiến **nhiều giây / khung** *(không thể real-time)* |
| **Dòng điện trên ESP32-S3 (mA)** | `N/A` *(chưa đo — chưa có USB tester)* | `N/A` *(chưa đo)* | `N/A` *(chưa triển khai bo)* |
| **Tương thích firmware hiện tại** | **Đã chạy thật (`[D8]-2`, 12/12)** (`model_output.h` hỗ trợ `[1, 11]`) | Đã chạy (`[D6]`) | **Chưa hỗ trợ** (cần viết mới decoder `[1,14,8400]` + NMS C++) |

### Khuyến nghị chốt phương án cho Nhóm 007
1. **Nhánh demo trực tiếp trên ESP32-S3 (`[D8]` / `[D9]`):** Khóa triển khai **`ROI Classifier 11 lớp INT8`** trong môi trường bàn test có kiểm soát; báo cáo trung thực tốc độ đo ngày `12/12/2026` (`301,7 ms / 3,3 FPS`, Arena `396,6 KB` ở PSRAM, `mA` chưa đo) và phân biệt rõ bản đo trước PR #32 với trạng thái chưa có log bo mới sau PR #32.
2. **Nhánh mô hình phát hiện toàn ảnh GPU/Edge mạnh (Báo cáo Chương 4):** Giữ **`YOLOv8n VR-TSD` (`640×640`, Test mAP@0.5 `73,69%`)** làm mốc đối chứng định lượng cho kiến trúc phát hiện toàn khung trên phần cứng mạnh hơn (ví dụ Raspberry Pi / Jetson Nano), và nêu rõ giới hạn bộ nhớ/tính toán (`4,35 G MACs`, input `1,17 MB`) khiến `640×640` không khả thi cho thời gian thực trên vi điều khiển `ESP32-S3`.
3. **Về `ESPDet-Pico + ROI`:** Do `ESPDet-Pico` mới đạt `18,71%` test mAP@0.5 và chưa qua cổng kỹ thuật `12/12`, chỉ nên thử nghiệm tích hợp sau khi Duy đã đo xong và khóa xong bản demo ổn định của `ROI Classifier 11 lớp INT8`.

---

## 4. Lệnh tái lập (`[S8]`)

```bash
python 04_tinyml_optimization/quantize_real_model.py \
  --branch tf \
  --model path/to/roi_11cls_handoff/saved_model \
  --calib-dir path/to/roi_11cls_handoff/calibration \
  --imgsz 128 \
  --max-calib 150 \
  --output-tflite 04_tinyml_optimization/traffic_sign_model_int8.tflite \
  --output-header 04_tinyml_optimization/traffic_sign_model_int8.h \
  --output-json 04_tinyml_optimization/roi_classifier_model_int8.json
```

> Lưu ý: Truyền `--output-json` riêng để không ghi đè file `traffic_sign_model_int8.json` của nhánh SSD; khối `val_comparison` trong `roi_classifier_model_int8.json` được ghi bổ sung từ bước đối chứng trên tập `val`/`test`.
