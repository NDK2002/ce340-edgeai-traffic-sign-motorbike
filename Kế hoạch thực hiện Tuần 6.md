# Kế hoạch thực hiện Đồ án Tuần 6 (25/11 - 01/12/2026)

Môn: **Trí tuệ nhân tạo cho Hệ thống nhúng (CE340.G12.LT.TTNT)** - **Nhóm 007**  
Trạng thái: **Tổng kết Tuần 6 (cập nhật 06/12/2026)** - Đã hoàn thành PR #9 (`[D5]` kiểm tra bo thật `ESP32-S3-CAM N16R8`), PR #10 (`[K1-v2]` Dataset v2: **3.295 ảnh / 4.195 biển báo**) và PR #12 (`[S6]` công cụ pruning/Pareto). PR #15 (`[T6-PR]`) đã được hợp nhất vào `main` và push lên GitHub; code, báo cáo, confusion matrices và kết quả weather 320ft đã có trong repo. Trên 329 ảnh mỗi weather set, YOLOv5u-nano 320ft đạt mAP@0.5 **16,34–21,29%** với confidence `0,319` cố định từ validation. Gói bàn giao `Week6_T5_T6` đã được kiểm chứng **295/295 SHA256**; các bước đo model thật trên ESP32-S3 và pruning/Pareto vẫn chuyển sang Tuần 7.

Tài liệu liên quan: [Đề cương chi tiết Đồ án CE340.md](./Đề%20cương%20chi%20tiết%20Đồ%20án%20CE340.md) | [Kế hoạch thực hiện Tuần 5.md](./Kế%20hoạch%20thực%20hiện%20Tuần%205.md) | [Kế hoạch thực hiện Tuần 7.md](./Kế%20hoạch%20thực%20hiện%20Tuần%207.md) | [classes.yaml](./01_dataset/classes.yaml) | [tinyml_toolchain_notes.md](./04_tinyml_optimization/tinyml_toolchain_notes.md) | [bom_and_hardware_specs.md](./05_firmware_esp32s3/bom_and_hardware_specs.md) | [giai_thich_phan_viec_duy.md](./05_firmware_esp32s3/giai_thich_phan_viec_duy.md)

Mục tiêu chính Tuần 6:

1. Kiểm tra phần cứng thật: nạp `mock_inference_test` và `traffic_sign_alert` lên kit `ESP32-S3-CAM N16R8`, đo thực tế FPS, độ trễ, SRAM/PSRAM và dòng điện (Duy, Hôn) — _đạt phần kiểm tra bo thật `[D5]`; bước nạp model thật & soak 30 phút `[D6]` đã mở khóa ngày 02/12, chuyển sang Tuần 7_.
2. Tối ưu hóa TinyML: chuẩn bị công cụ Structured Pruning (20% - 40%), Full INT8 Quantization và phân tích Pareto giữa độ chính xác, dung lượng và độ trễ (Sơn, Trung) — _đạt phần công cụ & khung báo cáo `[S6]` (PR #12), đã có bản SSD INT8 bước đầu 1,85 MB; bước chạy Pruning/Pareto thật chuyển sang Tuần 7_.
3. Đánh giá điều kiện thời tiết phức tạp: chuẩn bị tập kiểm thử độc lập gồm mưa, mờ rung, che khuất và thiếu sáng (Khang, Trung) — _đã hoàn tất: `weather_test_analysis.md` (PR #14), benchmark YOLO 160 và 320ft trên 4 weather set; PR #15 đã vào `main`. Các weather set là ảnh mô phỏng từ clean test, không phải ghi hình thời tiết thật_.
4. Hoàn thiện và nộp Báo cáo Tuần 6 (đợt báo cáo tiến độ thứ 2) theo mẫu Khoa KTMT trước 23h59 ngày 01/12/2026 (Hôn điều phối) — _đã hoàn thiện `Báo cáo Tuần 6 CE340.docx`_.

## I. Sơ đồ phụ thuộc đầu việc Tuần 6

```mermaid
flowchart TD
    subgraph PHASE1["Giai đoạn 1: Kiểm tra bo thật & weights thật (25/11 - 02/12)"]
        D5["[D5] Duy: Kiểm tra ESP32-S3-CAM thật, camera OV3660, OLED 0x3C (XONG - PR #9)"]
        T5["[T5] Trung: Xuất best.pt / SavedModel / ONNX batch=1 (ĐÃ BÀN GIAO DRIVE 02/12)"]
        K3["[K3] Khang: Tập test thời tiết độc lập 1.316 ảnh (XONG DỮ LIỆU, CÒN BÁO CÁO)"]
    end

    subgraph PHASE2["Giai đoạn 2: Nén TinyML & đo trên bo thật (mở khóa 02/12 -> Tuần 7)"]
        S5["[S5] Sơn: Xác nhận SSD INT8 1,85 MB / TFLM (ĐÃ MỞ KHÓA -> TUẦN 7)"]
        S6["[S6] Sơn: Script Pruning 20-40% & Pareto (XONG SCRIPT PR #12 -> CHẠY THẬT TUẦN 7)"]
        D6["[D6] Duy: Nạp traffic_sign_model_int8.h, soak 30 phút (ĐÃ MỞ KHÓA -> TUẦN 7)"]
    end

    subgraph PHASE3["Giai đoạn 3: Đối chứng thời tiết & tổng hợp đo đạc"]
        T6["[T6] Trung: So sánh FP32/INT8 & thời tiết (XONG SSD/YOLO160/320FT; PR #15 đã vào main)"]
        BR["Duy: Xuất bảng Markdown & biểu đồ bằng bench_report.py (XONG SMOKE -> CHẠY LẠI TUẦN 7)"]
    end

    subgraph PHASE4["Giai đoạn 4: Kiểm tra & Báo cáo Tuần 6 (30/11 - 02/12)"]
        H7["[H7] Hôn: Merge PR #9/#10/#12/#15, kiểm chứng gói Drive & Issue #11 (XONG)"]
        H8["[H8] Cả nhóm: Hoàn thiện Báo cáo Tuần 6 & chuyển giao Tuần 7 (XONG)"]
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

## II. Ma trận phụ thuộc và tiến độ (Tổng kết 05/12/2026)

| Thành viên                                   |    MSSV    | Đầu việc làm trước (25/11 - 26/11)                                                            | Đầu việc phụ thuộc                                                                          | Đầu ra cho bước sau                                                               | Trạng thái (05/12/2026)                                                                                                                                                                                                                                                                                             |
| :------------------------------------------- | :--------: | :-------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------ | :-------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Trần Hoàng Hôn (Trưởng nhóm, ngoại vi)       | `26410046` | `[H7]`: rà soát testbench phần cứng, chuẩn bị khung báo cáo                                   | `[H7]`: kiểm tra bàn giao & review PR; `[H8]`: tổng hợp báo cáo tuần                        | Kiểm tra chất lượng tích hợp, mở khóa Tuần 7 và hoàn thiện báo cáo                | **Hoàn thành:** đã review/merge PR #9, #10, #12; kiểm chứng gói Drive `Week6_T5_T6` (295/295 SHA256); cập nhật phương án 2 nhánh trên Issue #11; lập [Báo cáo Tuần 6 CE340.docx](./06_reports_slides/Báo%20cáo%20Tuần%206%20CE340.docx) và [Kế hoạch thực hiện Tuần 7.md](./Kế%20hoạch%20thực%20hiện%20Tuần%207.md) |
| Nguyễn Duy Khang (Dữ liệu và tăng cường ảnh) | `26410055` | `[K1-v2]`: mở rộng Dataset v2; `[K3]`: đóng gói `test_weather/` và phân tích ca khó           | Không phụ thuộc                                                                             | Cung cấp Dataset v2 và tập kiểm thử thời tiết cho nhánh đánh giá mô hình          | **`[K1-v2]` xong (PR #10); `[K3]` hoàn tất (PR #14):** Dataset v2 **3.295 ảnh / 4.195 biển**, 0 lỗi nhãn; 4 weather set (1.316 ảnh) và `weather_test_analysis.md` đã có trong repo.                                                                                                                                 |
| Phạm Thành Trung (Huấn luyện và benchmark)   | `26410141` | `[T5]`: chốt checkpoint và xuất `best.pt`, `SavedModel`, `ONNX` (`batch = 1`)                 | `[T6]`: so sánh FP32 vs INT8 trên tập clean và 4 kịch bản thời tiết                         | Cung cấp weights thật, 150 ảnh calibration và bản SSD INT8 bước đầu cho Sơn & Duy | **`[T5]/[T6]` bàn giao xong:** PR #15 đã vào `main` và push lên GitHub; YOLOv5u-nano 320ft đạt mAP@0.5 16,34–21,29% trên 4 weather set (329 ảnh/set, conf `0,319` từ validation). Mục tiêu validation 75% chưa đạt; `[T7]/[T8]` tiếp tục ở Tuần 7.                                                                  |
| Hoàng Cao Sơn (Tối ưu hóa TinyML)            | `25730061` | Hoàn thiện script `quantize_real_model.py`, `prune_and_tradeoff.py` và khung báo cáo đánh đổi | `[S5]`: xác nhận weights thật/INT8 từ `[T5]`; `[S6]`: chạy Pruning/Pareto trên weights thật | Cung cấp `traffic_sign_model_int8.h` xác nhận TFLM và bảng đánh đổi thật          | **`[S6]` xong script & khung báo cáo (PR #12);** `[S5]` và chạy số liệu thật `[S6]` vừa được mở khóa ngày 02/12, chuyển thực hiện ngay đầu Tuần 7                                                                                                                                                                   |
| Vũ Văn Duy (Nhúng và thực nghiệm)            | `26410031` | `[D5]`: kiểm tra bo `ESP32-S3-CAM N16R8`, camera OV2640/OV3660, quét I2C OLED `0x3C`          | `[D6]`: nạp `traffic_sign_model_int8.h` đo FPS/RAM/mA và soak test 30 phút                  | Cung cấp số liệu thực nghiệm phần cứng thật cho báo cáo                           | **`[D5]` xong (PR #9):** Flash 16 MB, PSRAM 8 MB, OV3660, OLED `0x3C`, tụ 470 uF ổn định, microSD ~1,7 MB/s, ~5,6 FPS với model mẫu ([chi tiết](./05_firmware_esp32s3/mock_inference_test/results/smoke_2026-11-28.md)); `[D6]` vừa mở khóa ngày 02/12 bằng bản SSD INT8, chuyển chạy đầu Tuần 7                    |

## III. Kế hoạch chi tiết từng thành viên

### 1. Trần Hoàng Hôn (`26410046`) - Trưởng nhóm, kiểm tra tích hợp và ngoại vi

| Mã CV và hạn           | Công việc                                                                                     |     Trạng thái      | Sản phẩm bàn giao                                                                                                                       | Tiêu chí kiểm tra                                                                     |
| :--------------------- | :-------------------------------------------------------------------------------------------- | :-----------------: | :-------------------------------------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------ |
| `[H7]` (25/11 - 02/12) | Rà soát testbench phần cứng, đối chiếu số liệu AI vs Nhúng, kiểm chứng gói Drive và review PR |     Hoàn thành      | Đã merge PR #9, #10, #12; mở & cập nhật Issue #11; kiểm chứng 295/295 SHA256 gói `Week6_T5_T6` và duy trì `main` ổn định.               | Số liệu giữa các nhánh khớp nhau; không lỗi build PlatformIO và `pytest` trên `main`. |
| `[H8]` (29/11 - 01/12) | Hoàn thiện và nộp Báo cáo Tuần 6 gửi giảng viên                                               | Hoàn thành tài liệu | [06_reports_slides/Báo cáo Tuần 6 CE340.docx](./06_reports_slides/Báo%20cáo%20Tuần%206%20CE340.docx) (và bản PDF) nộp theo lịch tuần 6. | Đúng mẫu Khoa KTMT, dùng số liệu thực nghiệm thật, không ước tính tùy tiện.           |

### 2. Nguyễn Duy Khang (`26410055`) - Dữ liệu và tăng cường ảnh

| Mã CV và hạn              | Công việc                                                   |                Trạng thái                 | Sản phẩm bàn giao                                                                                                                                      | Tiêu chí kiểm tra                                                                                 |
| :------------------------ | :---------------------------------------------------------- | :---------------------------------------: | :----------------------------------------------------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------ |
| `[K1-v2]` (25/11 - 30/11) | Mở rộng và chuẩn hóa Dataset v2 chống rò rỉ frame           |            Hoàn thành (PR #10)            | `01_dataset/dataset_summary.md` (**3.295 ảnh / 4.195 biển**, 0 lỗi nhãn, 24/24 unit test pass).                                                        | Chia 70/20/10 theo 335 nhóm cảnh video không rò rỉ giữa các split.                                |
| `[K3]` (25/11 - 02/12)    | Đóng gói tập kiểm thử thời tiết độc lập và phân tích ca khó | Xong dữ liệu, còn báo cáo (chuyển Tuần 7) | Bộ `ce340_week6_test_weather.zip` (4 kịch bản `rain`, `motion_blur`, `occlusion`, `night`, tổng 1.316 ảnh); còn `01_dataset/weather_test_analysis.md`. | Độc lập hoàn toàn với train/val; nêu rõ các tình huống che khuất và thiếu sáng dễ nhận diện nhầm. |

### 3. Phạm Thành Trung (`26410141`) - Huấn luyện và benchmark

| Mã CV và hạn           | Công việc                                                         |               Trạng thái               | Sản phẩm bàn giao                                                                                                                                                                          | Tiêu chí kiểm tra                                                                                                                                              |
| :--------------------- | :---------------------------------------------------------------- | :------------------------------------: | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `[T5]` (25/11 - 02/12) | Chốt checkpoint tốt nhất và xuất mô hình trung gian (`batch = 1`) |  Đã bàn giao Drive (chưa đạt >= 75%)   | Gói `ce340_week6_real_handoff.zip` trên Drive gồm `best.pt`/`best.onnx` (`yolov8n`, `yolov5u-nano`, `yolov5u-nano-320ft`), `mobilenetv2_ssd.keras`/`saved_model/` và bản SSD INT8 1,85 MB. | Export cố định `batch = 1` đạt parity ONNX và khớp allowlist TFLM; `YOLOv5u-nano 320ft` đạt 49,06% val / 34,90% test (nâng mAP chuyển sang `[T7][T8]` Tuần 7). |
| `[T6]` (27/11 - 02/12) | So sánh FP32 vs INT8 trên tập test thường và tập thời tiết        | Hoàn tất; PR #15 đã vào `main` và push | `week6_ai_real_report.md`, `week6_detection/benchmark_real_summary.csv`, `comparison/benchmark_comparison_report.csv`, confusion matrices SSD/YOLO 160 và YOLO 320ft trên 4 weather set.                   | Kết quả 320ft dùng confidence `0,319` chọn từ validation; weather là ảnh mô phỏng từ clean test. Mục tiêu validation 75% chưa đạt.                             |

### 4. Hoàng Cao Sơn (`25730061`) - Tối ưu hóa TinyML

| Mã CV và hạn           | Công việc                                                       |                           Trạng thái                           | Sản phẩm bàn giao                                                                                                                                          | Tiêu chí kiểm tra                                                                                    |
| :--------------------- | :-------------------------------------------------------------- | :------------------------------------------------------------: | :--------------------------------------------------------------------------------------------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------- |
| `[S5]` (26/11 - 02/12) | Chạy `quantize_real_model.py` trên weights thật và xuất C-array |              Đã mở khóa 02/12 (chuyển đầu Tuần 7)              | Gói Drive đã có bản SSD `traffic_sign_model_int8.tflite` (1,85 MB, giảm 72,78%), `.h` (`alignas(16)`) và `.json`; Sơn rà soát xác nhận TFLM và đồng bộ PR. | Giảm kích thước >= 70% so với FP32, 100% toán tử hỗ trợ TFLM / ESP-NN, suy giảm mAP <= 3.0%.         |
| `[S6]` (28/11 - 01/12) | Khảo sát Structured Pruning (20% - 40%) và lập báo cáo Pareto   | Xong script & khung báo cáo (PR #12); chạy số liệu thật Tuần 7 | `04_tinyml_optimization/prune_and_tradeoff.py`, `quantization_tradeoff_report.md`, 7 unit test pass.                                                       | Chạy thực nghiệm 20% - 40% trên `mobilenetv2_ssd.keras` thật và điền kín các ô `*TBD*` trong Tuần 7. |

### 5. Vũ Văn Duy (`26410031`) - Phần cứng và thực nghiệm

| Mã CV và hạn           | Công việc                                                                  |              Trạng thái              | Sản phẩm bàn giao                                                                                                                                          | Tiêu chí kiểm tra                                                                                               |
| :--------------------- | :------------------------------------------------------------------------- | :----------------------------------: | :--------------------------------------------------------------------------------------------------------------------------------------------------------- | :-------------------------------------------------------------------------------------------------------------- |
| `[D5]` (25/11 - 29/11) | Lắp mạch hoàn chỉnh trên breadboard 830 lỗ và kiểm tra bo thật             |          Hoàn thành (PR #9)          | Mạch có tụ lọc 470 uF, né `GPIO 33-37`; log `bench_2026-11-28_smoke.csv`, `bench_2026-11-29_sd.csv`, `alert_2026-11-28_oled.csv` và `smoke_2026-11-28.md`. | Flash 16 MB, PSRAM 8 MB, OV3660 không sọc nhiễu, OLED `0x3C` rõ nét, microSD ~1,7 MB/s, ~5,6 FPS với model mẫu. |
| `[D6]` (27/11 - 02/12) | Nạp `traffic_sign_model_int8.h`, chạy soak test 30 phút và quay video demo | Đã mở khóa 02/12 (chuyển đầu Tuần 7) | Nạp bản SSD `traffic_sign_model_int8.h` (1,85 MB) từ Drive để trích xuất `bench.csv`, đo Arena/FPS/RAM/mA và chạy soak 30 phút.                            | Đạt >= 5 - 10 FPS (ROI), độ trễ < 150 ms, không crash trong 30 phút; chốt phương án C hay B.                    |

## IV. Lịch trình thực hiện trong Tuần 6

| Ngày             | Công việc chính                                                                                            |
| :--------------- | :--------------------------------------------------------------------------------------------------------- |
| Thứ Tư (25/11)   | `[D5]` Lắp mạch breadboard, kiểm tra bo ESP32-S3 thật; `[T5]` chốt checkpoint trên Colab                   |
| Thứ Năm (26/11)  | `[D5]` Kiểm tra camera và OLED; `[T5]` xuất SavedModel/ONNX; `[S5]` chạy `quantize_real_model.py`          |
| Thứ Sáu (27/11)  | `[S5]` Bàn giao `traffic_sign_model_int8.h`; `[D6]` nạp thử model thật; `[K3]` đóng gói tập test thời tiết |
| Thứ Bảy (28/11)  | `[D6]` Chạy soak test 30 phút, đo dòng mA; `[S6]` khảo sát Structured Pruning và Pareto                    |
| Chủ Nhật (29/11) | `[T6]` Benchmark tập thời tiết; `[D6]` chạy `bench_report.py` xuất biểu đồ và quay clip demo               |
| Thứ Hai (30/11)  | `[H7]` Họp đối chiếu số liệu AI vs Nhúng; `[H8]` soạn thảo Báo cáo Tuần 6                                  |
| Thứ Ba (01/12)   | `[H8]` Kiểm tra minh chứng, hoàn thiện Word/PDF và nộp Báo cáo Tuần 6 cho ThS. Phan Đình Duy               |

## V. Danh mục kiểm tra nghiệm thu Tuần 6 (Tổng kết 06/12/2026)

- [ ] **1. Phần cứng thật và thực nghiệm (`[D5]` hoàn thành; `[D6]` chuyển đầu Tuần 7):**
  - [x] Bo `ESP32-S3-CAM N16R8` trên breadboard nhận đúng Flash 16 MB, PSRAM 8 MB, camera OV3660 và OLED `0x3C` (PR #9, đã sửa lỗi đổi độ phân giải QVGA/VGA ngày 28/11).
  - [x] Chuyển đổi log Serial thật (`bench_2026-11-28_smoke.csv`, `bench_2026-11-29_sd.csv`) sang bảng Markdown bằng `05_firmware_esp32s3/tools/bench_report.py`.
  - [ ] Nạp `traffic_sign_model_int8.h` thật (đã có bản SSD 1,85 MB ngày 02/12), chạy liên tục 30 phút ổn định, đo Arena/FPS/RAM/dòng điện (mA) và quay video bàn test _(chuyển sang Tuần 7)_.
- [ ] **2. Tối ưu hóa TinyML và đánh đổi (`[S6]` xong công cụ; chạy thật chuyển Tuần 7):**
  - [x] Hoàn thiện script `prune_and_tradeoff.py`, 7 unit test và khung báo cáo `quantization_tradeoff_report.md` (PR #12).
  - [x] Có bản SSD Full INT8 bước đầu (`traffic_sign_model_int8.tflite` 1,85 MB, giảm 72,78% so với `.keras`, `.h` `alignas(16)`, 6 op chuẩn, 0 unsupported ops) trong gói Drive `Week6_T5_T6`.
  - [ ] Sơn xác nhận chéo TFLM/ESP-NN, chạy Structured Pruning 20% - 40% trên weights thật và điền kín bảng đánh đổi Pareto _(chuyển sang Tuần 7)_.
- [ ] **3. Dữ liệu v2 và benchmark đối chứng (`[K1-v2]` xong; `[K3]`, `[T5]`, `[T6]` hoàn tất bàn giao Drive ngày 02/12):**
  - [x] Dataset v2 (`PR #10`, `ce340_dataset_v2.zip`): 3.295 ảnh, 4.195 biển báo, 0 lỗi nhãn, 24/24 unit test pass.
  - [x] Benchmark SSD FP32/INT8 và YOLO 160/320ft trên clean cùng 4 weather set đã được tổng hợp; `weather_test_analysis.md` xong (PR #14), PR #15 đã vào `main`.
  - [ ] Tiếp tục cải thiện độ chính xác 2 nhánh trong Tuần 7; mục tiêu validation mAP@0.5 >= 75% hiện chưa đạt.
- [x] **4. Quản trị và báo cáo (`[H7]`, `[H8]`):**
  - [x] Hợp nhất PR #9, PR #10, PR #12 vào `main`, kiểm chứng gói `Week6_T5_T6`, cập nhật Issue #11 và lập [Kế hoạch thực hiện Tuần 7.md](./Kế%20hoạch%20thực%20hiện%20Tuần%207.md).
  - [x] Hoàn thiện [Báo cáo Tuần 6 CE340.docx](./06_reports_slides/Báo%20cáo%20Tuần%206%20CE340.docx) và lưu trữ [Báo cáo Tuần 5 CE340.docx](./06_reports_slides/Báo%20cáo%20Tuần%205%20CE340.docx) theo mẫu Khoa KTMT.

## VI. Dự phòng kỹ thuật và kế hoạch chuyển sang Tuần 7 - Tuần 9

### 1. Rủi ro kỹ thuật và cách xử lý

1. Sụt nguồn khi chạy đồng thời camera và suy luận AI (brownout reset): lắp tụ hóa 470 uF gần chân nguồn 3.3V/5V và GND; nếu cổng USB máy tính yếu dòng thì cấp nguồn 5V/2A rời qua module MB102.
2. Mô hình xuất ra thiếu toán tử trong `tflite-micro` (`AllocateTensors() failed`): firmware đã đăng ký 24 toán tử cơ bản trong `traffic_sign_alert/src/main.cpp`; bản SSD INT8 đã khớp 6 toán tử chuẩn, đồng thời nhánh triển khai cuối chuyển sang **ROI Classifier 13 lớp (kiến trúc P1)** tương thích trực tiếp `classify()` trong `model_output.h`.
3. Cảm biến camera nóng khi chạy liên tục 30 phút (gây mờ hoặc sọc tím): chèn khoảng nghỉ giữa các khung hình (`vTaskDelay(pdMS_TO_TICKS(10))`) và theo dõi cột nhiệt độ chip trong log `CSV,hw`.

### 2. Chuyển giao sang Tuần 7 - Tuần 8 và báo cáo đồ án ở Tuần 9

- Tuần 7 (02/12 - 08/12/2026, chi tiết tại [Kế hoạch thực hiện Tuần 7.md](./Kế%20hoạch%20thực%20hiện%20Tuần%207.md)): nạp SSD INT8 đo soak test 30 phút (`[D6]`), chạy Pruning 20% - 40% và Pareto thật (`[S6]`), hoàn tất theo dõi PR #15 (`[T6-PR]` đã vào `main`), triển khai cải thiện độ chính xác 2 nhánh (YOLO `640×640` cho benchmark GPU + **ROI Classifier 13 lớp** cho ESP32-S3) và nộp Báo cáo Tuần 7.
- Tuần 8 (09/12 - 15/12/2026): tham gia buổi hướng dẫn trình bày báo cáo và slide ngày 09/12; đóng gói hộp bảo vệ gắn ghi-đông thử nghiệm ngoài trời khô, quay video demo, kiểm tra sửa lỗi, hoàn thiện Báo cáo đồ án, slide thuyết trình và mã nguồn.
- Tuần 9 (16/12/2026): báo cáo và bảo vệ nghiệm thu đồ án (đợt 1 trong các đợt 16/12, 23/12, 30/12/2026; tính điểm cuối kỳ).
