# Kế hoạch thực hiện Đồ án Tuần 5 (18/11 - 24/11/2026)

Môn: **Trí tuệ nhân tạo cho Hệ thống nhúng (CE340.G12.LT.TTNT)** - **Nhóm 007**  
Trạng thái: **Tổng kết Tuần 5 (25/11/2026)** - Đã hoàn thành và hợp nhất dữ liệu thật kèm script tăng cường thời tiết (`[K1][K2]`, PR #5), script lượng tử hóa mô hình thật PTQ INT8 (`[S3]`, PR #7), firmware cảnh báo demo + mô phỏng Wokwi + giải mã SSD trên chip + công cụ tổng hợp log (`[D3][D4]`, PR #8) và lập `Báo cáo Tuần 5 CE340.docx`. Phần huấn luyện GPU 3 mô hình thật đang tiếp tục sang Tuần 6.

Tài liệu liên quan: [Đề cương chi tiết Đồ án CE340.md](./Đề%20cương%20chi%20tiết%20Đồ%20án%20CE340.md) | [Kế hoạch thực hiện Tuần 4.md](./Kế%20hoạch%20thực%20hiện%20Tuần%204.md) | [classes.yaml](./01_dataset/classes.yaml) | [tinyml_toolchain_notes.md](./04_tinyml_optimization/tinyml_toolchain_notes.md) | [bom_and_hardware_specs.md](./05_firmware_esp32s3/bom_and_hardware_specs.md)

Mục tiêu chính Tuần 5:
1. Hoàn thiện bộ dữ liệu thật >= 1.000 ảnh gán nhãn 12 lớp QCVN 41:2019 kèm script tăng cường thời tiết (đạt).
2. Huấn luyện đầy đủ 3 mô hình baseline (`YOLOv8n`, `YOLOv5u nano`, `MobileNetV2-SSD`) trên GPU (đang chạy).
3. Hoàn thiện script lượng tử hóa Full INT8 cho mô hình thật xuất `.tflite` và `traffic_sign_model_int8.h` (script đã xong).
4. Nhận bo `ESP32-S3-CAM N16R8`, lắp mạch breadboard và chuẩn bị firmware cảnh báo (đã nhận bo, firmware sẵn sàng).
5. Hoàn thiện và nộp Báo cáo Tuần 5 gửi giảng viên hướng dẫn (hạn 24/11/2026).

## I. Sơ đồ phụ thuộc đầu việc Tuần 5

```mermaid
flowchart TD
    subgraph PHASE1["Giai đoạn 1: Dữ liệu thật & nhận phần cứng (18/11 - 20/11)"]
        K1["[K1] Khang: Remap & Split 12 lớp dataset thật >= 1.000 ảnh (XONG - PR #5)"]
        K2["[K2] Khang: Sinh ảnh Albumentations 4 kịch bản thời tiết (XONG - PR #5)"]
        D3["[D3] Duy: Nhận ESP32-S3-CAM N16R8, lắp breadboard (ĐÃ NHẬN BO)"]
        H4["[H4] Hôn: Ghép driver ngoại vi vào firmware chính (XONG)"]
    end

    subgraph PHASE2["Giai đoạn 2: Huấn luyện GPU & lượng tử hóa (20/11 - 23/11)"]
        T3["[T3] Trung: Huấn luyện 3 baseline trên GPU Colab (ĐANG CHẠY)"]
        T4["[T4] Trung: Đo mAP thật, chốt ngưỡng & Export ONNX/SavedModel"]
        S3["[S3] Sơn: Script PTQ INT8 model thật, kiểm tra ops ESP-NN (XONG - PR #7)"]
        S4["[S4] Sơn: Đánh giá suy giảm mAP <= 3% & xuất traffic_sign_model_int8.h"]
    end

    subgraph PHASE3["Giai đoạn 3: Thực nghiệm phần cứng (23/11 - 24/11)"]
        D4["[D4] Duy (+ Hôn): Nạp model thật lên ESP32-S3, đo FPS, độ trễ, RAM, mA"]
    end

    subgraph PHASE4["Giai đoạn 4: Kiểm tra & báo cáo (24/11)"]
        H5["[H5] Hôn: Kiểm tra chéo AI vs Nhúng, review PR (XONG)"]
        H6["[H6] Cả nhóm: Hoàn thiện & nộp Báo cáo Tuần 5"]
    end

    K1 -->|Train/val/test thật| T3
    K2 -->|Ảnh thời tiết| T3
    K1 -.->|100-200 ảnh hiệu chuẩn| S3
    D3 -->|Mạch breadboard| D4
    H4 -->|Driver ngoại vi| D4
    T3 --> T4
    T4 -->|ONNX / SavedModel| S3
    S3 --> S4
    S4 -->|Header .h INT8| D4
    D4 -->|Số liệu đo thật| H5
    T4 -->|Bảng mAP & biểu đồ| H5
    H5 --> H6
```

## II. Ma trận phụ thuộc và tiến độ thực tế (24/11/2026)

| Thành viên | MSSV | Đầu việc làm trước (18/11 - 20/11) | Đầu việc phụ thuộc | Đầu ra cho bước sau | Trạng thái (24/11/2026) |
| :--- | :---: | :--- | :--- | :--- | :---: |
| Trần Hoàng Hôn (Trưởng nhóm, ngoại vi) | `26410046` | `[H4]`: ghép driver ngoại vi (`peripherals_test`) vào firmware chính | `[H5]`: chờ số liệu từ `[D4]`, `[T4]`; `[H6]`: tổng hợp báo cáo | `[H4]` cung cấp phần ngoại vi cho firmware của Duy; `[H5]-[H6]` kiểm tra và nộp báo cáo | `[H4][H5]` xong (PR #5, #7, #8); `[H6]` đã lập `Báo cáo Tuần 5 CE340.docx` |
| Nguyễn Duy Khang (Dữ liệu và tăng cường ảnh) | `26410055` | `[K1]`: chạy `remap_and_split.py`; `[K2]`: chạy `augment_weather.py` | Không phụ thuộc (đã có `classes.yaml` và dữ liệu thô trên Drive) | Cung cấp dataset thật cho phần huấn luyện và ảnh hiệu chuẩn cho bước nén INT8 | Hoàn thành (đã merge PR #5) |
| Phạm Thành Trung (Huấn luyện và benchmark) | `26410141` | Chuẩn bị notebook Colab, script huấn luyện và kết nối Drive | `[T3]`, `[T4]`: chờ bộ dữ liệu từ `[K1]` và `[K2]` | Cung cấp trọng số thật (`best.pt`, `SavedModel`, `ONNX`) cho bước nén TinyML | Đang huấn luyện GPU `[T3][T4]` |
| Hoàng Cao Sơn (Tối ưu hóa TinyML) | `25730061` | Chuẩn bị script PTQ INT8 và môi trường `tensorflow`, `tfmot`, `onnx2tf` | `[S3]`, `[S4]`: chờ trọng số thật từ `[T4]` và ảnh hiệu chuẩn từ `[K1]` | Cung cấp `.tflite` INT8 và `traffic_sign_model_int8.h` cho firmware | `[S3]` xong script (PR #7); `[S4]` chờ weights thật |
| Vũ Văn Duy (Nhúng và thực nghiệm) | `26410031` | `[D3]`: nhận bo `ESP32-S3-CAM N16R8`, lắp mạch breadboard, kiểm tra camera và OLED | `[D4]`: chờ `traffic_sign_model_int8.h` từ `[S4]` và phần ngoại vi `[H4]` | Cung cấp số liệu thực nghiệm phần cứng cho báo cáo tiến độ | `[D3]` đã nhận bo; firmware `[D4]` sẵn sàng |

## III. Kế hoạch chi tiết từng thành viên

### 1. Trần Hoàng Hôn (`26410046`) - Trưởng nhóm, kiểm tra tích hợp và ngoại vi

| Mã CV và hạn | Công việc | Trạng thái | Sản phẩm bàn giao | Tiêu chí kiểm tra |
| :--- | :--- | :---: | :--- | :--- |
| `[H4]` (18/11 - 20/11) | Tích hợp driver ngoại vi (`peripherals_test`) vào firmware chính | Hoàn thành | `05_firmware_esp32s3/mock_inference_test/src/board_pins.h` và khung 2 task FreeRTOS (tách task camera/suy luận và task OLED/Buzzer). | Build sạch trên PlatformIO; cập nhật OLED và kêu còi PWM đúng nhịp; nút Mute hoạt động. |
| `[H5]` (22/11 - 23/11) | Kiểm tra tích hợp, đối chiếu chéo AI vs Nhúng và review PR | Hoàn thành | Đã review và hợp nhất PR #5 (`[K1][K2]`), PR #7 (`[S3]`), PR #8 (`[D2][D4]`). | Mã nguồn trên `main` chạy được, không lỗi build; số liệu giữa các nhóm khớp nhau. |
| `[H6]` (23/11 - 24/11) | Hoàn thiện và nộp Báo cáo Tuần 5 | Hoàn thành tài liệu | [06_reports_slides/Báo cáo Tuần 5 CE340.docx](./06_reports_slides/Báo%20cáo%20Tuần%205%20CE340.docx). | Đúng mẫu Khoa KTMT, đủ 4 mục và có ảnh lưới kiểm chứng augmentation. |

### 2. Nguyễn Duy Khang (`26410055`) - Dữ liệu và tăng cường ảnh

| Mã CV và hạn | Công việc | Trạng thái | Sản phẩm bàn giao | Tiêu chí kiểm tra |
| :--- | :--- | :---: | :--- | :--- |
| `[K1]` (18/11 - 20/11) | Ánh xạ nhãn 12 lớp QCVN 41:2019 và chia tập 70/20/10 | Hoàn thành (PR #5) | `01_dataset/remap_and_split.py`, `01_dataset/dataset_summary.md`, `01_dataset/tests/test_remap_and_split.py`. | Tập hợp lệ >= 1.000 ảnh, đủ 12 lớp (mỗi lớp tối thiểu 40 ảnh), không rò rỉ nhóm ảnh giữa các split, `data.yaml` đúng định dạng. |
| `[K2]` (19/11 - 21/11) | Đóng gói script `Albumentations` 4 kịch bản thời tiết và ảnh mẫu | Hoàn thành (PR #5) | `02_augmentation/augment_weather.py`, 20 ảnh mẫu tại `02_augmentation/preview_samples/`, `02_augmentation/tests/test_augment_weather.py`. | Rõ 4 hiệu ứng (mưa, mờ chuyển động, che khuất, thiếu sáng); bounding box hợp lệ không tràn biên ảnh. |

### 3. Phạm Thành Trung (`26410141`) - Huấn luyện và benchmark

| Mã CV và hạn | Công việc | Trạng thái | Sản phẩm bàn giao | Tiêu chí kiểm tra |
| :--- | :--- | :---: | :--- | :--- |
| `[T3]` (20/11 - 22/11) | Huấn luyện 3 kiến trúc (`YOLOv8n`, `YOLOv5u nano`, `MobileNetV2-SSD`) | Đang chạy GPU | Checkpoint `best.pt`, `mobilenetv2_ssd.keras` trên Drive; log `loss_curves.png`, `train_log.csv`. | Huấn luyện hội tụ (>= 50 epoch YOLO, >= 30 epoch MobileNet), hỗ trợ `--imgsz 160` và `192`. |
| `[T4]` (21/11 - 22/11) | Đo mAP benchmark, chốt ngưỡng và xuất mô hình trung gian | Chuẩn bị export | `03_models_benchmark/week6_detection/benchmark_real_summary.csv`, `confusion_matrix_real.png`, file `yolov8n.onnx`, `yolov5u.onnx`, `mobilenetv2_savedmodel/`. | Đạt mAP@0.5 >= 75% trên validation; export cố định `batch = 1` cho nhánh TinyML. |

### 4. Hoàng Cao Sơn (`25730061`) - Tối ưu hóa TinyML

| Mã CV và hạn | Công việc | Trạng thái | Sản phẩm bàn giao | Tiêu chí kiểm tra |
| :--- | :--- | :---: | :--- | :--- |
| `[S3]` (21/11 - 23/11) | Hoàn thiện script PTQ Full INT8 cho mô hình thật | Hoàn thành script (PR #7) | `04_tinyml_optimization/quantize_real_model.py` hỗ trợ cả `--branch tf` và `--branch onnx` (NCHW, trích xuất scale và zero-point). | Full INT8 (weights, activations, input, output đều `int8`), nén >= 70% so với FP32, 100% toán tử thuộc tập hỗ trợ TFLM / ESP-NN. |
| `[S4]` (22/11 - 23/11) | Đo sai số lượng tử hóa và xuất header C-array | Chờ weights thật | `04_tinyml_optimization/quantization_tradeoff_report.md`, `04_tinyml_optimization/traffic_sign_model_int8.h` (`alignas(16)`) và metadata `.json`. | Suy giảm mAP <= 3.0% so với FP32; mảng `const unsigned char` căn chỉnh 16 bytes, kèm `traffic_sign_model_int8_len`. |

### 5. Vũ Văn Duy (`26410031`) - Phần cứng và thực nghiệm

| Mã CV và hạn | Công việc | Trạng thái | Sản phẩm bàn giao | Tiêu chí kiểm tra |
| :--- | :--- | :---: | :--- | :--- |
| `[D3]` (18/11 - 26/11) | Nhận bo `ESP32-S3-CAM N16R8`, lắp breadboard 830 lỗ và kiểm tra linh kiện | Đã nhận bo, chờ nạp thử | Mạch breadboard có tụ lọc nguồn 220uF - 470uF, đi dây né `GPIO 33-37`; tài liệu `05_firmware_esp32s3/bom_and_hardware_specs.md`; log Serial (`CSV,hw`, `CSV,sensor`, `CSV,i2c`). | Nhận đúng Flash 16 MB, PSRAM 8 MB, camera chụp không sọc nhiễu, quét I2C thấy OLED `0x3C`. |
| `[D4]` (25/11 - 01/12) | Nạp mô hình INT8 thật và đo hiệu năng phần cứng | Firmware sẵn sàng, chờ `[S4]` và `[D3]` | Firmware demo `05_firmware_esp32s3/traffic_sign_alert/` (hỗ trợ cả classifier và SSD, bộ test giải mã 16/16 pass), firmware đo `mock_inference_test/`, bảng số liệu từ `tools/bench_report.py` và video demo ngắn. | Đạt >= 5 - 10 FPS (ROI), độ trễ 1 khung < 150 ms, ghi nhận đủ RAM, Flash và dòng điện (mA); model đầu vào phải có `batch = 1`. |

## IV. Lịch trình thực hiện trong Tuần 5

| Ngày | Công việc chính |
| :--- | :--- |
| Thứ Tư (18/11) | `[K1]` Bắt đầu script remap dataset; `[D3]` nhận bo ESP32-S3-CAM và kiểm tra nạp code |
| Thứ Năm (19/11) | `[K1]` Chia tập 70/20/10; `[K2]` viết script augment thời tiết; `[D3]` lắp mạch breadboard |
| Thứ Sáu (20/11) | `[K1][K2]` Hợp nhất PR #5; `[T3]` chạy train baseline trên Colab; `[H4]` ghép code ngoại vi |
| Thứ Bảy (21/11) | `[T3]` Tiếp tục train model; `[S3]` tạo PR #7 script PTQ INT8; `[D3]` cập nhật tài liệu BOM |
| Chủ Nhật (22/11) | `[H5]` Review và sửa lỗi PR #7 (layout NCHW, scale/zero-point); `[T4]` kiểm tra checkpoint |
| Thứ Hai (23/11) | `[S3]` Chốt script lượng tử hóa; `[D4]` chuẩn bị testbench phần cứng; `[H5]` họp đồng bộ nhóm |
| Thứ Ba (24/11) | `[H6]` Tổng hợp số liệu, hoàn thiện và nộp Báo cáo Tuần 5 cho ThS. Phan Đình Duy |

## V. Danh mục kiểm tra nghiệm thu Tuần 5

- [x] **1. Dữ liệu thật (`[K1]`, `[K2]` - PR #5 đã hợp nhất):**
  - [x] Dataset thật >= 1.000 ảnh gán nhãn YOLO theo 12 lớp QCVN 41:2019.
  - [x] Chia 70/20/10 không rò rỉ nhóm ảnh (`remap_and_split.py`).
  - [x] Script `augment_weather.py` sinh đủ 4 kịch bản thời tiết và 20 ảnh kiểm chứng tại `02_augmentation/preview_samples/`.
  - [x] Có báo cáo `01_dataset/dataset_summary.md` và bộ unit test tự động.
- [ ] **2. Huấn luyện và benchmark (`[T3]`, `[T4]` - đang thực hiện):**
  - [ ] Hoàn tất huấn luyện 3 mô hình baseline: `YOLOv8n`, `YOLOv5u nano`, `MobileNetV2-SSD`.
  - [ ] Đạt mAP@0.5 >= 75% trên tập validation.
  - [ ] Xuất `benchmark_real_summary.csv`, `confusion_matrix_real.png` và các file ONNX / SavedModel.
- [ ] **3. Tối ưu hóa TinyML (`[S3]`, `[S4]` - script sẵn sàng, chờ model thật):**
  - [x] Script Full INT8 hoàn chỉnh (`quantize_real_model.py`, PR #7), hỗ trợ TF và ONNX, xuất scale/zero-point.
  - [ ] Giảm kích thước >= 70% so với FP32 trên mô hình thật và suy giảm mAP <= 3.0%.
  - [ ] Xuất `04_tinyml_optimization/traffic_sign_model_int8.h` (`alignas(16)`) tương thích firmware.
- [ ] **4. Phần cứng và firmware (`[D3]`, `[D4]` - đã nhận bo, chờ nạp thử và model thật):**
  - [ ] Lắp mạch trên breadboard 830 lỗ với tụ lọc nguồn 220uF - 470uF, né `GPIO 33-37`.
  - [ ] Nạp thử `mock_inference_test` và `traffic_sign_alert`, lưu log `CSV,hw`, `CSV,sensor`, `CSV,i2c`.
  - [x] Cả hai firmware build sạch, sẵn sàng nạp mô hình thật.
  - [ ] Đo thực tế FPS >= 5 - 10, độ trễ 1 khung < 150 ms, RAM/PSRAM, dòng điện (mA) và quay video ngắn.
- [x] **5. Quản trị và báo cáo (`[H4]`, `[H5]`, `[H6]`):**
  - [x] Hợp nhất PR #5, PR #7, PR #8 vào `main`.
  - [x] Ghép driver ngoại vi `[H4]` vào firmware.
  - [x] Lập xong `06_reports_slides/Báo cáo Tuần 5 CE340.docx` đúng mẫu Khoa KTMT.

## VI. Chuyển giao sang Tuần 6 và phương án dự phòng

```mermaid
flowchart LR
    W5["Cuối Tuần 5 (24/11)<br>- Xong dataset thật & ảnh thời tiết<br>- Xong script PTQ INT8 & firmware demo<br>- Đã nhận bo ESP32-S3-CAM<br>- Lập xong Báo cáo Tuần 5"]
    W5 --> W6["Trọng tâm Tuần 6 (25/11 - 01/12)<br>- [D5] Kiểm tra phần cứng thật<br>- [S6] Khảo sát Structured Pruning 20-40% & Pareto<br>- [T5][S5][D6] Chốt weights thật, nén INT8 & đo soak 30 phút<br>- [H8] Nộp Báo cáo Tuần 6"]
```

Phương án dự phòng kỹ thuật:
1. Nếu Google Colab bị ngắt kết nối hoặc hết quota: chuẩn bị thêm tài khoản Colab dự phòng và lưu checkpoint sau mỗi 5 epoch lên Google Drive để chạy tiếp.
2. Nếu mô hình YOLO INT8 phát sinh toán tử không hỗ trợ trên `tflite-micro`: chuyển sang `MobileNetV2-SSD` (dùng toán tử chuẩn `ESP-NN`) hoặc bộ phân loại trên vùng ROI giải mã bằng C++.
3. Nếu cổng USB máy tính không đủ dòng khi bật camera và còi: dùng adapter nguồn 5V/2A rời qua mạch nguồn breadboard MB102.
