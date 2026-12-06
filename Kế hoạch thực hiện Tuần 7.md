# Kế hoạch thực hiện Đồ án Tuần 7 (02/12 - 08/12/2026)

Môn: **Trí tuệ nhân tạo cho Hệ thống nhúng (CE340.G12.LT.TTNT)** - **Nhóm 007**  
Trạng thái (cập nhật 02/12/2026): Đã tiếp nhận và kiểm tra toàn vẹn gói bàn giao `Week6_T5_T6` từ Phạm Thành Trung trên Google Drive (295/295 tệp khớp SHA256), gồm 4 mô hình huấn luyện thật trên Dataset v2 (`batch = 1`), 150 ảnh hiệu chuẩn, 4 tập kiểm thử thời tiết (1.316 ảnh) và bản `traffic_sign_model_int8.h` của `MobileNetV2-SSD` (1,85 MB, giảm 72,78%, 6 toán tử chuẩn khớp `models.h` và `model_output.h`). Nút thắt ở Tuần 6 đã được tháo gỡ để mở khóa ngay `[S5]`, `[S6]` và `[D6]`. Điểm cần xử lý trọng tâm trong Tuần 7 là độ chính xác nhận diện còn thấp (`YOLOv5u-nano 320ft`: 49,06% val / 34,90% test; `SSD`: 11,52% val / 2,29% test) do biển báo quá nhỏ khi resize full-frame (60,5% < 4% khung ảnh) và anchor SSD lệch kích thước (87,7% nhỏ hơn anchor tối thiểu 0,08). Nhóm thống nhất chiến lược 2 nhánh trên Issue #11: nâng độ phân giải YOLO (640×640 + trộn thời tiết) cho benchmark GPU và huấn luyện **ROI Classifier 13 lớp (kiến trúc P1)** để chạy thật trên ESP32-S3.

Tài liệu liên quan: [Đề cương chi tiết Đồ án CE340.md](./Đề%20cương%20chi%20tiết%20Đồ%20án%20CE340.md) | [Kế hoạch thực hiện Tuần 6.md](./Kế%20hoạch%20thực%20hiện%20Tuần%206.md) | [dataset_summary.md](./01_dataset/dataset_summary.md) | [quantization_tradeoff_report.md](./04_tinyml_optimization/quantization_tradeoff_report.md) | [bom_and_hardware_specs.md](./05_firmware_esp32s3/bom_and_hardware_specs.md) | [Issue #11](https://github.com/mrkiss-it/ce340-edgeai-traffic-sign-motorbike/issues/11)

## Cập nhật tiến độ đến 04/12/2026

Đối chiếu bản thư mục dự án hiện có: tài liệu và sản phẩm mới nhất ghi nhận được là gói bàn giao Tuần 6 ngày 02/12; chưa có báo cáo, log đo model thật, kết quả pruning/Pareto, dataset ROI hoặc checkpoint/kết quả huấn luyện Tuần 7 được cập nhật trong bản thư mục này. Các đầu việc đó được ghi là **chưa có minh chứng trong thư mục**, không đồng nghĩa nhóm chưa thực hiện trên Drive hoặc ở nơi khác. Cần đồng bộ sản phẩm và số liệu thực tế trước khi đánh dấu hoàn thành.

| Hạng mục | Tiến độ có thể xác nhận từ thư mục hiện tại |
| :--- | :--- |
| Nền tảng đến hết Tuần 6 | Có Dataset v2 (3.295 ảnh / 4.195 biển), firmware và ngoại vi đã chạy với model mẫu, cùng gói bàn giao model thật ngày 02/12. |
| Đo model thật trên ESP32-S3 (`[D6]`) | Chưa thấy log Arena/FPS/RAM/dòng điện hoặc soak test 30 phút; số liệu bo hiện có là với model mẫu. |
| Pruning/Pareto (`[S5][S6]`) | Đã có script và khung báo cáo; bảng thực nghiệm vẫn còn `*TBD*`, chưa thấy kết quả pruning trên weights thật. |
| Cải thiện mô hình (`[T6-PR][T7][K3][K4][T8]`) | Chưa thấy minh chứng mới về PR/benchmark weather `320ft`, phân tích thời tiết, bộ ROI 13 lớp hoặc kết quả YOLO 640 / ROI Classifier. |
| Báo cáo Tuần 7 | File Word tồn tại nhưng đang là khung; chưa có số đo/kết quả Tuần 7 được xác nhận trong thư mục. |

**Việc cần ưu tiên trước hạn 08/12:** cập nhật log model thật và soak test; chốt ít nhất một nhánh mô hình chạy được trên thiết bị; điền số liệu TinyML có thể kiểm chứng; rồi hoàn thiện báo cáo Tuần 7. Nếu kết quả đang nằm trên Drive, cần đồng bộ bản tóm tắt/CSV và đường dẫn checkpoint vào thư mục dự án để xác nhận trạng thái.

Mục tiêu chính Tuần 7 (tuần nghỉ học làm đồ án, chuẩn bị bước sang Tuần 8 đóng gói demo và buổi hướng dẫn 09/12):
1. Thực nghiệm phần cứng thật với mô hình thật: nạp ngay `traffic_sign_model_int8.h` (SSD 1,85 MB) đo Tensor Arena, FPS, độ trễ, RAM/PSRAM, dòng điện (mA) và chạy **soak test 30 phút**, chốt phương án vận hành C (VGA crop) hay B (QVGA) (Duy, Hôn).
2. Hoàn tất nén TinyML & đánh đổi Pareto: xác nhận toán tử TFLM/ESP-NN, chạy Structured Pruning (20% - 40%) trên `mobilenetv2_ssd.keras` thật điền kín bảng đánh đổi, sau đó nén Full INT8 cho mô hình **ROI Classifier 13 lớp** (Sơn).
3. Nâng độ chính xác theo 2 nhánh song song: mở PR mã nguồn Tuần 6 + bổ sung weather cho `320ft`; chạy **Nhánh A** (`YOLOv5u-nano` / `YOLOv8n` ở `640×640` từ pretrained COCO + trộn ảnh thời tiết hướng tới mAP@0.5 >= 75%) và **Nhánh B** (cắt bộ ROI crop 13 lớp từ Dataset v2, train `MobileNetV2` ROI Classifier `96×96`/`128×128` cho ESP32-S3) (Trung, Khang).
4. Hoàn thiện và nộp **Báo cáo Tuần 7** đúng hạn (08/12/2026), đồng thời chốt khung Báo cáo đồ án và Slide cho buổi hướng dẫn ngày 09/12 (Hôn điều phối).

## I. Sơ đồ phụ thuộc đầu việc Tuần 7

```mermaid
flowchart TD
    subgraph PHASE1["Giai đoạn 1: Mở khóa đo bo thật, Pruning & dữ liệu ROI (02/12 - 04/12)"]
        T6PR["[T6-PR] Trung: Mở PR code Tuần 6 & chạy weather cho 320ft"]
        S56["[S5][S6] Sơn: Xác nhận SSD INT8, chạy Pruning 20-40% & Pareto"]
        D6["[D6] Duy: Nạp SSD INT8 đo Arena/FPS/mA & soak test 30 phút"]
        K34["[K3][K4] Khang: Viết weather_test_analysis.md & cắt bộ ROI Crop 13 lớp"]
    end

    subgraph PHASE2["Giai đoạn 2: Nâng độ chính xác 2 nhánh (04/12 - 06/12)"]
        T7["[T7] Trung (Nhánh A): Train YOLO 640x640 (COCO, erasing=0, trộn weather)"]
        T8["[T8] Trung (Nhánh B): Train MobileNetV2 ROI Classifier 13 lớp (batch=1)"]
        S7["[S7] Sơn: Nén Full INT8 ROI Classifier xuất traffic_sign_model_int8.h mới"]
    end

    subgraph PHASE3["Giai đoạn 3: Thử nhận diện thật trên bo & tổng hợp số liệu (06/12 - 07/12)"]
        D7["[D7] Duy: Nạp ROI Classifier INT8, đo lại FPS/mA & test biển thật trên bàn"]
        BR7["Duy: Xuất bảng Markdown & biểu đồ bằng bench_report.py từ soak 30 phút"]
    end

    subgraph PHASE4["Giai đoạn 4: Đối chiếu, dọn repo & Báo cáo Tuần 7 (07/12 - 08/12)"]
        H9["[H9] Hôn: Review PR, đối chiếu số liệu AI-TinyML-Nhúng & dọn repo"]
        H10["[H10] Cả nhóm: Nộp Báo cáo Tuần 7 & chuẩn bị khung Slide cho buổi 09/12"]
    end

    S56 --> H9
    D6 --> BR7
    K34 -->|Dataset ROI 13 lớp| T8
    T6PR --> H9
    T7 --> H9
    T8 --> S7
    S7 -->|ROI Classifier .h ~0.6 MB| D7
    D6 --> D7
    D7 --> BR7
    BR7 --> H9
    H9 --> H10
```

## II. Ma trận phụ thuộc và tiến độ (cập nhật 06/12/2026)

| Thành viên | MSSV | Đầu việc làm ngay (02/12 - 04/12) | Đầu việc phụ thuộc (04/12 - 07/12) | Đầu ra cho bước sau | Trạng thái (06/12/2026) |
| :--- | :---: | :--- | :--- | :--- | :--- |
| Trần Hoàng Hôn (Trưởng nhóm, ngoại vi) | `26410046` | `[H9]`: rà soát PR Tuần 6 của Trung, dọn tệp `.zip` lớn khỏi repo, đóng Issue cũ | `[H9]`: đối chiếu chéo số liệu thật AI vs TinyML vs Nhúng; `[H10]`: lập Báo cáo Tuần 7 & khung Slide | Bảo đảm `main` sạch, đồng bộ số liệu và sẵn sàng cho buổi hướng dẫn 09/12 | PR #15 đã vào `main` và push; đã kiểm chứng `Week6_T5_T6`, `ce340_roi_cls_v1.zip` và giữ artifact nặng ngoài Git; còn chờ số liệu `[D6][S6][T7][T8]` để đối chiếu và hoàn thiện báo cáo. |
| Nguyễn Duy Khang (Dữ liệu và tăng cường ảnh) | `26410055` | `[K3]`: hoàn thiện `weather_test_analysis.md`; `[K4]`: cắt bộ **ROI Crop 13 lớp** từ Dataset v2 + ảnh nền | Rà soát nhãn lớp `cam_quay_dau` và kiểm tra bổ sung lớp 5, lớp 10 (nếu có nguồn sạch) | Cung cấp tập ROI Crop 13 lớp không rò rỉ frame cho `[T8]` | **Đã xong phần chính `[K3]` & `[K4]`:** đã merge PR #14, PR #13 (`38/38` test pass) và bàn giao `ce340_roi_cls_v1.zip` (`6.004` crop `128×128`); lớp 5 vẫn `0` mẫu, lớp 10 có `18` mẫu ở `train`. |
| Phạm Thành Trung (Huấn luyện và benchmark) | `26410141` | `[T6-PR]`: mở PR code/báo cáo Tuần 6 & bổ sung weather cho `320ft`; `[T7]`: chạy YOLO `640×640` | `[T8]`: đã tối ưu MobileNetV2 ROI 128×128 `alpha=0.50`, batch 1; thêm tăng cường nền chỉ từ train, chọn theo Macro-F1 validation | Cung cấp bảng mAP cải thiện (`[T7]`) và weights ROI Classifier cho `[S7]` | Cập nhật 06/12: gói mới tại `runs/week7_roi_context_handoff_20261206/week7_roi_optimized_handoff.zip`, chưa upload Drive; val 86,75% Top-1 / 83,35% Macro-F1, test 80,00% / 77,76%, chưa đạt đầy đủ mục tiêu 85%. Raw background→sign 18%, chưa đo cảnh báo thật. Tìm ROI bằng màu chỉ là thử nghiệm chưa đạt recall; xem `05_firmware_esp32s3/traffic_sign_alert/roi_localization_plan.md`. T7 YOLO 640×640 vẫn cần hoàn thành theo kế hoạch nhóm |
| Hoàng Cao Sơn (Tối ưu hóa TinyML) | `25730061` | `[S5]`: xác nhận SSD INT8/TFLM; `[S6]`: chạy Pruning 20% - 40% & Pareto trên `mobilenetv2_ssd.keras` thật | `[S7]`: chờ weights ROI Classifier từ `[T8]` để nén Full INT8 xuất `.h` mới | Điền kín `quantization_tradeoff_report.md` và bàn giao ROI Classifier `.h` cho `[D7]` | Vừa được mở khóa từ gói Drive của Trung |
| Vũ Văn Duy (Nhúng và thực nghiệm) | `26410031` | `[D6]`: nạp SSD `traffic_sign_model_int8.h` (1,85 MB), đo Arena/FPS/mA và chạy **soak test 30 phút** | `[D7]`: chờ ROI Classifier `.h` từ `[S7]` để thay nóng và test nhận diện thật trên bàn | Cung cấp `bench.csv`, bảng/biểu đồ `bench_report.py`, chốt cấu hình C/B và chuẩn bị hộp gắn xe | Vừa được mở khóa; firmware `models.h` / `model_output.h` đã sẵn sàng nhận cả SSD và Classifier |

## III. Kế hoạch chi tiết từng thành viên

### 1. Trần Hoàng Hôn (`26410046`) - Trưởng nhóm, kiểm tra tích hợp và ngoại vi

| Mã CV và hạn | Công việc | Sản phẩm bàn giao | Tiêu chí kiểm tra |
| :--- | :--- | :--- | :--- |
| `[H9]` (02/12 - 07/12) | Review & hợp nhất PR của Trung, Khang, Sơn, Duy; dọn tệp nén 330 MB ra khỏi thư mục Git; đối chiếu số liệu AI - TinyML - Nhúng | Nhánh `main` sạch không chứa tệp nặng (`.zip`/`.pt`/`.keras`); bảng đối chiếu thống nhất mAP, dung lượng, Arena, FPS, độ trễ, dòng mA; cập nhật trạng thái Issue #4, #6, #11. | Toàn bộ unit test (`pytest`) và build PlatformIO trên `main` đều PASS; số liệu giữa 3 nhánh khớp nhau 100%. |
| `[H10]` (07/12 - 08/12) | Hoàn thiện Báo cáo Tuần 7 và chuẩn bị khung Báo cáo đồ án + Slide cho buổi hướng dẫn ngày 09/12 | `06_reports_slides/Báo cáo Tuần 7 CE340.docx` (và PDF) nộp trước 23h59 ngày 08/12/2026; dàn ý Báo cáo đồ án & Slide Tuần 8. | Đúng mẫu Khoa KTMT, phản ánh đầy đủ số liệu đo thật trên bo ESP32-S3 và kết quả cải thiện mô hình. |

### 2. Nguyễn Duy Khang (`26410055`) - Dữ liệu và tăng cường ảnh

| Mã CV và hạn | Công việc | Sản phẩm bàn giao | Tiêu chí kiểm tra |
| :--- | :--- | :--- | :--- |
| `[K3]` (02/12 - 03/12) | Hoàn thiện báo cáo phân tích ca khó trên 4 tập thời tiết độc lập | `01_dataset/weather_test_analysis.md` (PR lên `main`). | Phân tích rõ ảnh hưởng của `rain`, `motion_blur`, `occlusion`, `night` và đối chiếu với tỷ lệ miss thực tế từ kết quả Tuần 6. |
| `[K4]` (03/12 - 04/12) | Cắt bộ dữ liệu **ROI Crop 13 lớp** từ Dataset v2 và rà soát lớp yếu | Script `01_dataset/build_roi_classifier_dataset.py`, gói `ce340_roi_cls_v1.zip` trên Drive (nới margin 15% - 25% quanh 4.195 bbox + ảnh crop nền `background` làm lớp 13), báo cáo kiểm tra nhãn `cam_quay_dau` và khả năng bổ sung lớp 5, lớp 10. | Giữ nguyên ranh giới split `train/val/test` theo nhóm video của Dataset v2 (0 rò rỉ frame); mỗi lớp có dữ liệu rõ nét; lớp `background` đa dạng bối cảnh đường phố Việt Nam. |

### 3. Phạm Thành Trung (`26410141`) - Huấn luyện và benchmark

| Mã CV và hạn | Công việc | Sản phẩm bàn giao | Tiêu chí kiểm tra |
| :--- | :--- | :--- | :--- |
| `[T6-PR]` (02/12 - 03/12) | Mở PR hợp nhất mã nguồn Tuần 6 và chạy bổ sung benchmark 4 kịch bản thời tiết cho `yolov5u-nano-320ft` | PR lên `main` chứa mã nguồn trong `week6_training_code.zip` và các báo cáo/CSV/confusion matrix nhẹ; bổ sung đủ 4 dòng thời tiết cho `320ft`. | Không commit tệp weights/zip nặng; đồng bộ sạch phần sửa đổi `quantize_real_model.py` với `main` sau PR #12; pass `test_real_pipeline.py`. |
| `[T7]` (03/12 - 05/12) | **Nhánh A (GPU Detection):** Train lại `YOLOv5u-nano` / `YOLOv8n` từ pretrained COCO gốc ở `imgsz = 640` trên Colab GPU | Checkpoint `best.pt`/`best.onnx` (`batch = 1`) trên Drive; bảng so sánh cập nhật trong `03_models_benchmark/benchmark_real_summary.csv` (clean + 4 weather). | Tắt `erasing = 0.0`, `fliplr = 0.0`, `flipud = 0.0`, bật `cos_lr = True`, `scale = 0.25`, trộn 30% - 50% ảnh thời tiết; cải thiện mạnh so với mốc 49,06% val / 34,90% test (hướng tới >= 75% trên các lớp có mẫu). |
| `[T8]` (05/12 - 06/12) | **Nhánh B (ESP32-S3 P1):** Huấn luyện `MobileNetV2` ROI Classifier 13 lớp (`alpha = 0,35` hoặc `0,50`, `96×96` / `128×128`) | `mobilenetv2_roi_cls.keras` và `saved_model/` (`batch = 1`, đầu vào `[-1, 1]`, đầu ra `[1, 13]`) trên Drive + báo cáo Accuracy/Macro-F1 và confusion matrix trên val/test. | Đạt Top-1 Accuracy / Macro-F1 >= 85% trên các lớp có mẫu, tỷ lệ báo nhầm nền `background` thấp; xuất tĩnh `batch = 1` sẵn sàng cho `[S7]`. |

> Cập nhật thử nghiệm T8 ngày 06/12: ứng viên thêm chữ số tổng hợp đạt raw test 80,33% Top-1 / 79,39% Macro-F1; lớp tốc độ 50 đúng 13/43 thay vì 6/43. Sau ngưỡng 0,6, accuracy/F1 giảm so với bản tham chiếu nên **chưa thay bản tham chiếu và chưa áp dụng các ngưỡng mới**. Gói riêng tại `runs/week7_roi_speed_candidate_20261206/week7_roi_speed_candidate.zip`; xem `03_models_benchmark/roi_speed_optimization_report.md` để đối chiếu đánh đổi. Chưa INT8/chưa thử trên bo.

> Thử tiếp với 382 crop nền khó đã rà từ train: fine-tune backbone và train riêng head đều chưa vượt validation của bản tham chiếu sau cùng ngưỡng 0,6. Hiệu chỉnh temperature cũng giảm F1 test do bỏ sót thêm biển, nên giữ nguyên weights/policy; xem `03_models_benchmark/roi_hard_background_report.md`. Chưa có model mới được xác nhận để thay gói tham chiếu.

### 4. Hoàng Cao Sơn (`25730061`) - Tối ưu hóa TinyML

| Mã CV và hạn | Công việc | Sản phẩm bàn giao | Tiêu chí kiểm tra |
| :--- | :--- | :--- | :--- |
| `[S5]` (02/12 - 03/12) | Xác nhận chéo gói `int8/traffic_sign_model_int8.h` (SSD) của Trung và đồng bộ metadata vào repo | PR cập nhật `04_tinyml_optimization/traffic_sign_model_int8.json` (và lưu vết SHA256/ops TFLM). | Xác nhận 100% toán tử thuộc tập hỗ trợ `tflite-micro` / `ESP-NN`, nén >= 70% so với FP32, kích thước nạp vừa phân vùng App 6 MB. |
| `[S6]` (03/12 - 05/12) | Chạy `prune_and_tradeoff.py` khảo sát Structured Pruning (20%, 30%, 40%) + phân tích Pareto trên `mobilenetv2_ssd.keras` thật | Biểu đồ `04_tinyml_optimization/pareto_tradeoff.png`, `pareto_summary.json`, bảng số liệu thật đầy đủ trong `04_tinyml_optimization/quantization_tradeoff_report.md`. | Điền kín toàn bộ cột thực nghiệm (Size, Tỷ lệ nén, mAP, Δ mAP, Latency ESP32, FPS, Arena KB, Dòng mA) thay thế các ô `*TBD*`. |
| `[S7]` (06/12 - 07/12) | Nén Full INT8 cho `MobileNetV2` ROI Classifier 13 lớp từ `[T8]` và xuất C-array bàn giao cho Duy | `traffic_sign_model_int8.tflite` (~0,5 - 0,8 MB), `traffic_sign_model_int8.h` (`alignas(16)`) và `.json` trên Drive/PR. | Giảm dung lượng >= 70% so với FP32, suy giảm Accuracy/F1 <= 2% - 3%, đầu ra tĩnh `[1, 13]` kiểu `int8`, 100% ops chuẩn ESP-NN. |

### 5. Vũ Văn Duy (`26410031`) - Phần cứng và thực nghiệm

| Mã CV và hạn | Công việc | Sản phẩm bàn giao | Tiêu chí kiểm tra |
| :--- | :--- | :--- | :--- |
| `[D6]` (02/12 - 05/12) | Nạp ngay `traffic_sign_model_int8.h` (SSD 1,85 MB) lên `ESP32-S3-CAM N16R8`, đo hiệu năng và chạy **soak test 30 phút** | Log `bench_ssd_soak30m.csv`, báo cáo/biểu đồ sinh từ `05_firmware_esp32s3/tools/bench_report.py`, ảnh/số đo dòng điện USB tester (mA), nhiệt độ chip và Tensor Arena thực tế. | Chạy liên tục >= 30 phút không crash, không rò rỉ RAM/PSRAM; ghi rõ kết quả phương án C (VGA crop) so với B (QVGA) để chốt cấu hình đạt latency < 150 ms. |
| `[D7]` (06/12 - 08/12) | Thay thế `traffic_sign_model_int8.h` bằng bản **ROI Classifier 13 lớp** từ `[S7]`, đo lại hiệu năng và kiểm thử nhận diện biển thật trên bàn | Log `bench_roi_cls.csv`, kết quả nhận diện biển in/màn hình thực tế (OLED + LED + Buzzer sau 3 khung liên tiếp, nút Mute), danh sách vật tư/bản vẽ sơ bộ hộp bảo vệ gắn ghi-đông. | `model_output.h` tự nhận layout `classifier` `[1, 13]` không cần sửa decoder; đạt >= 5 - 10 FPS, độ trễ < 150 ms; cảnh báo đúng biển và ít báo nhầm nền. |

## IV. Lịch trình thực hiện trong Tuần 7

| Ngày | Công việc chính |
| :--- | :--- |
| Thứ Tư (02/12) | `[H9]` Phản hồi Issue #11, chốt phương án 2 nhánh; `[T6-PR]` mở PR code Tuần 6; `[S5]` xác nhận SSD INT8; `[D6]` nạp thử SSD INT8 lên bo ESP32-S3 |
| Thứ Năm (03/12) | `[T6-PR]` Bổ sung weather test cho `320ft`; `[T7]` chạy train YOLO `640×640` trên Colab; `[K3]` xong `weather_test_analysis.md`; `[K4]` viết & chạy script cắt ROI Crop 13 lớp; `[D6]` đo Arena/FPS/mA |
| Thứ Sáu (04/12) | `[K4]` Bàn giao bộ ROI Crop 13 lớp lên Drive; `[S6]` chạy Structured Pruning 20% - 40% trên `mobilenetv2_ssd.keras`; `[D6]` chạy **soak test 30 phút** và xuất `bench_report.py` |
| Thứ Bảy (05/12) | `[T7]` Chốt benchmark YOLO `640×640` (clean + 4 weather); `[T8]` huấn luyện `MobileNetV2` ROI Classifier 13 lớp; `[S6]` tổng hợp biểu đồ Pareto và cập nhật `quantization_tradeoff_report.md` |
| Chủ Nhật (06/12) | `[T8]` Bàn giao weights ROI Classifier (`batch = 1`); `[S7]` nén Full INT8 xuất `traffic_sign_model_int8.h` mới (~0,5 - 0,8 MB); `[D7]` nạp thử bản ROI Classifier lên bo thật |
| Thứ Hai (07/12) | `[D7]` Đo lại FPS/độ trễ/RAM/mA với ROI Classifier và quay clip kiểm thử bàn test; `[H9]` review PR cuối tuần, đối chiếu chéo toàn bộ bảng số liệu AI - TinyML - Nhúng |
| Thứ Ba (08/12) | `[H10]` Hoàn thiện & nộp **Báo cáo Tuần 7** (Word/PDF) trước 23h59; chuẩn bị danh sách câu hỏi và dàn ý Báo cáo đồ án / Slide cho buổi hướng dẫn ngày **09/12** |

## V. Danh mục kiểm tra nghiệm thu Tuần 7

- [ ] **1. Phần cứng thật & thực nghiệm (`[D6]`, `[D7]`):**
  - [ ] Đã nạp `traffic_sign_model_int8.h` (SSD 1,85 MB) chạy thành công trên `ESP32-S3-CAM N16R8`, xác nhận `AllocateTensors()` và đo đủ Tensor Arena, FPS, latency (ms), SRAM/PSRAM, dòng điện (mA).
  - [ ] Hoàn thành **soak test 30 phút** không crash, không tràn bộ nhớ; xuất bảng Markdown và biểu đồ từ `bench_report.py`.
  - [ ] Nạp bản **ROI Classifier 13 lớp INT8**, tự nhận layout `classifier` qua `model_output.h`, đạt >= 5 - 10 FPS, độ trễ < 150 ms và nhận diện ổn định trên bàn test.
- [ ] **2. Tối ưu hóa TinyML & Pareto (`[S5]`, `[S6]`, `[S7]`):**
  - [ ] Hoàn tất bảng thực nghiệm thật (hết ô `*TBD*`) và biểu đồ `pareto_tradeoff.png` cho FP32, INT8 và Structured Pruning 20% - 40%.
  - [ ] Xuất `traffic_sign_model_int8.h` (ROI Classifier, `alignas(16)`) nén >= 70%, suy giảm Accuracy/F1 <= 3,0%, 100% ops hỗ trợ TFLM / ESP-NN.
- [ ] **3. Dữ liệu & độ chính xác 2 nhánh (`[K3]`, `[K4]`, `[T6-PR]`, `[T7]`, `[T8]`):**
  - [ ] Đã hợp nhất PR mã nguồn Tuần 6 và đủ số liệu 4 kịch bản thời tiết cho `yolov5u-nano-320ft`.
  - [ ] Có kết quả cải thiện rõ rệt từ **Nhánh A** (YOLO `640×640` + trộn weather) so với mốc 49,06% val / 34,90% test.
  - [ ] Hoàn thiện bộ **ROI Crop 13 lớp** (giữ nguyên split chống rò rỉ), `01_dataset/weather_test_analysis.md`, và mô hình **Nhánh B** (`MobileNetV2` ROI Classifier >= 85% Top-1/Macro-F1 trên các lớp có mẫu).
- [ ] **4. Quản trị & Báo cáo Tuần 7 (`[H9]`, `[H10]`):**
  - [ ] Nhánh `main` sạch (đã loại bỏ tệp `.zip` nặng khỏi thư mục Git), toàn bộ unit test và build PlatformIO đều PASS.
  - [ ] Hoàn thiện và nộp `06_reports_slides/Báo cáo Tuần 7 CE340.docx` (và PDF) trước 23h59 ngày 08/12/2026; sẵn sàng dàn ý cho buổi hướng dẫn 09/12.

## VI. Rủi ro kỹ thuật và chuyển tiếp sang Tuần 8 - Tuần 9

### 1. Rủi ro kỹ thuật và phương án dự phòng
1. **Lớp 5 (`huong_di_thang`) và lớp 10 (`giao_nhau_den_tin_hieu`) không kịp thu thêm mẫu:** Ghi nhận rõ trong báo cáo phạm vi đánh giá định lượng trên **10 lớp có đủ mẫu**, đồng thời thu tối thiểu 30 - 50 ảnh chụp biển in/đường phố cho nhánh ROI Classifier để kiểm chứng đủ 12 lớp khi demo bàn test.
2. **Độ trễ phương án C (VGA crop) với SSD vượt 150 ms trên ESP32-S3:** Chuyển ngay sang bản **ROI Classifier `96×96` INT8** (nhẹ hơn 2 - 3 lần) hoặc hạ khung thu về phương án **B (QVGA `320×240`)** để đảm bảo ngưỡng < 150 ms và >= 5 - 10 FPS.
3. **Hết quota GPU Colab khi chạy đồng thời YOLO `640×640` và ROI Classifier:** Ưu tiên chạy **ROI Classifier trước** (chỉ tốn ~10 - 15 phút GPU, mở khóa trực tiếp bản demo bảo vệ), còn YOLO `640×640` lưu checkpoint mỗi 5 epoch lên Drive để có thể resume trên tài khoản Colab dự phòng.

### 2. Chuyển giao sang Tuần 8 và bảo vệ ở Tuần 9
- **Tuần 8 (09/12 - 15/12/2026):** Tham gia buổi hướng dẫn trình bày báo cáo và slide ngày **09/12**; đóng gói hộp bảo vệ chống rung gắn ghi-đông, thử nghiệm thực tế ngoài trời khô và quay video demo 1 - 2 phút; kiểm tra sửa lỗi toàn hệ thống; hoàn thiện **Báo cáo đồ án** (~40 - 50 trang Word/PDF), **Slide thuyết trình** và đóng gói mã nguồn.
- **Tuần 9 (16/12/2026):** Báo cáo và bảo vệ nghiệm thu đồ án Đợt 1 trước giảng viên (tính điểm cuối kỳ), trình diễn trực tiếp thiết bị `ESP32-S3-CAM` + OLED/LED/Buzzer và trả lời vấn đáp.
