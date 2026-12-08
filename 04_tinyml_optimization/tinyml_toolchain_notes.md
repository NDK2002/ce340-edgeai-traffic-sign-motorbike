# `[S1]` Ghi chú kỹ thuật TinyML Toolchain và khả năng tương thích ESP32-S3

- Phụ trách: Hoàng Cao Sơn (`25730061`)
- Cập nhật: 19/11/2026 (đồng bộ với khung huấn luyện của Phạm Thành Trung)
- Môi trường chạy: Google Colab (Linux) cho `tfmot`, `onnx2tf`, `TFLiteConverter` (tránh xung đột thư viện trên Windows).

## 1. Ngân sách phần cứng mục tiêu (`ESP32-S3 N16R8`)

| Tài nguyên | Thông số phần cứng | Ngân sách cho TinyML | Ghi chú |
| :--- | :--- | :--- | :--- |
| Flash | 16 MB | Model `.tflite` / `.h`: `< 500 KB - 1.5 MB` | Chia sẻ với firmware, driver camera, font/icon OLED |
| Octal PSRAM | 8 MB (né `GPIO 33-37`) | `kTensorArenaSize`: `1 MB - 4 MB` | Bắt buộc bật `OPI PSRAM` khi build firmware |
| Internal SRAM | ~512 KB | Stack và DMA buffer camera | Chỉ chứa được tensor arena cỡ nhỏ (< ~250 KB) |
| CPU | Xtensa LX7 Dual-Core 240 MHz | Mục tiêu độ trễ 1 khung: `< 150 ms` | Hỗ trợ tập lệnh vector `ESP-NN` cho toán tử `int8` chuẩn |

## 2. Tách 2 luồng nén mô hình (Pruning và Full INT8)

Phiên bản thư viện theo `requirements.txt`:
- `tensorflow>=2.17.0,<2.18.0`, `tf-keras>=2.17.0,<2.18.0`, `tensorflow-model-optimization>=0.7.5` (`0.8.1`)
- `numpy>=1.26.0,<2.0.0`, `onnx>=1.15.0,<1.18.0`, `protobuf>=4.25.3,<5.0.0`
- `onnx2tf>=1.20.0` (cài trên Google Colab/Linux)

### Luồng A - Nhánh TensorFlow / Keras (`MobileNetV2-SSD` và CNN)

```text
Keras Model (.keras / SavedModel, TF_USE_LEGACY_KERAS=1)
  -> tfmot.sparsity.keras.prune_low_magnitude (Fine-tuning)
  -> tfmot.sparsity.keras.strip_pruning()
  -> TFLiteConverter.from_keras_model()
     (Optimize.DEFAULT, representative_dataset [-1, 1], TFLITE_BUILTINS_INT8, input/output tf.int8)
  -> model_int8.tflite -> model_int8.h (alignas(16))
```

Quy ước theo `03_models_benchmark/detection/mobilenetv2_ssd.py`:
1. Đặt `os.environ["TF_USE_LEGACY_KERAS"] = "1"` trước khi `import tensorflow as tf` để dùng Keras 2 API tương thích `tfmot`.
2. Dải chuẩn hóa `representative_dataset` cho `MobileNetV2-SSD` là RGB float32 thuộc `[-1, 1]` (`(img / 127.5) - 1.0`), không dùng `[0, 1]`.
3. Đầu ra `MobileNetV2-SSD` (160x160) gồm 2 tensor: `class_logits (1, 3752, 13)` và `box_offsets (1, 3752, 4)`. Bước giải mã anchor và NMS thực hiện ngoài đồ thị bằng C++.

### Luồng B - Nhánh PyTorch (`YOLOv8n` / `YOLOv5u nano`)

```text
PyTorch (.pt)
  -> Structured Channel Pruning / torch.nn.utils.prune + prune.remove()
  -> torch.onnx.export (opset=12/13, simplify=True) -> best.onnx
  -> onnx2tf -i best.onnx -oiqt -cind ... (trên Google Colab Linux)
  -> model_int8.tflite -> model_int8.h
```

Lưu ý về Pruning trên PyTorch:
- `torch.nn.utils.prune` mặc định chỉ là Unstructured Pruning (đặt trọng số về 0 nhưng giữ nguyên shape tensor).
- `tflite-micro` trên ESP32-S3 không có sparse kernel, nên Unstructured Pruning không làm nhỏ file `.tflite` và không giảm thời gian suy luận; mức giảm dung lượng khoảng 4 lần chủ yếu đến từ Quantization FP32 -> INT8.
- Để Pruning giảm kích thước và FLOPs thật trên vi điều khiển, cần dùng Structured Channel Pruning (cắt bỏ hẳn filter/channel).
- Dải chuẩn hóa `representative_dataset` cho YOLO là RGB float32 thuộc `[0, 1]` (`img / 255.0`), đầu ra ở `160x160` có dạng `(1, 16, 525)`.

## 3. Bảng kiểm toán tử (`tflite-micro` / `ESP-NN` trên ESP32-S3)

| Nhóm toán tử | Ops chuẩn `tflite-micro` (hỗ trợ INT8) | Rủi ro khi chuyển từ MobileNetV2-SSD / YOLOv8n | Hướng xử lý |
| :--- | :--- | :--- | :--- |
| Conv và Pool | `CONV_2D`, `DEPTHWISE_CONV_2D`, `AVERAGE_POOL_2D`, `MAX_POOL_2D` | Chạy ổn trên cả SSD và YOLO | Đăng ký qua `MicroMutableOpResolver` |
| Activation | `RELU`, `RELU6`, `LOGISTIC` (Sigmoid) | `YOLOv8n` dùng `SiLU` (`MUL` + `LOGISTIC`) chậm hơn `ReLU6` | Ưu tiên `MobileNetV2` (`ReLU6`) cho vi điều khiển |
| Tensor và Shape | `RESHAPE`, `CONCATENATION`, `ADD`, `MUL`, `PAD`, `STRIDED_SLICE` | `YOLOv8n` có thể sinh `TRANSPOSE` 5D hoặc `SPLIT_V` từ head DFL | Dùng `onnx2tf` tối ưu layout; kiểm tra danh sách op bằng `Interpreter` |
| Upsample / Resize | `RESIZE_NEAREST_NEIGHBOR`, `RESIZE_BILINEAR` | Resize với kích thước động dễ lỗi trên `tflite-micro` | Export ONNX với static shape (`batch = 1`, `imgsz = 160`) |
| Quantize / Head | `QUANTIZE`, `DEQUANTIZE`, `SOFTMAX`, `FULLY_CONNECTED` | Không đưa `NonMaxSuppression` (NMS) vào graph TFLite | Viết decode box và NMS bằng C++ trên ESP32-S3 |

Phương án dự phòng: nếu nhánh `YOLOv8n` phát sinh toán tử không được `tflite-micro` hỗ trợ hoặc độ trễ vượt quá `150 ms` ở `160x160`, nhóm ưu tiên dùng **MobileNetV2-SSD** hoặc bộ phân loại trên vùng ROI.
