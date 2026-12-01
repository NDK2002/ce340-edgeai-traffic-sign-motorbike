# Báo cáo phân tích tối ưu hóa TinyML: Quantization INT8 và Structured Pruning (`[S4]` / `[S6]`)

- Dự án: Nhận diện biển báo giao thông Việt Nam cho xe máy trên Edge AI (CE340)
- Phụ trách: Hoàng Cao Sơn (`25730061`)
- Phần cứng mục tiêu: `ESP32-S3-CAM N16R8` (16 MB Flash, 8 MB OPI PSRAM, cảm biến `OV3660`, nhân tăng tốc vector `ESP-NN` qua `tflite-micro`)
- Trạng thái (cập nhật 01/12/2026): Đã hoàn thiện khung báo cáo, phần phân tích kỹ thuật và script khảo sát. Nhóm đã có Dataset v2 (3.295 ảnh / 4.195 biển báo) và kết quả kiểm tra bo mạch thật (~5,6 FPS với model mẫu); hiện chờ trọng số thật (`batch = 1`) từ `[T5]` (Phạm Thành Trung) và số liệu đo latency/FPS thật từ `[D6]` (Vũ Văn Duy) để điền vào bảng thực nghiệm.

## 1. Cấu hình lượng tử hóa Full Integer (PTQ INT8)

Quy trình lượng tử hóa được cài đặt tại [`04_tinyml_optimization/quantize_real_model.py`](./quantize_real_model.py):

- Chế độ lượng tử hóa: Full Integer Quantization (`TFLITE_BUILTINS_INT8`), toàn bộ trọng số, kích hoạt, đầu vào và đầu ra đều dùng kiểu `int8`.
- Dữ liệu hiệu chuẩn: 100 - 200 ảnh thực tế từ tập train (`[K1]`), resize về `160x160` (hoặc `192x192`):
  - Nhánh TensorFlow/Keras (`MobileNetV2-SSD`): chuẩn hóa về dải `[-1.0, 1.0]`.
  - Nhánh PyTorch/ONNX (`YOLOv8n` / `YOLOv5u nano`): chuyển qua `onnx2tf` (`-oiqt`, `per-tensor`) với đầu vào NCHW chuẩn hóa `[0.0, 1.0]`.
- Đầu ra bàn giao cho firmware:
  - `traffic_sign_model_int8.tflite`
  - `traffic_sign_model_int8.h` (mảng `alignas(16) const unsigned char`, kèm macro `INPUT_SCALE`, `INPUT_ZERO_POINT` và alias `g_traffic_sign_model_int8`)
  - `traffic_sign_model_int8.json` (metadata tensor I/O, scale và zero-point).

## 2. Vì sao Unstructured Pruning không tăng tốc trên ESP32-S3

Khi khảo sát cắt tỉa mô hình (`[S6]`), cần phân biệt rõ hai cách làm:

1. **Unstructured Pruning (đặt từng trọng số nhỏ về 0):** tạo ra ma trận thưa với các số `0` nằm rải rác. Nhân `ESP-NN` trên ESP32-S3 thực hiện phép nhân tích lũy (`CONV_2D`, `DEPTHWISE_CONV_2D`) bằng tập lệnh SIMD trên tensor đặc (dense tensor) và hiện không có sparse kernel để bỏ qua phép nhân với `0` ở cấp phần tử. Do đó dù tỷ lệ số `0` đạt 50% - 80%, kích thước file `.tflite` (không nén zip), dung lượng SRAM/PSRAM Tensor Arena, số phép tính MACs và độ trễ trên ESP32-S3 gần như không đổi.
2. **Structured Pruning (cắt bỏ nguyên filter / channel):** đánh giá tầm quan trọng theo chuẩn L1-norm của từng filter `Conv2D` (giữ nguyên các head dự đoán `ssd_class_*` / `ssd_box_*` và zero hóa đồng bộ `BatchNormalization` liền sau) ở các mức 20%, 30%, 40% để đo độ nhạy, sau đó thu hẹp kênh vật lý và fine-tune lại trước khi lượng tử hóa INT8. Mô hình sau khi thu gọn vẫn là dense tensor tương thích hoàn toàn với `ESP-NN` nhưng số chiều kênh giảm trực tiếp, giúp giảm đồng thời dung lượng Flash (`.h`), Tensor Arena, FLOPs và độ trễ. Lưu ý: `tf.keras.applications.MobileNetV2` chỉ cung cấp pretrained ImageNet cho các mốc rời rạc `alpha` thuộc `{0.35, 0.50, 0.75, 1.0}` (tương ứng giảm 25% kênh ở `0.75` và 50% ở `0.50`); với nhánh YOLO dùng `torch_pruning`.

## 3. Bảng đối chiếu thực nghiệm: FP32, INT8 và Structured Pruning

> Chờ số liệu thật: sau khi chạy `quantize_real_model.py` và `prune_and_tradeoff.py` trên Google Colab với weights `[T5]` cùng kết quả đo `[D6]` (`bench_report.py` và USB tester), cập nhật số liệu vào bảng dưới đây.

| Cấu hình mô hình | Định dạng | Tỉ lệ cắt tỉa | Kích thước (KB) | Tỷ lệ nén vs FP32 | mAP@0.5 (%) | Δ mAP | Latency ESP32-S3 (ms) | FPS | Tensor Arena (KB) | Dòng (mA) | 100% Ops TFLM/ESP-NN |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Baseline (`FP32`) | FP32 | 0% | *TBD* | - | *TBD* | - | *TBD* | *TBD* | *TBD* | *TBD* | - |
| Full INT8 (`PTQ`) | INT8 | 0% | *TBD* | Mục tiêu >= 70% | *TBD* | Mục tiêu <= 3.0% | *TBD* | Mục tiêu >= 5 - 10 | *TBD* | *TBD* | *TBD* |
| Structured Pruned 20% + INT8 | INT8 | 20% | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* |
| Structured Pruned 30% + INT8 | INT8 | 30% | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* |
| Structured Pruned 40% + INT8 | INT8 | 40% | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* |

## 4. Phân tích Pareto và tiêu chí chọn cấu hình đóng gói

Cấu hình được chọn nạp lên thiết bị cần thỏa mãn đồng thời 4 điều kiện:
1. Tỷ lệ nén dung lượng >= 70% so với bản FP32 gốc để nằm gọn trong phân vùng Flash.
2. Mức suy giảm `mAP@0.5` sau lượng tử hóa và cắt tỉa <= 3.0% so với bản FP32.
3. Độ trễ suy luận một khung hình trên ESP32-S3 < 150 ms (đạt >= 5 - 10 FPS với pipeline ROI).
4. 100% toán tử thuộc tập hỗ trợ của `tflite-micro` / `ESP-NN`, không lỗi cấp phát Tensor Arena.

Lệnh tạo bảng đối chiếu và biểu đồ Pareto tự động từ dữ liệu đo:

```bash
python 04_tinyml_optimization/prune_and_tradeoff.py pareto \
  --csv 04_tinyml_optimization/tradeoff_results.csv \
  --out-png 04_tinyml_optimization/pareto_tradeoff.png \
  --out-json 04_tinyml_optimization/pareto_summary.json
```
