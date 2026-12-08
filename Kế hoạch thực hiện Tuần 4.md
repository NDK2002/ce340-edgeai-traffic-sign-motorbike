# Kế hoạch thực hiện Đồ án Tuần 4 (11/11 - 17/11/2026)

Môn: **Trí tuệ nhân tạo cho Hệ thống nhúng (CE340.G12.LT.TTNT)** - **Nhóm 007**  
Trạng thái: **Đã nghiệm thu (19/11/2026)** - Toàn bộ sản phẩm Tuần 4 đã được cập nhật vào nhánh `main` (các commit `e56c65a`, `0dc8d64`, `fa06698`, `ee20191`, `aa1679e`).

Tài liệu liên quan: [Đề cương chi tiết Đồ án CE340.md](./Đề%20cương%20chi%20tiết%20Đồ%20án%20CE340.md) | [Khảo sát đề tài và phương án thiết kế CE340.md](./Khảo%20sát%20đề%20tài%20và%20phương%20án%20thiết%20kế%20CE340.md) | [Kế hoạch thực hiện Đồ án CE340 Nhóm 007.xlsx](./Kế%20hoạch%20thực%20hiện%20Đồ%20án%20CE340%20Nhóm%20007.xlsx) | [README.md](./README.md)

Phạm vi Tuần 4 là dựng khung làm việc song song cho 5 thành viên theo phân công cập nhật (Vũ Văn Duy phụ trách Nhúng và Thực nghiệm, Hoàng Cao Sơn phụ trách Tối ưu hóa TinyML). Kho GitHub chỉ lưu mã nguồn, `classes.yaml`, `requirements.txt`, tài liệu, ảnh mẫu nhỏ và file `.tflite`/`.h` gọn; bộ ảnh dữ liệu (`images/`, `raw/`) và trọng số lớn (`.pt`, `.onnx`) được loại trừ trong `.gitignore` và lưu trên Google Drive / Roboflow.

## I. Sơ đồ phụ thuộc đầu việc

```mermaid
flowchart LR
    subgraph PARALLEL["Làm trước (12/11 - 14/11)"]
        H1["[H1] Hôn: Repo + .gitignore + classes.yaml + dữ liệu mẫu (XONG)"]
        D1["[D1] Duy: Chốt bo ESP32-S3 N16R8 + Pinout + BOM (XONG)"]
        T1["[T1] Trung: Dựng khung Train + cấu hình Edge (XONG)"]
        S1["[S1] Sơn: Dựng 2 nhánh Toolchain Pruning + INT8 (XONG)"]
    end

    subgraph BLOCKED["Chờ quy ước / pinout / dữ liệu mẫu (13/11 - 16/11)"]
        K1["[K1] Khang: Script lọc & ánh xạ 12 lớp từ dataset công khai (ĐANG LÀM)"]
        H2["[H2] Hôn: Sơ đồ mạch + Driver OLED/Buzzer/LED + Wokwi (XONG)"]
        K2["[K2] Khang: Script Albumentations mưa/mờ/che khuất (ĐANG LÀM)"]
        T2["[T2] Trung: Chạy thử Train mẫu + Export ONNX/SavedModel (XONG)"]
        S2["[S2] Sơn: Chạy thử Pruning/INT8 & xuất thử .h (XONG)"]
        D2["[D2] Duy: Biên dịch Firmware đo + kiểm tra PSRAM/Tensor Arena (XONG)"]
    end

    subgraph SYNC["Tổng kết Tuần 4 (17/11 - 19/11)"]
        H3["[H3] Hôn (+ cả nhóm): Kiểm tra chéo, merge PR #2, #3 & cập nhật tiến độ (XONG)"]
    end

    H1 -->|classes.yaml & .gitignore| K1
    H1 --> H2
    H1 --> K2
    H1 --> T2
    H1 -.->|Mock .tflite/.h| S2
    H1 -.->|Mock .tflite/.h| D2
    H1 -.->|requirements.txt| T1
    H1 -.->|requirements.txt| S1
    D1 -->|Pinout & bo cụ thể| H2
    D1 -.->|Giới hạn PSRAM/Ops| S1
    D1 --> D2
    K1 -.->|20-30 ảnh mẫu| K2
    T1 --> T2
    S1 --> S2
    T2 -.->|Model mẫu| S2
    S2 -.->|C-array thử nghiệm| D2
    H2 --> H3
    K1 --> H3
    K2 --> H3
    T2 --> H3
    S2 --> H3
    D2 --> H3
```

## II. Ma trận phụ thuộc giữa 5 thành viên

| Thành viên | MSSV | Đầu việc làm trước | Đầu việc phụ thuộc thành viên khác | Đầu ra cung cấp cho bước sau | Trạng thái Tuần 4 |
| :--- | :---: | :--- | :--- | :--- | :---: |
| Trần Hoàng Hôn (Trưởng nhóm, ngoại vi) | `26410046` | `[H1]` | `[H2]` (cần `[H1]` và pinout từ `[D1]`); `[H3]` (kiểm tra cuối tuần 17/11 - 19/11) | `[H1]` cung cấp `.gitignore`, `classes.yaml` và bộ dữ liệu mẫu cho cả nhóm; `[H3]` kiểm tra và hợp nhất mã nguồn | Hoàn thành |
| Nguyễn Duy Khang (Dữ liệu và tăng cường ảnh) | `26410055` | Tải sẵn dataset Zalo AI / Roboflow về Drive | `[K1]` (cần `classes.yaml` từ `[H1]` để chốt `class_id` `0..11`); `[K2]` (cần ảnh mẫu từ `[K1]`) | `[K1]` và `[K2]` cung cấp dữ liệu thật và ảnh thời tiết cho phần huấn luyện và hiệu chuẩn INT8 ở Tuần 5 | Đang triển khai (chuyển tiếp Tuần 5) |
| Phạm Thành Trung (Huấn luyện và benchmark) | `26410141` | `[T1]` (đồng bộ phiên bản thư viện với `[H1]`/`[S1]`) | `[T2]` (cần `[T1]` và bộ ảnh mẫu từ `[H1]`) | `[T2]` cung cấp 2 định dạng mô hình trung gian (`SavedModel`/`Keras` và `ONNX`) cho `[S2]` | Hoàn thành |
| Hoàng Cao Sơn (Tối ưu hóa TinyML) | `25730061` | `[S1]` (đối chiếu giới hạn bộ nhớ với `[D1]`) | `[S2]` (cần `[S1]`, mô hình mẫu từ `[H1]`/`[T2]` và giới hạn bộ nhớ từ `[D1]`) | `[S2]` cung cấp `.tflite` INT8 và mảng C-array `.h` để Duy kiểm tra nạp trên ESP32-S3 | Hoàn thành |
| Vũ Văn Duy (Nhúng và thực nghiệm) | `26410031` | `[D1]` | `[D2]` (cần `[D1]` và file `.tflite`/`.h` mẫu từ `[H1]`/`[S2]`) | `[D1]` cung cấp mã bo và sơ đồ chân (né `GPIO 33-37` PSRAM) cho `[H2]` và giới hạn bộ nhớ cho `[S1]`/`[S2]` | Hoàn thành |

## III. Tiến độ chi tiết từng thành viên

### 1. Trần Hoàng Hôn (`26410046`) - Trưởng nhóm, kiểm tra tích hợp và ngoại vi

| Mã CV và hạn | Công việc | Trạng thái | Sản phẩm bàn giao |
| :--- | :--- | :---: | :--- |
| `[H1]` (12/11 - 13/11) | Tạo cấu trúc 6 thư mục, cập nhật `.gitignore`, chốt `classes.yaml` (12 lớp) và dữ liệu mẫu | Hoàn thành (`e56c65a`) | 6 thư mục `01_dataset/` đến `06_reports_slides/`; [01_dataset/classes.yaml](./01_dataset/classes.yaml) (12 lớp QCVN 41:2019); [.gitignore](./.gitignore); bộ mẫu `01_dataset/mock_assets/` (5 ảnh, nhãn YOLO và model mock). |
| `[H2]` (13/11 - 15/11) | Vẽ sơ đồ đấu nối và viết driver ngoại vi ghi-đông (`OLED`, `Buzzer`, `LED`) | Hoàn thành (`aa1679e`) | [05_firmware_esp32s3/images/wiring_diagram.svg](./05_firmware_esp32s3/images/wiring_diagram.svg); dự án [05_firmware_esp32s3/peripherals_test/](./05_firmware_esp32s3/peripherals_test/) gồm driver `SH1106 1.3" I2C` (SDA 41, SCL 42), còi `Buzzer PWM LEDC` (GPIO 14), LED đỏ (GPIO 21), nút Mute (GPIO 47) và cấu hình mô phỏng Wokwi (`diagram.json`). |
| `[H3]` (16/11 - 17/11) | Họp tổng kết Tuần 4, kiểm tra chéo, review PR và cập nhật tiến độ | Hoàn thành (19/11/2026) | Sửa lỗi lệch alias mảng C-array giữa phần TinyML và Firmware; thêm cấu hình chuẩn hóa đầu vào `[-1, 1]` và `[0, 1]`; hợp nhất PR #2 và PR #3 vào `main`; bổ sung tài liệu [06_reports_slides/tinh_huong_thuc_te_va_tieu_chi_danh_gia.md](./06_reports_slides/tinh_huong_thuc_te_va_tieu_chi_danh_gia.md). |

### 2. Nguyễn Duy Khang (`26410055`) - Dữ liệu và tăng cường ảnh

| Mã CV và hạn | Công việc | Trạng thái | Sản phẩm và ghi chú |
| :--- | :--- | :---: | :--- |
| `[K1]` (12/11 - 15/11) | Thu thập và xây dựng script chuẩn hóa 12 lớp biển báo Việt Nam từ dữ liệu công khai | Đang triển khai (chuyển Tuần 5) | Đã tập hợp nguồn Zalo AI, Roboflow trên Google Drive và đối chiếu mã QCVN 41:2019 (`P.123a/b`, `P.104`). Kế hoạch Tuần 5: hoàn thiện `01_dataset/remap_and_split.py` và `01_dataset/dataset_summary.md` cho tập thật >= 1.000 ảnh. |
| `[K2]` (13/11 - 16/11) | Xây dựng script `Albumentations` giả lập 4 điều kiện thời tiết | Đang triển khai (chuyển Tuần 5) | Đã chốt 4 nhóm biến đổi: mưa (`RandomRain`), mờ chuyển động (`MotionBlur`), che khuất (`CoarseDropout`), thiếu sáng (`RandomBrightnessContrast`). Kế hoạch Tuần 5: đóng gói `02_augmentation/augment_weather.py` và xuất 20 ảnh kiểm chứng tại `02_augmentation/preview_samples/`. |

### 3. Phạm Thành Trung (`26410141`) - Huấn luyện và benchmark

| Mã CV và hạn | Công việc | Trạng thái | Sản phẩm bàn giao |
| :--- | :--- | :---: | :--- |
| `[T1]` (12/11 - 14/11) | Dựng khung huấn luyện 3 kiến trúc (`YOLOv8n`, `YOLOv5u nano`, `MobileNetV2-SSD`) với kích thước ảnh phù hợp Edge | Hoàn thành (`0dc8d64`) | [03_models_benchmark/detection/train_baseline.py](./03_models_benchmark/detection/train_baseline.py); [03_models_benchmark/detection/mobilenetv2_ssd.py](./03_models_benchmark/detection/mobilenetv2_ssd.py) (tự tạo anchor, đọc nhãn YOLO, xuất `.keras` và SavedModel với `TF_USE_LEGACY_KERAS=1`); hỗ trợ `--imgsz 160/192/320`. |
| `[T2]` (14/11 - 16/11) | Chạy thử pipeline huấn luyện mẫu, script đánh giá và kiểm tra export | Hoàn thành (`0dc8d64`) | [03_models_benchmark/detection/evaluate_benchmark.py](./03_models_benchmark/detection/evaluate_benchmark.py) (đo macro P/R/F1, mAP@0.5, mAP@0.5:0.95, ma trận nhầm lẫn); export thử ONNX YOLOv8n (`12.63 MB`), YOLOv5u (`10.62 MB`) và SavedModel/Keras cho MobileNetV2-SSD; báo cáo [06_reports_slides/week4_ai_smoke_report.md](./06_reports_slides/week4_ai_smoke_report.md). |

### 4. Hoàng Cao Sơn (`25730061`) - Tối ưu hóa TinyML

| Mã CV và hạn | Công việc | Trạng thái | Sản phẩm bàn giao |
| :--- | :--- | :---: | :--- |
| `[S1]` (12/11 - 14/11) | Thiết lập 2 luồng công cụ nén TinyML tương thích `tflite-micro` trên ESP32-S3 | Hoàn thành (PR #3, `84e85b3`) | [04_tinyml_optimization/tinyml_toolchain_notes.md](./04_tinyml_optimization/tinyml_toolchain_notes.md): ngân sách bộ nhớ ESP32-S3 N16R8 (Flash 16 MB, PSRAM 8 MB, arena 1 - 4 MB), tách nhánh Keras (`tfmot`, scale `[-1, 1]`) và PyTorch (`onnx2tf`, scale `[0, 1]`), danh mục toán tử TFLM / ESP-NN. |
| `[S2]` (14/11 - 16/11) | Chạy thử Pruning + Full Integer INT8 trên mô hình mẫu và xuất C-array `.h` | Hoàn thành (PR #3, `0605b88`/`ee20191`) | [04_tinyml_optimization/quantize_int8_mock.py](./04_tinyml_optimization/quantize_int8_mock.py) giảm kích thước > 70% so với FP32; xuất [04_tinyml_optimization/mock_model_int8.h](./04_tinyml_optimization/mock_model_int8.h) (`alignas(16)`, 5.944 bytes, có alias `g_mock_model_int8`). |

### 5. Vũ Văn Duy (`26410031`) - Phần cứng và thực nghiệm

| Mã CV và hạn | Công việc | Trạng thái | Sản phẩm bàn giao |
| :--- | :--- | :---: | :--- |
| `[D1]` (12/11 - 13/11) | Chốt bo `ESP32-S3-CAM N16R8`, sơ đồ chân và danh mục linh kiện (BOM) | Hoàn thành (PR #2, `845f0fc`) | [05_firmware_esp32s3/bom_and_hardware_specs.md](./05_firmware_esp32s3/bom_and_hardware_specs.md): chốt bo N16R8 (camera OV2640 góc 66 độ), né `GPIO 33-37` của Octal PSRAM, BOM tinh gọn cho breadboard (~0,8 - 1,3 triệu VND) và 4 bản vẽ SVG. |
| `[D2]` (14/11 - 16/11) | Cài đặt PlatformIO và dựng firmware đo Tensor Arena, camera và độ trễ | Hoàn thành (PR #2, `fa06698`) | [05_firmware_esp32s3/mock_inference_test/](./05_firmware_esp32s3/mock_inference_test/): so sánh `Invoke()` trên SRAM và PSRAM, đo tốc độ chụp camera (QVGA/VGA RGB565), 4 pipeline ROI A/B/C/C2, hỗ trợ động 2 dải chuẩn hóa `NORM_0_TO_1` và `NORM_MINUS1_TO_1`, chạy soak test và ghi `/sdcard/bench.csv`. |

## IV. Danh mục kiểm tra nghiệm thu Tuần 4

- [x] Cấu trúc kho mã nguồn và danh mục lớp (`[H1]`, `[H2]`): đủ 6 thư mục, `.gitignore` chặn ảnh/weights lớn, `01_dataset/classes.yaml` cố định 12 lớp QCVN 41:2019, có sơ đồ dây SVG và dự án test ngoại vi `peripherals_test` kèm Wokwi.
- [ ] Dữ liệu thật và tăng cường thời tiết (`[K1]`, `[K2]`): chuyển sang Tuần 5 để hoàn thiện `remap_and_split.py` và `augment_weather.py` trên tập >= 1.000 ảnh.
- [x] Khung huấn luyện và đánh giá mẫu (`[T1]`, `[T2]`): chạy smoke test thành công, xuất được ONNX và SavedModel/Keras cho 3 kiến trúc.
- [x] Khung nén TinyML mẫu (`[S1]`, `[S2]`): chạy được Full INT8 giảm >= 70% và xuất `mock_model_int8.h` (`alignas(16)`).
- [x] BOM phần cứng và firmware đo (`[D1]`, `[D2]`): chốt bo ESP32-S3-CAM N16R8, né `GPIO 33-37`, firmware biên dịch sạch với đo SRAM/PSRAM, pipeline ROI và ghi microSD.
- [x] Tổng kết tuần (`[H3]`): kiểm tra chéo, sửa lỗi tích hợp và hợp nhất PR #2, PR #3 vào `main`.

## V. Quyết định kỹ thuật chuyển sang Tuần 5

```mermaid
flowchart TD
    W4["Cuối Tuần 4 (19/11)<br>- Khung mã nguồn 6 thư mục hoàn tất<br>- Smoke test 3 baseline, PTQ INT8 mẫu OK<br>- Firmware đo & driver ngoại vi OK"]
    W4 --> CHOT["Quyết định kỹ thuật đã thống nhất:<br>1. Kiến trúc 2 nhánh (P1): GPU đánh giá Detection mAP vs ESP32-S3 phân loại vùng ROI<br>2. Lắp mạch gọn trên breadboard, cảnh báo bằng OLED + LED + còi passive<br>3. Firmware hỗ trợ cả 2 dải chuẩn hóa [-1, 1] và [0, 1]"]
    CHOT --> W5["Trọng tâm Tuần 5 (18/11 - 24/11):<br>- [K1][K2] Tạo dataset thật >= 1.000 ảnh & ảnh thời tiết<br>- [T3][T4] Huấn luyện 3 baseline thật<br>- [S3][S4] Lượng tử hóa INT8 mô hình thật<br>- [D3][D4] Nhận bo thật & chuẩn bị firmware cảnh báo<br>- [H4-H6] Nộp Báo cáo Tuần 5"]
```

1. **Kiến trúc hai nhánh (phương án P1):** trên GPU tiếp tục đánh giá bài toán phát hiện đối tượng (`YOLOv8n`, `YOLOv5u nano`, `MobileNetV2-SSD`) bằng `mAP@0.5` và `mAP@0.5:0.95`; trên ESP32-S3 ưu tiên phương án phân loại trên vùng ROI (hoặc SSD gọn giải mã ngoài bằng C++) để giữ tốc độ thực tế khoảng 5 FPS trở lên.
2. **Phần cứng tinh gọn:** bỏ motor rung tay lái và vỏ đúc kín nước để tập trung vào nhận diện và đo đạc trên bo thật; dựng mạch trên breadboard với OLED 1.3", LED đỏ, còi Buzzer passive và nút Mute.
3. **Thống nhất giao tiếp giữa các nhóm:** cố định 12 lớp theo `classes.yaml`, hỗ trợ đồng thời hai dải chuẩn hóa `[-1, 1]` và `[0, 1]` trong firmware và giữ alias `g_mock_model_int8` trong file header `.h`.
