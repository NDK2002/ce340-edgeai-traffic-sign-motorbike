# Kế hoạch thực hiện Đồ án Tuần 7 (02/12 - 08/12/2026)

Môn: **Trí tuệ nhân tạo cho Hệ thống nhúng (CE340.G12.LT.TTNT)** - **Nhóm 007**  
Trạng thái (cập nhật 08/12/2026): Đã tiếp nhận và kiểm tra toàn vẹn gói bàn giao `Week6_T5_T6` (295/295 SHA256); PR #15, PR #16, PR #17, PR #18 và các hạng mục dữ liệu `[K3]`, `[K4]` đã merge. ROI Classifier tham chiếu (13 lớp trên `v1`) đạt val 86,75% Top-1 / 83,35% Macro-F1; test 80,00% / 77,76% trên crop, chưa đạt mục tiêu 85% và cần train lại bản 11 lớp trên `ce340_roi_cls_v2`. PR #17 bổ sung kết quả `[D6]`: SSD INT8 chạy trên ESP32-S3, pipeline B khoảng 767 ms/khung, 1,3 FPS và soak 30 phút không ghi nhận lỗi/reset; chưa đo mA. `Báo cáo Tuần 7 CE340.docx` đã được cập nhật số liệu xác nhận đến 08/12 (cần xuất PDF nộp). Chưa có minh chứng trong repo cho YOLO 640, bản ROI Classifier 11 lớp, Full INT8 của ROI Classifier, kết quả classifier trên bo hoặc Pareto pruning; các việc này chuyển tiếp sang Tuần 8.

Cập nhật 06/12/2026 (chốt danh mục lớp): bỏ lớp `R.301a` (đi thẳng, 0 mẫu) và `W.209` (đèn tín hiệu, 18 biển từ 1 cảnh, val/test trống) → **10 lớp biển**, đánh số lại `0..9` trong `01_dataset/classes.yaml`; giữ `P.111` trong lớp 4 `cam_xe_mo_to` cùng `P.104`. Đã dựng lại **Dataset v3** (3.275 ảnh) và **ROI Crop v2** (`ce340_roi_cls_v2.zip`, 11 lớp = 10 biển + `10_background`); firmware đổi sang 10 lớp. Các việc `[T8]`, `[S7]`, `[D7]` dùng đầu ra **`[1, 11]`**.

Tài liệu liên quan: [Đề cương chi tiết Đồ án CE340.md](./Đề%20cương%20chi%20tiết%20Đồ%20án%20CE340.md) | [Kế hoạch thực hiện Tuần 6.md](./Kế%20hoạch%20thực%20hiện%20Tuần%206.md) | [dataset_summary.md](./01_dataset/dataset_summary.md) | [quantization_tradeoff_report.md](./04_tinyml_optimization/quantization_tradeoff_report.md) | [bom_and_hardware_specs.md](./05_firmware_esp32s3/bom_and_hardware_specs.md) | [Issue #11](https://github.com/mrkiss-it/ce340-edgeai-traffic-sign-motorbike/issues/11)

## Cập nhật tiến độ đến 08/12/2026

Trạng thái dưới đây dựa trên nội dung đang có trong repo; thiếu artefact chỉ có nghĩa là **chưa có minh chứng được đồng bộ**, không khẳng định nhóm chưa làm trên Drive hoặc thiết bị khác.

| Hạng mục | Tiến độ có thể xác nhận |
| :--- | :--- |
| Bàn giao Tuần 6 và `[T6-PR]` | Gói bàn giao đã được kiểm tra 295/295 SHA256; PR #15 đã vào `main`. YOLOv5u-nano 320ft có benchmark trên 4 weather set, mAP@0.5 16,34–21,29% (329 ảnh/set, confidence 0,319 chọn từ validation). |
| Dữ liệu `[K3][K4]` | Đã hoàn tất phân tích thời tiết và bộ ROI 13 lớp; PR #14/#13 đã merge, 38/38 test pass. Gói ROI có 6.004 crop 128×128. Lớp 5 chưa có mẫu; lớp 10 có 18 mẫu train, không có val/test → 06/12 đã chốt bỏ 2 lớp này: Dataset v3 + ROI crop v2 (10 lớp biển + nền). |
| ROI Classifier `[T8]` | Bản tham chiếu MobileNetV2 α=0,50, 128×128: val 86,75% Top-1 / 83,35% Macro-F1; test 80,00% / 77,76%. Chưa đạt mục tiêu 85%. Với ngưỡng 0,6, test 80,50% / 77,66%; đây là thống kê trên crop, không phải tỷ lệ cảnh báo thực tế. Các thử nghiệm nền khó, chữ số tốc độ và temperature chưa cho lý do thay bản tham chiếu. |
| YOLO 640 `[T7]` | Chưa thấy checkpoint, benchmark clean/weather hoặc kết quả trong repo; chưa thể xác nhận hoàn thành. |
| TinyML `[S5][S6][S7]` | Có metadata SSD INT8 và script pruning; log `[D6]` ghi nhận SSD chạy trên bo nhưng metadata `tflm_device_verified` vẫn là `false` và cần đối chiếu/cập nhật. Bảng Pareto còn `*TBD*`; chưa có artefact classifier INT8. |
| Bo thật `[D6][D7]` | `[D6]` đã có log model SSD thật và soak 30 phút trên ESP32-S3 ([`d6_2026-12-04_ssd.md`](./05_firmware_esp32s3/mock_inference_test/results/d6_2026-12-04_ssd.md)): 1,3 FPS, không đạt < 150 ms. Chưa có kết quả classifier `[D7]`. |
| Báo cáo Tuần 7 | Đã cập nhật `06_reports_slides/Báo cáo Tuần 7 CE340.docx` ngày 08/12/2026 với số liệu thực tế (`[T6-PR]`, `[K3]`, `[K4]`, Dataset v3/ROI v2, `[T8]` ROI v1, `[D6]` SSD INT8 + soak 30 phút) và ghi rõ các mục chưa đo/chuyển Tuần 8; cần xuất PDF và xác nhận nộp đúng hạn. |

**Ưu tiên còn lại trước hạn 08/12:** đồng bộ kết quả thực nghiệm nếu đang lưu ngoài repo; ưu tiên xác nhận một luồng model chạy được trên bo, chốt số liệu TinyML có thể kiểm chứng, rồi sửa báo cáo Tuần 7 theo đúng bằng chứng. Không gộp kết quả classifier trên crop với khả năng tự tìm biển trong toàn khung hình: thử nghiệm định vị bằng màu hiện có chỉ đạt recall proposal 6,69% trên validation và chưa được xác nhận trên camera/bo thật.

Mục tiêu chính Tuần 7 (tuần nghỉ học làm đồ án, chuẩn bị bước sang Tuần 8 đóng gói demo và buổi hướng dẫn 09/12):
1. Thực nghiệm phần cứng thật với mô hình thật: nạp ngay `traffic_sign_model_int8.h` (SSD 1,85 MB) đo Tensor Arena, FPS, độ trễ, RAM/PSRAM, dòng điện (mA) và chạy **soak test 30 phút**, chốt phương án vận hành C (VGA crop) hay B (QVGA) (Duy, Hôn).
2. Hoàn tất nén TinyML & đánh đổi Pareto: xác nhận toán tử TFLM/ESP-NN, chạy Structured Pruning (20% - 40%) trên `mobilenetv2_ssd.keras` thật điền kín bảng đánh đổi, sau đó nén Full INT8 cho mô hình **ROI Classifier 11 lớp** (Sơn).
3. Nâng độ chính xác theo 2 nhánh song song: mở PR mã nguồn Tuần 6 + bổ sung weather cho `320ft`; chạy **Nhánh A** (`YOLOv5u-nano` / `YOLOv8n` ở `640×640` từ pretrained COCO + trộn ảnh thời tiết hướng tới mAP@0.5 >= 75%) và **Nhánh B** (cắt bộ ROI crop 11 lớp từ Dataset v3, train `MobileNetV2` ROI Classifier `96×96`/`128×128` cho ESP32-S3) (Trung, Khang).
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
        T8["[T8] Trung (Nhánh B): Train MobileNetV2 ROI Classifier 11 lớp (batch=1)"]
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
    K34 -->|Dataset ROI 11 lớp| T8
    T6PR --> H9
    T7 --> H9
    T8 --> S7
    S7 -->|ROI Classifier .h ~0.6 MB| D7
    D6 --> D7
    D7 --> BR7
    BR7 --> H9
    H9 --> H10
```

## II. Ma trận phụ thuộc và tiến độ (cập nhật 08/12/2026)

| Thành viên | MSSV | Đầu việc làm ngay (02/12 - 04/12) | Đầu việc phụ thuộc (04/12 - 07/12) | Đầu ra cho bước sau | Trạng thái (08/12/2026) |
| :--- | :---: | :--- | :--- | :--- | :--- |
| Trần Hoàng Hôn (Trưởng nhóm, ngoại vi) | `26410046` | `[H9]`: rà soát PR Tuần 6 của Trung, dọn tệp `.zip` lớn khỏi repo, đóng Issue cũ | `[H9]`: đối chiếu chéo số liệu thật AI vs TinyML vs Nhúng; `[H10]`: lập Báo cáo Tuần 7 & khung Slide | Bảo đảm `main` sạch, đồng bộ số liệu và sẵn sàng cho buổi hướng dẫn 09/12 | PR #13–#18 đã vào `main`; gói bàn giao Tuần 6 được kiểm tra; đã mở Issue #19 xác minh `P.104`/`P.111`. Đã cập nhật `Báo cáo Tuần 7 CE340.docx` và bảng tiến độ Excel (08/12); cần xuất PDF nộp trước 23h59. |
| Nguyễn Duy Khang (Dữ liệu và tăng cường ảnh) | `26410055` | `[K3]`: hoàn thiện `weather_test_analysis.md`; `[K4]`: cắt bộ **ROI Crop 13 lớp** từ Dataset v2 + ảnh nền | Rà soát nhãn lớp `cam_quay_dau` và kiểm tra bổ sung lớp 5, lớp 10 (nếu có nguồn sạch) | Cung cấp tập ROI Crop 13 lớp không rò rỉ frame cho `[T8]` | **Đã xong phần chính `[K3]` & `[K4]`:** đã merge PR #14, PR #13 (`38/38` test pass) và bàn giao `ce340_roi_cls_v1.zip` (`6.004` crop `128×128`); lớp 5 vẫn `0` mẫu, lớp 10 có `18` mẫu ở `train`. Ngày 06/12 chốt 10 lớp biển: dựng lại Dataset v3 (3.275 ảnh, 10/10 lớp có mẫu ở cả 3 split) và `ce340_roi_cls_v2` (5.977 crop, 11 lớp). |
| Phạm Thành Trung (Huấn luyện và benchmark) | `26410141` | `[T6-PR]`: mở PR code/báo cáo Tuần 6 & bổ sung weather cho `320ft`; `[T7]`: chạy YOLO `640×640` | `[T8]`: MobileNetV2 ROI 128×128 `alpha=0.50`, batch 1; thử tăng cường nền/tốc độ chỉ từ train | Cung cấp bảng mAP (`[T7]`) và weights ROI Classifier cho `[S7]` | `[T6-PR]` đã merge; benchmark 320ft đủ 4 weather set (mAP@0.5 16,34–21,29%). `[T8]` có model/report; kết quả test 80,00% / 77,76%, chưa đạt mục tiêu 85%. Thử nghiệm tiếp chưa thay bản tham chiếu; model này là 13 lớp (bộ crop v1), cần train lại 11 lớp trên `ce340_roi_cls_v2`. `[T7]` YOLO 640 chưa có minh chứng trong repo. |
| Hoàng Cao Sơn (Tối ưu hóa TinyML) | `25730061` | `[S5]`: xác nhận SSD INT8/TFLM; `[S6]`: chạy Pruning 20% - 40% & Pareto trên `mobilenetv2_ssd.keras` thật | `[S7]`: nén Full INT8 ROI Classifier sau `[T8]` | Điền số liệu kiểm chứng vào `quantization_tradeoff_report.md` và bàn giao classifier `.h` cho `[D7]` | `[D6]` đã ghi nhận SSD INT8 chạy trên bo; cần đối chiếu metadata xác minh thiết bị. Chưa thấy kết quả pruning/Pareto hoặc classifier INT8 trong repo. |
| Vũ Văn Duy (Nhúng và thực nghiệm) | `26410031` | `[D6]`: nạp SSD INT8, đo Arena/FPS/mA và chạy **soak test 30 phút** | `[D7]`: nạp ROI Classifier INT8 và kiểm thử trên bàn | Cung cấp `bench.csv`, bảng/biểu đồ `bench_report.py`, chốt cấu hình và chuẩn bị hộp gắn xe | `[D6]` xong 04/12: SSD035 arena 657 KB (PSRAM), 719 ms/`Invoke`, pipeline B 1,3 FPS, soak 30 phút 0 lỗi, chốt B. Chưa đo mA. Xem [`d6_2026-12-04_ssd.md`](./05_firmware_esp32s3/mock_inference_test/results/d6_2026-12-04_ssd.md). `[D7]` chờ classifier INT8 `.h` từ `[S7]`. |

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
| `[T7]` (03/12 - 05/12) | **Nhánh A (GPU Detection):** Train lại `YOLOv5u-nano` / `YOLOv8n` từ pretrained COCO gốc ở `imgsz = 640` trên Colab GPU | Checkpoint `best.pt`/`best.onnx` (`batch = 1`) trên Drive; bảng so sánh cập nhật trong `03_models_benchmark/week6_detection/benchmark_real_summary.csv` (clean + 4 weather). | Tắt `erasing = 0.0`, `fliplr = 0.0`, `flipud = 0.0`, bật `cos_lr = True`, `scale = 0.25`, trộn 30% - 50% ảnh thời tiết; cải thiện mạnh so với mốc 49,06% val / 34,90% test (hướng tới >= 75% trên các lớp có mẫu). |
| `[T8]` (05/12 - 06/12) | **Nhánh B (ESP32-S3 P1):** Huấn luyện `MobileNetV2` ROI Classifier 11 lớp (`alpha = 0,35` hoặc `0,50`, `96×96` / `128×128`) | `mobilenetv2_roi_cls.keras` và `saved_model/` (`batch = 1`, đầu vào `[-1, 1]`, đầu ra `[1, 11]`) trên Drive + báo cáo Accuracy/Macro-F1 và confusion matrix trên val/test. | Đạt Top-1 Accuracy / Macro-F1 >= 85% trên các lớp có mẫu, tỷ lệ báo nhầm nền `background` thấp; xuất tĩnh `batch = 1` sẵn sàng cho `[S7]`. |

> Cập nhật thử nghiệm T8 ngày 06/12: ứng viên thêm chữ số tổng hợp đạt raw test 80,33% Top-1 / 79,39% Macro-F1; lớp tốc độ 50 đúng 13/43 thay vì 6/43. Sau ngưỡng 0,6, accuracy/F1 giảm so với bản tham chiếu nên **chưa thay bản tham chiếu và chưa áp dụng các ngưỡng mới**. Gói riêng tại `runs/week7_roi_speed_candidate_20261206/week7_roi_speed_candidate.zip`; xem `03_models_benchmark/roi_experiments/speed_curriculum/roi_speed_optimization_report.md` để đối chiếu đánh đổi. Chưa INT8/chưa thử trên bo.

> Thử tiếp với 382 crop nền khó đã rà từ train: fine-tune backbone và train riêng head đều chưa vượt validation của bản tham chiếu sau cùng ngưỡng 0,6. Hiệu chỉnh temperature cũng giảm F1 test do bỏ sót thêm biển, nên giữ nguyên weights/policy; xem `03_models_benchmark/roi_experiments/hard_background/roi_hard_background_report.md`. Chưa có model mới được xác nhận để thay gói tham chiếu.

### 4. Hoàng Cao Sơn (`25730061`) - Tối ưu hóa TinyML

| Mã CV và hạn | Công việc | Sản phẩm bàn giao | Tiêu chí kiểm tra |
| :--- | :--- | :--- | :--- |
| `[S5]` (02/12 - 03/12) | Xác nhận chéo gói `int8/traffic_sign_model_int8.h` (SSD) của Trung và đồng bộ metadata vào repo | PR cập nhật `04_tinyml_optimization/traffic_sign_model_int8.json` (và lưu vết SHA256/ops TFLM). | Xác nhận 100% toán tử thuộc tập hỗ trợ `tflite-micro` / `ESP-NN`, nén >= 70% so với FP32, kích thước nạp vừa phân vùng App 6 MB. |
| `[S6]` (03/12 - 05/12) | Chạy `prune_and_tradeoff.py` khảo sát Structured Pruning (20%, 30%, 40%) + phân tích Pareto trên `mobilenetv2_ssd.keras` thật | Biểu đồ `04_tinyml_optimization/pareto_tradeoff.png`, `pareto_summary.json`, bảng số liệu thật đầy đủ trong `04_tinyml_optimization/quantization_tradeoff_report.md`. | Điền kín toàn bộ cột thực nghiệm (Size, Tỷ lệ nén, mAP, Δ mAP, Latency ESP32, FPS, Arena KB, Dòng mA) thay thế các ô `*TBD*`. |
| `[S7]` (06/12 - 07/12) | Nén Full INT8 cho `MobileNetV2` ROI Classifier 11 lớp từ `[T8]` và xuất C-array bàn giao cho Duy | `traffic_sign_model_int8.tflite` (~0,5 - 0,8 MB), `traffic_sign_model_int8.h` (`alignas(16)`) và `.json` trên Drive/PR. | Giảm dung lượng >= 70% so với FP32, suy giảm Accuracy/F1 <= 2% - 3%, đầu ra tĩnh `[1, 11]` kiểu `int8`, 100% ops chuẩn ESP-NN. |

### 5. Vũ Văn Duy (`26410031`) - Phần cứng và thực nghiệm

| Mã CV và hạn | Công việc | Sản phẩm bàn giao | Tiêu chí kiểm tra |
| :--- | :--- | :--- | :--- |
| `[D6]` (02/12 - 05/12) | Nạp ngay `traffic_sign_model_int8.h` (SSD 1,85 MB) lên `ESP32-S3-CAM N16R8`, đo hiệu năng và chạy **soak test 30 phút** | Log `bench_ssd_soak30m.csv`, báo cáo/biểu đồ sinh từ `05_firmware_esp32s3/tools/bench_report.py`, ảnh/số đo dòng điện USB tester (mA), nhiệt độ chip và Tensor Arena thực tế. | Chạy liên tục >= 30 phút không crash, không rò rỉ RAM/PSRAM; ghi rõ kết quả phương án C (VGA crop) so với B (QVGA) để chốt cấu hình đạt latency < 150 ms. |
| `[D7]` (06/12 - 08/12) | Thay thế `traffic_sign_model_int8.h` bằng bản **ROI Classifier 11 lớp** từ `[S7]`, đo lại hiệu năng và kiểm thử nhận diện biển thật trên bàn | Log `bench_roi_cls.csv`, kết quả nhận diện biển in/màn hình thực tế (OLED + LED + Buzzer sau 3 khung liên tiếp, nút Mute), danh sách vật tư/bản vẽ sơ bộ hộp bảo vệ gắn ghi-đông. | `model_output.h` tự nhận layout `classifier` `[1, 13]` không cần sửa decoder; đạt >= 5 - 10 FPS, độ trễ < 150 ms; cảnh báo đúng biển và ít báo nhầm nền. |

## IV. Lịch trình thực hiện trong Tuần 7

Lịch dưới đây là kế hoạch ban đầu; trạng thái thực tế được tổng hợp ở mục II. Các công việc trong lịch không được xem là đã hoàn thành nếu chưa có minh chứng tương ứng.

| Ngày | Công việc chính |
| :--- | :--- |
| Thứ Tư (02/12) | `[H9]` Phản hồi Issue #11, chốt phương án 2 nhánh; `[T6-PR]` mở PR code Tuần 6; `[S5]` xác nhận SSD INT8; `[D6]` nạp thử SSD INT8 lên bo ESP32-S3 |
| Thứ Năm (03/12) | `[T6-PR]` Bổ sung weather test cho `320ft`; `[T7]` chạy train YOLO `640×640` trên Colab; `[K3]` xong `weather_test_analysis.md`; `[K4]` viết & chạy script cắt ROI Crop 13 lớp; `[D6]` đo Arena/FPS/mA |
| Thứ Sáu (04/12) | `[K4]` Bàn giao bộ ROI Crop 13 lớp lên Drive; `[S6]` chạy Structured Pruning 20% - 40% trên `mobilenetv2_ssd.keras`; `[D6]` chạy **soak test 30 phút** và xuất `bench_report.py` |
| Thứ Bảy (05/12) | `[T7]` Chốt benchmark YOLO `640×640` (clean + 4 weather); `[T8]` huấn luyện `MobileNetV2` ROI Classifier 11 lớp; `[S6]` tổng hợp biểu đồ Pareto và cập nhật `quantization_tradeoff_report.md` |
| Chủ Nhật (06/12) | `[T8]` Bàn giao weights ROI Classifier (`batch = 1`); `[S7]` nén Full INT8 xuất `traffic_sign_model_int8.h` mới (~0,5 - 0,8 MB); `[D7]` nạp thử bản ROI Classifier lên bo thật |
| Thứ Hai (07/12) | `[D7]` Đo lại FPS/độ trễ/RAM/mA với ROI Classifier và quay clip kiểm thử bàn test; `[H9]` review PR cuối tuần, đối chiếu chéo toàn bộ bảng số liệu AI - TinyML - Nhúng |
| Thứ Ba (08/12) | `[H10]` Hoàn thiện & nộp **Báo cáo Tuần 7** (Word/PDF) trước 23h59; chuẩn bị danh sách câu hỏi và dàn ý Báo cáo đồ án / Slide cho buổi hướng dẫn ngày **09/12** |

## V. Danh mục kiểm tra nghiệm thu Tuần 7

- [ ] **1. Phần cứng thật & thực nghiệm (`[D6]`, `[D7]`):**
  - [x] Đã nạp `traffic_sign_model_int8.h` (SSD 1,85 MB) chạy thành công trên `ESP32-S3-CAM N16R8`, xác nhận `AllocateTensors()` và đo đủ Tensor Arena, FPS, latency (ms), SRAM/PSRAM. *Dòng điện (mA) chưa đo do chưa có USB tester.*
  - [x] Hoàn thành **soak test 30 phút** không crash, không tràn bộ nhớ; xuất bảng Markdown và biểu đồ từ `bench_report.py`.
  - [ ] Nạp bản **ROI Classifier 11 lớp INT8**, tự nhận layout `classifier` qua `model_output.h`, đạt >= 5 - 10 FPS, độ trễ < 150 ms và nhận diện ổn định trên bàn test.
- [ ] **2. Tối ưu hóa TinyML & Pareto (`[S5]`, `[S6]`, `[S7]`):**
  - [ ] Hoàn tất bảng thực nghiệm thật (hết ô `*TBD*`) và biểu đồ `pareto_tradeoff.png` cho FP32, INT8 và Structured Pruning 20% - 40%.
  - [ ] Xuất `traffic_sign_model_int8.h` (ROI Classifier, `alignas(16)`) nén >= 70%, suy giảm Accuracy/F1 <= 3,0%, 100% ops hỗ trợ TFLM / ESP-NN.
- [x] **3. Dữ liệu và huấn luyện đã có kết quả (`[T6-PR]`, `[K3]`, `[K4]`, `[T8]`):**
  - [x] PR #15 đã merge; benchmark 320ft có đủ 4 weather set; phân tích thời tiết và bộ ROI 13 lớp đã bàn giao.
  - [x] ROI Classifier đã được huấn luyện và có report validation/test; kết quả test là 80,00% Top-1 / 77,76% Macro-F1, dưới mục tiêu 85%.
  - [x] Chốt 10 lớp biển (06/12): Dataset v3 và `ce340_roi_cls_v2` (11 lớp); model ROI 13 lớp ở trên cần train lại trên bộ mới.
- [ ] **4. Việc còn mở về mô hình (`[T7]`):** chưa có kết quả YOLO 640 clean/weather được đồng bộ để xác nhận.
- [ ] **5. Quản trị & Báo cáo Tuần 7 (`[H9]`, `[H10]`):**
  - [x] Đã cập nhật `Báo cáo Tuần 7 CE340.docx` và bảng tiến độ Excel theo số liệu thực tế đến 08/12 (thay thế placeholder, ghi rõ các mục chuyển tiếp Tuần 8).
  - [ ] Xuất bản PDF Báo cáo Tuần 7, xác nhận nộp trước 23h59 ngày 08/12 và kiểm tra lại toàn bộ unit test/build PlatformIO trên bản phát hành cuối.

## VI. Rủi ro kỹ thuật và chuyển tiếp sang Tuần 8 - Tuần 9

### 1. Rủi ro kỹ thuật và phương án dự phòng
1. **Lớp 5 (`huong_di_thang`) và lớp 10 (`giao_nhau_den_tin_hieu`) không có đủ mẫu:** Đã xử lý ngày 06/12/2026: bỏ 2 lớp khỏi danh mục (còn 10 lớp biển, hai biển này thành mẫu âm của lớp nền). Báo cáo ghi rõ khác biệt so với Đề cương (12 → 10 lớp) ở phần hạn chế và hướng mở rộng. Lớp 4 gộp `P.104` + `P.111` (465/549 biển là `P.111`): khi train cân bằng mẫu `P.104`, khi đánh giá báo cáo riêng độ chính xác trên ảnh `P.104`.
2. **Độ trễ phương án C (VGA crop) với SSD vượt 150 ms trên ESP32-S3:** Chuyển ngay sang bản **ROI Classifier `96×96` INT8** (nhẹ hơn 2 - 3 lần) hoặc hạ khung thu về phương án **B (QVGA `320×240`)** để đảm bảo ngưỡng < 150 ms và >= 5 - 10 FPS.
3. **Hết quota GPU Colab khi chạy đồng thời YOLO `640×640` và ROI Classifier:** Ưu tiên chạy **ROI Classifier trước** (chỉ tốn ~10 - 15 phút GPU, mở khóa trực tiếp bản demo bảo vệ), còn YOLO `640×640` lưu checkpoint mỗi 5 epoch lên Drive để có thể resume trên tài khoản Colab dự phòng.

### 2. Chuyển giao sang Tuần 8 và bảo vệ ở Tuần 9
- **Tuần 8 (09/12 - 15/12/2026):** Tham gia buổi hướng dẫn trình bày báo cáo và slide ngày **09/12**; đóng gói hộp bảo vệ chống rung gắn ghi-đông, thử nghiệm thực tế ngoài trời khô và quay video demo 1 - 2 phút; kiểm tra sửa lỗi toàn hệ thống; hoàn thiện **Báo cáo đồ án** (~40 - 50 trang Word/PDF), **Slide thuyết trình** và đóng gói mã nguồn.
- **Tuần 9 (16/12/2026):** Báo cáo và bảo vệ nghiệm thu đồ án Đợt 1 trước giảng viên (tính điểm cuối kỳ), trình diễn trực tiếp thiết bị `ESP32-S3-CAM` + OLED/LED/Buzzer và trả lời vấn đáp.
