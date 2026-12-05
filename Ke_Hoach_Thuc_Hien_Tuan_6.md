# Kế hoạch thực hiện Đồ án Tuần 6 (25/11 - 01/12/2026)

Môn: **Trí tuệ nhân tạo cho Hệ thống nhúng (CE340.G12.LT.TTNT)** - **Nhóm 007**  
Trạng thái (cập nhật 01/12/2026): Đã hoàn thành và hợp nhất PR #9 (`[D5]` kiểm tra bo thật `ESP32-S3-CAM N16R8`, camera OV3660, OLED `0x3C`, mạch ngoại vi có tụ 470 uF ổn định nguồn, microSD ~1,7 MB/s), PR #10 (`[K1-v2]` mở rộng Dataset v2 đạt **3.295 ảnh / 4.195 biển báo**, kiểm tra 0 lỗi nhãn) và PR #12 (`[S6]` script cắt tỉa cấu trúc, phân tích Pareto và khung báo cáo đánh đổi); đồng thời hoàn thiện [Bao_Cao_Tuan_5_CE340.docx](./06_reports_slides/Bao_Cao_Tuan_5_CE340.docx) và [Bao_Cao_Tuan_6_CE340.docx](./06_reports_slides/Bao_Cao_Tuan_6_CE340.docx). Điểm chậm tiến độ hiện tại là bàn giao weights thật (`batch = 1`) từ nhánh huấn luyện để chạy `[S5]` và `[D6]` (đã mở Issue #11 theo dõi và chuẩn bị phương án chạy Colab dự phòng).

Tài liệu liên quan: [De_Cuong_Chi_Tiet_Do_An_CE340.md](./De_Cuong_Chi_Tiet_Do_An_CE340.md) | [Ke_Hoach_Thuc_Hien_Tuan_5.md](./Ke_Hoach_Thuc_Hien_Tuan_5.md) | [classes.yaml](./01_dataset/classes.yaml) | [tinyml_toolchain_notes.md](./04_tinyml_optimization/tinyml_toolchain_notes.md) | [bom_and_hardware_specs.md](./05_firmware_esp32s3/bom_and_hardware_specs.md) | [giai_thich_phan_viec_duy.md](./05_firmware_esp32s3/giai_thich_phan_viec_duy.md)

Mục tiêu chính Tuần 6:
1. Kiểm tra phần cứng thật: nạp `mock_inference_test` và `traffic_sign_alert` lên kit `ESP32-S3-CAM N16R8`, đo thực tế FPS, độ trễ, SRAM/PSRAM và dòng điện (Duy, Hôn).
2. Tối ưu hóa TinyML: chuẩn bị công cụ Structured Pruning (20% - 40%), Full INT8 Quantization và phân tích Pareto giữa độ chính xác, dung lượng và độ trễ (Sơn, Trung).
3. Đánh giá điều kiện thời tiết phức tạp: chuẩn bị tập kiểm thử độc lập gồm mưa, mờ rung, che khuất và thiếu sáng (Khang, Trung).
4. Hoàn thiện và nộp Báo cáo Tuần 6 (đợt báo cáo tiến độ thứ 2) theo mẫu Khoa KTMT trước 23h59 ngày 01/12/2026 (Hôn điều phối).

## I. Sơ đồ phụ thuộc đầu việc Tuần 6

```mermaid
flowchart TD
    subgraph PHASE1["Giai đoạn 1: Kiểm tra bo thật & weights thật (25/11 - 26/11)"]
        D5["[D5] Duy: Kiểm tra ESP32-S3-CAM thật, camera, OLED I2C 0x3C"]
        T5["[T5] Trung: Xuất checkpoint best.pt / SavedModel / ONNX (batch=1)"]
        K3["[K3] Khang: Chuẩn bị tập test thời tiết phức tạp độc lập"]
    end

    subgraph PHASE2["Giai đoạn 2: Nén TinyML & đo trên bo thật (26/11 - 28/11)"]
        S5["[S5] Sơn: Chạy quantize_real_model.py, xuất traffic_sign_model_int8.h"]
        S6["[S6] Sơn: Khảo sát Structured Pruning 20-40% & phân tích Pareto"]
        D6["[D6] Duy: Nạp traffic_sign_model_int8.h lên bo, chạy soak 30 phút"]
    end

    subgraph PHASE3["Giai đoạn 3: Đối chứng thời tiết & tổng hợp đo đạc (28/11 - 30/11)"]
        T6["[T6] Trung: So sánh FP32 vs INT8 trên tập test thường và tập thời tiết"]
        BR["Duy: Xuất bảng Markdown & biểu đồ bằng bench_report.py từ bench.csv"]
    end

    subgraph PHASE4["Giai đoạn 4: Kiểm tra & nộp Báo cáo Tuần 6 (30/11 - 01/12)"]
        H7["[H7] Hôn: Đối chiếu số liệu AI vs Nhúng, review PR"]
        H8["[H8] Cả nhóm: Hoàn thiện & nộp Báo cáo Tuần 6 cho CBHD"]
    end

    D5 --> D6
    T5 --> S5
    K3 --> T6
    S5 --> S6
    S5 -->|traffic_sign_model_int8.h| D6
    D6 --> BR
    T5 --> T6
    S6 --> H7
    T6 --> H7
    BR --> H7
    H7 --> H8
```

## II. Ma trận phụ thuộc và tiến độ (01/12/2026)

| Thành viên | MSSV | Đầu việc làm trước (25/11 - 26/11) | Đầu việc phụ thuộc | Đầu ra cho bước sau | Trạng thái (01/12/2026) |
| :--- | :---: | :--- | :--- | :--- | :--- |
| Trần Hoàng Hôn (Trưởng nhóm, ngoại vi) | `26410046` | `[H7]`: rà soát testbench phần cứng, chuẩn bị khung báo cáo | `[H7]`: chờ số liệu từ `[D6]`, `[T6]`; `[H8]`: tổng hợp báo cáo tuần | Kiểm tra chất lượng tích hợp và nộp báo cáo đúng hạn | `[H7]` đã review/merge PR #9, #10, #12 và mở Issue #11; `[H8]` đã lập [Bao_Cao_Tuan_6_CE340.docx](./06_reports_slides/Bao_Cao_Tuan_6_CE340.docx) |
| Nguyễn Duy Khang (Dữ liệu và tăng cường ảnh) | `26410055` | `[K3]`: đóng gói `test_weather/` và phân tích ca khó | Không phụ thuộc | Cung cấp tập kiểm thử thời tiết cho nhánh đánh giá mô hình | `[K1-v2]` xong (PR #10): Dataset v2 **3.295 ảnh / 4.195 biển**, 0 lỗi nhãn; `[K3]` đang đóng gói `test_weather/` |
| Phạm Thành Trung (Huấn luyện và benchmark) | `26410141` | `[T5]`: huấn luyện Dataset v2, xuất checkpoint cố định `batch = 1` | `[T6]`: so sánh SSD FP32/INT8 và benchmark YOLOv5u nano 320×320 trên 4 weather set mô phỏng | Bàn giao weights và benchmark để Sơn/Duy kiểm tra tiếp | Đã train 3 baseline thật, fine-tune YOLOv5u nano 320×320 đủ 50 epoch và xuất ONNX batch 1. Validation mAP@0.5 = 0,4906; test clean = 0,3490; weather 320ft = 0,1634–0,2129 (conf 0,319), mục tiêu 0,75 chưa đạt. SSD INT8 giảm 72,78%; clean test mAP FP32/INT8 = 2,2910%/2,2514%. Mã nguồn và minh chứng gọn đang chuẩn bị PR; weights/dataset bàn giao qua Drive. Báo cáo: [week6_ai_real_report.md](./06_reports_slides/week6_ai_real_report.md). |
| Hoàng Cao Sơn (Tối ưu hóa TinyML) | `25730061` | Hoàn thiện script `quantize_real_model.py`, `prune_and_tradeoff.py` và khung báo cáo đánh đổi | `[S5]`: chờ weights thật từ `[T5]`; `[S6]`: chờ số liệu đo thật | Cung cấp `traffic_sign_model_int8.h` cho Duy nạp lên bo thật | `[S6]` đã hợp nhất script Pruning/Pareto và khung báo cáo (PR #12); `[S5]` đang chờ weights thật từ `[T5]` |
| Vũ Văn Duy (Nhúng và thực nghiệm) | `26410031` | `[D5]`: kiểm tra bo `ESP32-S3-CAM N16R8`, camera OV2640/OV3660, quét I2C OLED `0x3C` | `[D6]`: chờ `traffic_sign_model_int8.h` từ `[S5]` | Cung cấp số liệu thực nghiệm (FPS, RAM, mA) cho báo cáo | `[D5]` xong (PR #9): Flash 16 MB, PSRAM 8 MB, OV3660, OLED `0x3C`, mạch tụ 470 uF ổn định, microSD ~1,7 MB/s, ~5,6 FPS với model mẫu ([chi tiết](./05_firmware_esp32s3/mock_inference_test/results/smoke_2026-11-28.md)); `[D6]` chờ model thật |

## III. Kế hoạch chi tiết từng thành viên

### 1. Trần Hoàng Hôn (`26410046`) - Trưởng nhóm, kiểm tra tích hợp và ngoại vi

| Mã CV và hạn | Công việc | Sản phẩm bàn giao | Tiêu chí kiểm tra |
| :--- | :--- | :--- | :--- |
| `[H7]` (25/11 - 30/11) | Rà soát testbench phần cứng, đối chiếu số liệu AI vs Nhúng và review PR | Bảng đối chiếu FPS, độ trễ, mAP, dung lượng, dòng điện; duy trì nhánh `main` ổn định. | Số liệu giữa báo cáo AI và báo cáo nhúng khớp nhau; không lỗi build PlatformIO trên `main`. |
| `[H8]` (29/11 - 01/12) | Hoàn thiện và nộp Báo cáo Tuần 6 gửi giảng viên | `06_reports_slides/Bao_Cao_Tuan_6_CE340.docx` (và bản PDF) nộp trước 23h59 ngày 01/12/2026. | Đúng mẫu Khoa KTMT, dùng số liệu thực nghiệm thật, không ước tính tùy tiện. |

### 2. Nguyễn Duy Khang (`26410055`) - Dữ liệu và tăng cường ảnh

| Mã CV và hạn | Công việc | Sản phẩm bàn giao | Tiêu chí kiểm tra |
| :--- | :--- | :--- | :--- |
| `[K3]` (25/11 - 28/11) | Đóng gói tập kiểm thử thời tiết độc lập và phân tích ca khó | `01_dataset/processed/test_weather/` (4 hiệu ứng mưa, mờ, che khuất, thiếu sáng trên split test) và `01_dataset/weather_test_analysis.md`. | Độc lập hoàn toàn với train/val; nêu rõ các tình huống che khuất và thiếu sáng dễ nhận diện nhầm. |

### 3. Phạm Thành Trung (`26410141`) - Huấn luyện và benchmark

| Mã CV và hạn | Công việc | Sản phẩm bàn giao | Tiêu chí kiểm tra |
| :--- | :--- | :--- | :--- |
| `[T5]` (25/11 - 26/11) | Chốt checkpoint tốt nhất và xuất mô hình trung gian | `best.pt`, `mobilenetv2_ssd.keras`, `mobilenetv2_ssd_savedmodel/`, `yolov8n.onnx` / `yolov5u.onnx` trên Google Drive. | Đạt mAP@0.5 >= 75% trên validation; export cố định `batch = 1` để TFLite Micro không lỗi `RESHAPE`. |
| `[T6]` (27/11 - 29/11) | So sánh FP32 vs INT8 trên tập test thường và tập thời tiết | `03_models_benchmark/benchmark_comparison_report.csv`, `confusion_matrix_clean.png` và `confusion_matrix_weather.png`. | Ghi rõ mức suy giảm mAP khi gặp thời tiết xấu và sau lượng tử hóa INT8. |

### 4. Hoàng Cao Sơn (`25730061`) - Tối ưu hóa TinyML

| Mã CV và hạn | Công việc | Sản phẩm bàn giao | Tiêu chí kiểm tra |
| :--- | :--- | :--- | :--- |
| `[S5]` (26/11 - 27/11) | Chạy `quantize_real_model.py` trên weights thật và xuất C-array | `04_tinyml_optimization/traffic_sign_model_int8.tflite`, `traffic_sign_model_int8.h` (`alignas(16)`) và `traffic_sign_model_int8.json`. | Giảm kích thước >= 70% so với FP32, 100% toán tử hỗ trợ TFLM / ESP-NN, suy giảm mAP <= 3.0%. |
| `[S6]` (28/11 - 29/11) | Khảo sát Structured Pruning (20% - 40%) và lập báo cáo Pareto | `04_tinyml_optimization/prune_and_tradeoff.py`, `quantization_tradeoff_report.md` và biểu đồ Pareto (`Accuracy vs Size vs Latency`). | Thử nghiệm các mức 20% - 40% trên MobileNetV2 / YOLO; giải thích rõ vì sao Unstructured Pruning không tăng tốc trên ESP32-S3 do thiếu sparse kernel. |

### 5. Vũ Văn Duy (`26410031`) - Phần cứng và thực nghiệm

| Mã CV và hạn | Công việc | Sản phẩm bàn giao | Tiêu chí kiểm tra |
| :--- | :--- | :--- | :--- |
| `[D5]` (25/11 - 26/11) | Lắp mạch hoàn chỉnh trên breadboard 830 lỗ và kiểm tra bo thật | Mạch có tụ lọc 470 uF, né `GPIO 33-37`; log `CSV,hw` (Flash 16 MB, PSRAM 8 MB), `CSV,sensor` (OV2640/OV3660), `CSV,i2c` (OLED `0x3C`). | Khởi động ổn định qua Type-C, không reset lặp; camera chụp không sọc nhiễu; OLED hiển thị rõ. |
| `[D6]` (27/11 - 30/11) | Nạp `traffic_sign_model_int8.h`, chạy soak test 30 phút và quay video demo | Trích xuất `bench.csv`, sinh bảng/biểu đồ bằng `tools/bench_report.py`, chạy ổn định `traffic_sign_alert` và quay video 1 - 2 phút. | Đạt >= 5 - 10 FPS (ROI), độ trễ 1 khung < 150 ms, cảnh báo sau 3 khung liên tiếp; ghi đủ RAM, Flash, dòng điện (mA); không crash trong 30 phút. |

## IV. Lịch trình thực hiện trong Tuần 6

| Ngày | Công việc chính |
| :--- | :--- |
| Thứ Tư (25/11) | `[D5]` Lắp mạch breadboard, kiểm tra bo ESP32-S3 thật; `[T5]` chốt checkpoint trên Colab |
| Thứ Năm (26/11) | `[D5]` Kiểm tra camera và OLED; `[T5]` xuất SavedModel/ONNX; `[S5]` chạy `quantize_real_model.py` |
| Thứ Sáu (27/11) | `[S5]` Bàn giao `traffic_sign_model_int8.h`; `[D6]` nạp thử model thật; `[K3]` đóng gói tập test thời tiết |
| Thứ Bảy (28/11) | `[D6]` Chạy soak test 30 phút, đo dòng mA; `[S6]` khảo sát Structured Pruning và Pareto |
| Chủ Nhật (29/11) | `[T6]` Benchmark tập thời tiết; `[D6]` chạy `bench_report.py` xuất biểu đồ và quay clip demo |
| Thứ Hai (30/11) | `[H7]` Họp đối chiếu số liệu AI vs Nhúng; `[H8]` soạn thảo Báo cáo Tuần 6 |
| Thứ Ba (01/12) | `[H8]` Kiểm tra minh chứng, hoàn thiện Word/PDF và nộp Báo cáo Tuần 6 cho ThS. Phan Đình Duy |

## V. Danh mục kiểm tra nghiệm thu Tuần 6

- [ ] **1. Phần cứng thật và thực nghiệm (`[D5]`, `[D6]`):**
  - [x] Bo `ESP32-S3-CAM N16R8` trên breadboard nhận đúng Flash 16 MB, PSRAM 8 MB, camera OV3660 và OLED `0x3C` (đã sửa lỗi đổi độ phân giải QVGA/VGA ngày 28/11).
  - [ ] Nạp `traffic_sign_model_int8.h` thật, hệ thống tự nhận diện layout và chạy suy luận.
  - [ ] Đạt >= 5 - 10 FPS (ROI góc trên phải) và chạy liên tục 30 phút ổn định không tràn RAM, ghi nhận dòng điện (mA) qua USB tester.
  - [x] Chuyển đổi log Serial thật (`bench_2026-11-28_smoke.csv`, `bench_2026-11-29_sd.csv`) sang bảng Markdown bằng `05_firmware_esp32s3/tools/bench_report.py` (sẽ chạy lại khi có soak 30 phút với model thật).
  - [ ] Quay video 1 - 2 phút nhận diện biển báo trên bàn test.
- [ ] **2. Tối ưu hóa TinyML và đánh đổi (`[S5]`, `[S6]`):**
  - [x] Hoàn thiện script `prune_and_tradeoff.py`, unit test và khung báo cáo `quantization_tradeoff_report.md` (PR #12).
  - [ ] Xuất `04_tinyml_optimization/traffic_sign_model_int8.h` (`alignas(16)`) và metadata `.json` từ weights thật.
  - [ ] Đạt tỷ lệ nén >= 70% so với FP32, suy giảm mAP <= 3.0% và điền đầy đủ bảng đánh đổi (Accuracy, Model Size, Latency, Arena, Dòng mA).
- [ ] **3. Dữ liệu v2 và benchmark đối chứng (`[K1-v2]`, `[K3]`, `[T5]`, `[T6]`):**
  - [x] Dataset v2 (`PR #10`, `ce340_dataset_v2.zip`): 3.295 ảnh, 4.195 biển báo, 0 lỗi nhãn, 24/24 unit test pass.
  - [ ] Có bảng so sánh hiệu năng giữa YOLOv8n, YOLOv5u nano và MobileNetV2-SSD trên tập thường và 4 kịch bản thời tiết (`rain`, `motion_blur`, `occlusion`, `night`).
- [ ] **4. Quản trị và báo cáo (`[H7]`, `[H8]`):**
  - [x] Hợp nhất PR #9, PR #10, PR #12 vào `main` và mở Issue #11 theo dõi bàn giao weights thật.
  - [x] Hoàn thiện [Bao_Cao_Tuan_6_CE340.docx](./06_reports_slides/Bao_Cao_Tuan_6_CE340.docx) và lưu trữ [Bao_Cao_Tuan_5_CE340.docx](./06_reports_slides/Bao_Cao_Tuan_5_CE340.docx) theo mẫu Khoa KTMT.
  - [ ] Nộp báo cáo cho ThS. Phan Đình Duy trước 23h59 ngày 01/12/2026.

## VI. Dự phòng kỹ thuật và kế hoạch chuyển sang Tuần 7 - Tuần 9

### 1. Rủi ro kỹ thuật và cách xử lý
1. Sụt nguồn khi chạy đồng thời camera và suy luận AI (brownout reset): lắp tụ hóa 470 uF gần chân nguồn 3.3V/5V và GND; nếu cổng USB máy tính yếu dòng thì cấp nguồn 5V/2A rời qua module MB102.
2. Mô hình xuất ra thiếu toán tử trong `tflite-micro` (`AllocateTensors() failed`): firmware đã đăng ký 24 toán tử cơ bản trong `traffic_sign_alert/src/main.cpp`; nếu YOLO phát sinh toán tử lạ thì chuyển sang `MobileNetV2-SSD` hoặc bộ phân loại trên vùng ROI.
3. Cảm biến camera nóng khi chạy liên tục 30 phút (gây mờ hoặc sọc tím): chèn khoảng nghỉ giữa các khung hình (`vTaskDelay(pdMS_TO_TICKS(10))`) và theo dõi cột nhiệt độ chip trong log `CSV,hw`.

### 2. Chuyển giao sang Tuần 7 - Tuần 8 và báo cáo đồ án ở Tuần 9
- Tuần 7 (02/12 - 08/12/2026, lớp nghỉ học để làm đồ án): chốt weights thật (`batch = 1`), chạy nén INT8 và Pruning, nạp lên ESP32-S3 đo soak test 30 phút (FPS, độ trễ, RAM, dòng điện mA), nộp Báo cáo Tuần 7.
- Tuần 8 (09/12 - 15/12/2026): tham gia buổi hướng dẫn trình bày báo cáo và slide ngày 09/12; đóng gói hộp bảo vệ gắn ghi-đông thử nghiệm ngoài trời khô, quay video demo, kiểm tra sửa lỗi, hoàn thiện Báo cáo đồ án, slide thuyết trình và mã nguồn.
- Tuần 9 (16/12/2026): báo cáo và bảo vệ nghiệm thu đồ án (đợt 1 trong các đợt 16/12, 23/12, 30/12/2026; tính điểm cuối kỳ).
