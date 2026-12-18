# 04_tinyml_optimization - Tối ưu hóa TinyML (Pruning và Quantization INT8)

- Phụ trách chính: Hoàng Cao Sơn (`[S1]` - `[S8]`)
- Môi trường khuyến nghị: Google Colab (Linux) để chạy `tfmot`, `onnx2tf`, `TFLiteConverter` (tránh xung đột thư viện trên Windows).

## Danh sách file

| File | Vai trò | Trạng thái |
| :--- | :--- | :--- |
| `tinyml_toolchain_notes.md` | Tách 2 luồng toolchain (TF/Keras và PyTorch/ONNX) và bảng kiểm toán tử tương thích ESP-NN / TFLM trên ESP32-S3 | Hoàn thành |
| `quantize_int8_mock.py` | Script PTQ Full INT8 trên model mẫu, tạo file `.h` ban đầu cho firmware | Hoàn thành Tuần 4 |
| `mock_model_int8.h` | Mảng C-array model mẫu (`alignas(16)`) phục vụ thử nghiệm pipeline | Hoàn thành Tuần 4 |
| `quantize_real_model.py` | Script lượng tử hóa Full INT8 cho mô hình thật: hỗ trợ 2 nhánh TF (`from_concrete_functions` cho SavedModel) và ONNX, xuất `.tflite`, C-array `.h` và metadata `.json` (`--output-json`) | Hoàn thành Tuần 8 (`[S8]`) |
| `traffic_sign_model_int8.json` | Metadata I/O, ops và xác nhận chạy bo `[D6]` (`tflm_device_verified: true`) cho SSD INT8 | Hoàn thành (`[S5]`) |
| `roi_classifier_model_int8.json` | Metadata I/O, SHA-256 và đối chứng `val` FP32/INT8 cho ROI Classifier 11 lớp INT8 | Hoàn thành (`[S8]`) |
| `roi_int8_validation_report.md` | Báo cáo nén Full INT8 ROI Classifier 11 lớp (bảng số chuẩn FP32/INT8 ở mục 2a, phân rã kích thước ở mục 1b) và đánh giá khả thi YOLOv8n VR-TSD trên ESP32-S3 | Hoàn thành (`[S8]`) |
| `roi_int8_evidence.py` | **Chạy lại mọi số của phần INT8 bằng 1 lệnh**: phân rã kích thước `.tflite` (trọng số / bias / tham số per-channel / đồ thị), Top-1 và Macro-F1 FP32/INT8 từ CSV đóng băng, confusion matrix test | Mới (chuẩn bị bảo vệ) |
| `roi_int8_evidence.json`, `figures/roi_confusion_test_fp32_vs_int8.png` | Đầu ra của `roi_int8_evidence.py` | Mới |
| `prune_and_tradeoff.py` | Script đo độ nhạy pruning (masking 20%–40% filter theo L1-norm, chưa fine-tune) và vẽ Pareto (`Accuracy vs Size vs Latency`) | Script hoàn thành; **pruning chưa thành công** (mAP về gần 0, chưa có mô hình pruned dùng được) |
| `tradeoff_results.csv` | Dữ liệu thực nghiệm FP32 / INT8 / L1 masking 20%–40% trên `MobileNetV2-SSD α=0,35` kèm kết quả `[D6]` | Hoàn thành (`[S6]`) |
| `pareto_summary.json` | Tóm tắt biên Pareto (kèm `latency_label`, `esp32_latency_ms`, `esp32_fps`, `timing_source`) | Hoàn thành (`[S6]`) |
| `pareto_tradeoff.png` | Biểu đồ Pareto Trade-off sinh từ `tradeoff_results.csv` | Hoàn thành (`[S6]`) |
| `quantization_tradeoff_report.md` | Báo cáo phân tích INT8, so sánh Structured và Unstructured Pruning trên ESP32-S3 và bảng đối chiếu số liệu `[S6]` | Hoàn thành (`[S6]`) |
| `tests/test_prune_and_tradeoff.py` | Bộ unit test kiểm tra logic Pareto, đọc CSV và filter masking | Hoàn thành (`[S6]`) |
| `tests/test_quantize_real_model.py` | Bộ unit test kiểm tra mặc định và cờ `--output-json` của `quantize_real_model.py` | Hoàn thành |

## Chạy lại số liệu INT8 của ROI Classifier (dùng khi bảo vệ)

```bash
pip install tflite matplotlib numpy
python 04_tinyml_optimization/roi_int8_evidence.py \
  --tflite "Nộp đồ án cuối kỳ/03 Sản phẩm/02 Mã nguồn/AI_TinyML/04_tinyml_optimization/traffic_sign_model_int8.tflite"
```

Kết quả in ra màn hình: phân rã `1.038.768 B` của file INT8, Top-1/Macro-F1 FP32 và INT8 trên val/test, độ lệch `Δ`.

## Hướng dẫn lượng tử hóa mô hình thật (`quantize_real_model.py`)

Script hỗ trợ cả 2 nhánh mô hình của đồ án:
1. Nhánh TensorFlow / Keras (`--branch tf`): dùng cho MobileNetV2-SSD (`.keras` hoặc SavedModel), chuẩn hóa ảnh hiệu chuẩn về `[-1, 1]`.
2. Nhánh PyTorch / ONNX (`--branch onnx`): dùng cho YOLOv8n / YOLOv5u (`.onnx`), chuyển qua `onnx2tf` (`-oiqt`) với chuẩn hóa `[0, 1]` (định dạng NCHW).

### 1. Cài đặt môi trường (trên Google Colab)

```bash
pip install -r requirements.txt
pip install onnx2tf
```

### 2. Chạy lượng tử hóa

Nhánh MobileNetV2-SSD (TensorFlow/Keras):

```bash
python 04_tinyml_optimization/quantize_real_model.py \
  --branch tf \
  --model path/to/mobilenetv2_ssd.keras \
  --calib-dir 01_dataset/processed/images/train \
  --imgsz 160 \
  --max-calib 150 \
  --output-tflite 04_tinyml_optimization/traffic_sign_model_int8.tflite \
  --output-header 04_tinyml_optimization/traffic_sign_model_int8.h
```

Nhánh YOLOv8n / YOLOv5u (ONNX):

```bash
python 04_tinyml_optimization/quantize_real_model.py \
  --branch onnx \
  --model path/to/yolov8n.onnx \
  --calib-dir 01_dataset/processed/images/train \
  --imgsz 160 \
  --max-calib 150 \
  --input-name images \
  --output-tflite 04_tinyml_optimization/traffic_sign_model_int8.tflite \
  --output-header 04_tinyml_optimization/traffic_sign_model_int8.h
```

### 3. Tiêu chí đầu ra

- Tỷ lệ nén dung lượng: >= 70% so với bản FP32 `.tflite` (cùng định dạng). Kết quả ROI Classifier: `63,94%` cả file (chưa đạt), riêng phần trọng số nhỏ `3,85×`; phần còn lại là tham số lượng tử per-channel (xem `roi_int8_validation_report.md` mục 1b).
- Toán tử TFLM / ESP-NN: 100% toán tử nằm trong danh sách hỗ trợ của `tflite-micro` trên ESP32-S3.
- File C-array đầu ra: căn chỉnh 16 bytes (`alignas(16)`), kèm `traffic_sign_model_int8_len` và file metadata `.json` chứa scale và zero-point (dùng `--output-json` nếu muốn tách riêng metadata như `roi_classifier_model_int8.json` để không ghi đè `traffic_sign_model_int8.json`).
- Tích hợp firmware: khi có file `04_tinyml_optimization/traffic_sign_model_int8.h`, firmware `05_firmware_esp32s3/` tự ưu tiên nạp mô hình thật này lên đầu danh sách.

## Hướng dẫn khảo sát Structured Pruning và Pareto (`prune_and_tradeoff.py`)

### 1. Khảo sát độ nhạy Structured Filter Pruning (20% - 40% trên Colab)

```bash
python 04_tinyml_optimization/prune_and_tradeoff.py prune \
  --model path/to/mobilenetv2_ssd.keras \
  --ratios 0.2 0.3 0.4 \
  --out-dir 04_tinyml_optimization/pruned_models
```

Bước trên dùng L1-norm filter masking (giữ nguyên các head dự đoán `ssd_class_*`/`ssd_box_*` và zero hóa đồng bộ `BatchNormalization` liền sau) để đo độ nhạy mAP. Khi đóng gói xuống ESP32-S3 cần thu gọn kênh vật lý theo `alpha` thuộc `{0.75, 0.50, 0.35}` trên MobileNetV2 hoặc `torch_pruning` trên YOLO rồi fine-tune trước khi chạy `quantize_real_model.py`.

### 2. Tính Pareto Frontier và xuất biểu đồ

```bash
# Chạy với dữ liệu benchmark thật:
# Cột bắt buộc: variant,model_size_kb,map_05 (thang 0-100),latency_ms
# Cột tùy chọn: pruning_ratio (0.0-1.0),quantized,arena_kb,current_ma
python 04_tinyml_optimization/prune_and_tradeoff.py pareto \
  --csv 04_tinyml_optimization/tradeoff_results.csv \
  --latency-label "ms trên Host CPU" \
  --out-png 04_tinyml_optimization/pareto_tradeoff.png \
  --out-json 04_tinyml_optimization/pareto_summary.json

# Chạy thử với dữ liệu minh họa (không ghi đè ảnh/JSON)
python 04_tinyml_optimization/prune_and_tradeoff.py pareto --demo

# Chạy unit test
pytest 04_tinyml_optimization/tests -v
```
