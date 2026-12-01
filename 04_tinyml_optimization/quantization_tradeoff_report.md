# Báo cáo Phân tích Tối ưu hóa TinyML: Quantization INT8 & Structured Pruning (`[S4]` / `[S6]`)

* **Dự án:** Nhận diện biển báo giao thông Việt Nam cho xe máy trên Edge AI (CE340)
* **Phụ trách:** Hoàng Cao Sơn (`25730061`) — Kỹ sư Tối ưu hóa TinyML
* **Mục tiêu phần cứng:** `ESP32-S3-CAM N16R8` (16 MB Flash, 8 MB OPI PSRAM, cảm biến `OV3660` đã nghiệm thu ở PR #9, nhân tăng tốc vector `ESP-NN` qua `tflite-micro`)
* **Trạng thái (cập nhật 01/12/2026):** 🟡 **Khung báo cáo & Phân tích kỹ thuật đã sẵn sàng** — Đã có **Dataset v2 (`3.295` ảnh / `4.195` biển báo, `ce340_dataset_v2.zip` — PR #10)** và bo mạch thật đã nghiệm thu (**PR #9**, ~5,6 FPS với mock). Hiện chỉ còn chờ trọng số thật (`batch = 1`) từ `[T5]` (Phạm Thành Trung — theo dõi tại **Issue #11**) và số liệu đo latency/FPS thật trên bo mạch từ `[D6]` (Vũ Văn Duy) để điền bảng định lượng cuối cùng.

---

## 1. Cấu hình Lượng tử hóa Full Integer (PTQ INT8)

Quy trình lượng tử hóa chính thức được đóng gói tại [`04_tinyml_optimization/quantize_real_model.py`](./quantize_real_model.py):

- **Chế độ lượng tử hóa:** Full Integer Quantization (`TFLITE_BUILTINS_INT8`), toàn bộ trọng số (`weights`), kích hoạt (`activations`), đầu vào (`input`) và đầu ra (`output`) đều sử dụng kiểu `int8`.
- **Dữ liệu hiệu chuẩn (Calibration):** 100–200 ảnh thực tế từ tập train (`[K1]`), kích thước chuẩn hóa đầu vào `160x160` (hoặc `192x192`):
  - Nhánh TensorFlow/Keras (`MobileNetV2-SSD`): chuẩn hóa về dải `[-1.0, 1.0]`.
  - Nhánh PyTorch/ONNX (`YOLOv8n` / `YOLOv5u nano`): chuyển đổi qua `onnx2tf` (`-oiqt`, `per-tensor`) với đầu vào NCHW chuẩn hóa `[0.0, 1.0]`.
- **Đóng gói cho Firmware:** Xuất đồng thời:
  - `traffic_sign_model_int8.tflite`
  - `traffic_sign_model_int8.h` (mảng `alignas(16) const unsigned char`, kèm macro `INPUT_SCALE`, `INPUT_ZERO_POINT`, và alias `g_traffic_sign_model_int8`)
  - `traffic_sign_model_int8.json` (metadata tensor I/O, scale, zero-point).

---

## 2. Phân tích Kỹ thuật: Vì sao Unstructured Pruning không tăng tốc trên ESP32-S3?

Trong quá trình khảo sát cắt tỉa mô hình (`[S6]`), cần phân biệt rõ hai hướng tiếp cận:

1. **Unstructured Pruning (Cắt tỉa phi cấu trúc — đặt từng trọng số nhỏ về `0`):**
   - **Cơ chế:** Tạo ra các ma trận thưa (sparse matrices) với nhiều phần tử bằng `0` nằm rải rác trong tensor.
   - **Hạn chế trên ESP32-S3 (`tflite-micro` / `ESP-NN`):** Nhân `ESP-NN` tối ưu phép nhân-tích lũy (`CONV_2D`, `DEPTHWISE_CONV_2D`) bằng tập lệnh SIMD vector trên các **tensor đặc (dense tensors)**. Hiện `tflite-micro` trên ESP32-S3 **không có sparse kernel** để bỏ qua phép nhân với `0` ở cấp phần tử.
   - **Hệ quả:** Dù tỷ lệ số `0` đạt 50%–80%, kích thước file `.tflite` (không nén zip), dung lượng SRAM Tensor Arena, số phép tính MACs và **độ trễ suy luận (latency) trên ESP32-S3 gần như không đổi**.

2. **Structured Pruning (Cắt tỉa có cấu trúc — cắt bỏ nguyên Filter / Channel):**
   - **Cơ chế:** Đánh giá độ nhạy theo chuẩn $L_1$-norm của từng filter `Conv2D` (bảo toàn các head dự đoán `ssd_class_*` / `ssd_box_*` và zero hóa đồng bộ `BatchNormalization` liền sau) ở các mức **20%, 30%, 40%**, sau đó thu hẹp kênh vật lý và fine-tune lại trước khi lượng tử hóa INT8. *(Lưu ý: `tf.keras.applications.MobileNetV2` chỉ cung cấp pretrained ImageNet cho các mốc rời rạc `alpha ∈ {0.35, 0.50, 0.75, 1.0}`, tương ứng mức giảm kênh 25% ở `alpha=0.75` và 50% ở `alpha=0.50`; với nhánh YOLO dùng `torch_pruning`.)*
   - **Lợi ích thực tế trên ESP32-S3:** Mô hình thu gọn vẫn là **dense tensor** tương thích 100% với `ESP-NN`, nhưng số chiều kênh giảm trực tiếp → giảm đồng thời **kích thước Flash (`.h`), dung lượng Tensor Arena (SRAM/PSRAM), số FLOPs và độ trễ suy luận (ms)**.

---

## 3. Bảng Đối chiếu Thực nghiệm: FP32 vs INT8 vs Structured Pruning

> *[CHỜ SỐ LIỆU THẬT]* — Sau khi chạy `quantize_real_model.py` và `prune_and_tradeoff.py` trên Google Colab với weights `[T5]` + đo thực nghiệm `[D6]` (`bench_report.py` + USB tester), cập nhật số liệu vào bảng dưới đây:

| Cấu hình mô hình | Định dạng | Tỉ lệ cắt tỉa | Kích thước (KB) | Tỷ lệ nén vs FP32 | mAP@0.5 (%) | Δ mAP | Latency ESP32-S3 (ms) | FPS | Tensor Arena (KB) | Dòng (mA) | 100% Ops TFLM/ESP-NN |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Baseline (`FP32`) | FP32 | 0% | *TBD* | — | *TBD* | — | *TBD* | *TBD* | *TBD* | *TBD* | — |
| Full INT8 (`PTQ`) | INT8 | 0% | *TBD* | *Mục tiêu $\ge 70\%$* | *TBD* | *Mục tiêu $\le 3.0\%$* | *TBD* | *Mục tiêu $\ge 5–10$* | *TBD* | *TBD* | *TBD* |
| Structured Pruned 20% + INT8 | INT8 | 20% | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* |
| Structured Pruned 30% + INT8 | INT8 | 30% | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* |
| Structured Pruned 40% + INT8 | INT8 | 40% | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* |

---

## 4. Phân tích Pareto Trade-off & Lựa chọn Cấu hình Đóng gói

- **Tiêu chí chọn cấu hình tối ưu (`Pareto-optimal`):**
  1. Tỷ lệ nén dung lượng $\ge 70\%$ so với FP32 gốc để nằm gọn trong phân vùng Flash và tối ưu tốc độ nạp PSRAM.
  2. Độ suy giảm `mAP@0.5` sau lượng tử hóa & cắt tỉa $\le 3.0\%$ so với FP32 gốc.
  3. Độ trễ suy luận 1 khung hình trên ESP32-S3 $< 150\text{ ms}$ (đạt $\ge 5–10\text{ FPS}$ với pipeline ROI).
  4. 100% toán tử thuộc tập hỗ trợ của `tflite-micro` / `ESP-NN` (không rơi về fallback chậm hoặc lỗi cấp phát Arena).
- **Lệnh sinh bảng & biểu đồ Pareto tự động từ kết quả đo:**
  ```bash
  python 04_tinyml_optimization/prune_and_tradeoff.py pareto \
    --csv 04_tinyml_optimization/tradeoff_results.csv \
    --out-png 04_tinyml_optimization/pareto_tradeoff.png \
    --out-json 04_tinyml_optimization/pareto_summary.json
  ```
