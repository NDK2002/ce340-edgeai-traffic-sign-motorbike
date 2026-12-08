# Bảng truy vết số liệu AI – TinyML – Nhúng (`[H11]`)

- **Phụ trách đối chiếu:** Trần Hoàng Hôn (`26410046` — Trưởng nhóm)
- **Mốc cập nhật:** 08/12/2026 (sau PR #15–#18)
- **Nguyên tắc:** Mọi số liệu đưa vào [`Báo cáo Đồ án CE340 Nhóm 007.docx`](./B%C3%A1o%20c%C3%A1o%20%C4%90%E1%BB%93%20%C3%A1n%20CE340%20Nh%C3%B3m%20007.docx) và [`Slide Báo cáo Đồ án CE340 Nhóm 007.pptx`](./Slide%20B%C3%A1o%20c%C3%A1o%20%C4%90%E1%BB%93%20%C3%A1n%20CE340%20Nh%C3%B3m%20007.pptx) phải truy được về tệp nguồn, tập đánh giá, ngày đo và người cung cấp. Không gộp số liệu mock, số liệu crop hoặc số liệu host với số đo thực tế trên bo ESP32-S3.

---

## 1. Số liệu đã xác minh trong repo (đến 08/12/2026)

### 1.1 Dữ liệu (`[K1]`, `[K4]`, PR #13, PR #18)

| Hạng mục / Chỉ số | Giá trị xác nhận | Phạm vi / Điều kiện | Tệp nguồn trong repo | Ngày chốt | Người cung cấp | Trạng thái |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| **Dataset v3** (10 lớp hiện hành) | `3.275` ảnh / `4.177` biển / `349` cụm cảnh (`2.293` train / `655` val / `327` test) | Chia 70/20/10 theo nhóm cảnh (seed `42`); bỏ `R.301a`, `W.209`; giữ `P.111` ở lớp 4 | [`01_dataset/dataset_summary.md`](../01_dataset/dataset_summary.md), [`01_dataset/classes.yaml`](../01_dataset/classes.yaml) | 06–07/12/2026 | Nguyễn Duy Khang | **Đã xác minh** *(ảnh thật lưu Drive; Issue #19 đang mở cho `P.104`/`P.111`)* |
| **ROI Crop v2** (`ce340_roi_cls_v2`) | `5.977` crop `128×128` (`4.154` train / `1.221` val / `602` test) | `11` lớp (`10` biển + `10_background`: `998` `other_sign` + `995` `scene`); bỏ `193` biển `< 12 px` | [`01_dataset/README.md`](../01_dataset/README.md) | 06/12/2026 | Nguyễn Duy Khang | **Đã xác minh tài liệu** *(gói `.zip` v2 lưu trên Drive, chưa có bản cục bộ)* |
| **Dataset v2** (lịch sử 12 lớp) | `3.295` ảnh / `4.195` biển / `335` cụm cảnh (`2.307` / `659` / `329`) | Chỉ dùng cho benchmark Tuần 6 (lớp `5` `0` mẫu; lớp `10` chỉ `18` bbox ở train) | [`week6_ai_real_report.md`](./week6_ai_real_report.md) | 30/11/2026 | Nguyễn Duy Khang | **Đã xác minh (Lịch sử)** |
| **ROI Crop v1** (`ce340_roi_cls_v1`) | `6.004` crop `128×128` (`4.166` / `1.238` / `600`) | `13` lớp lịch sử từ Dataset v2 (`4.002` biển + `2.002` nền) | [`01_dataset/README.md`](../01_dataset/README.md), `01_dataset/ce340_roi_cls_v1.zip` | 03/12/2026 | Nguyễn Duy Khang | **Đã xác minh (Lịch sử)** |

### 1.2 Mô hình AI (`[T5]`, `[T6-PR]`, `[T8]`, PR #15, PR #16)

| Chỉ số | Giá trị xác nhận | Tập đánh giá / Ngưỡng | Model / Checkpoint | Tệp nguồn trong repo | Ngày đo | Người cung cấp | Trạng thái |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| **YOLOv5u-nano 320ft** (clean val) | P `0,6513` \| R `0,4612` \| F1 `0,5196` \| mAP@0.5 **`49,06%`** \| mAP@0.5:0.95 `37,94%` | Dataset v2 val (`659` ảnh, 10 lớp có GT), `conf=0,319` | `yolov5u-nano-320ft/best.pt` (gói `Week6_T5_T6`) | [`benchmark_real_summary.csv`](../03_models_benchmark/week6_detection/benchmark_real_summary.csv), [`week6_ai_real_report.md`](./week6_ai_real_report.md) | 01–05/12/2026 | Phạm Thành Trung | **Đã xác minh** *(chưa đạt mục tiêu 75%)* |
| **YOLOv5u-nano 320ft** (clean test & 4 weather) | Clean test: **`34,90%`** (F1 `0,3452`); Rain `16,74%`, Blur `21,15%`, Occl `21,29%`, Night `16,34%` | Dataset v2 test (`329` ảnh/tập), `conf=0,319` chọn từ val | `yolov5u-nano-320ft/best.pt` | [`test_weather_yolov5u_nano_320ft.csv`](../03_models_benchmark/week6_detection/test_weather_yolov5u_nano_320ft.csv), [`week6_ai_real_report.md`](./week6_ai_real_report.md) | 01–05/12/2026 | Phạm Thành Trung | **Đã xác minh** |
| **YOLOv8n** (`160×160`) | Val mAP@0.5 `35,73%` (F1 `0,3962`, `conf=0,236`); Test clean `18,84%`; Weather `9,43%–15,22%` | Dataset v2 val/test | `yolov8n/best.pt` (gói `Week6_T5_T6`) | [`benchmark_real_summary.csv`](../03_models_benchmark/week6_detection/benchmark_real_summary.csv) | 01–05/12/2026 | Phạm Thành Trung | **Đã xác minh** |
| **YOLOv5u-nano** (`160×160`) | Val mAP@0.5 `38,39%` (F1 `0,4202`, `conf=0,189`); Test clean `16,86%`; Weather `7,62%–14,90%` | Dataset v2 val/test | `yolov5u-nano/best.pt` (gói `Week6_T5_T6`) | [`benchmark_real_summary.csv`](../03_models_benchmark/week6_detection/benchmark_real_summary.csv) | 01–05/12/2026 | Phạm Thành Trung | **Đã xác minh** |
| **MobileNetV2-SSD** (`α=0,35, 160×160`, FP32/INT8 host) | Val mAP@0.5 `11,52%` (`conf=0,144`); Test clean FP32 `2,29%`, INT8 `2,25%` (`-0,04` điểm %) | Dataset v2 val/test & 4 weather | `ssd035/mobilenetv2_ssd.keras`, `traffic_sign_model_int8.tflite` | [`benchmark_comparison_report.csv`](../03_models_benchmark/comparison/benchmark_comparison_report.csv) | 01–05/12/2026 | Phạm Thành Trung | **Đã xác minh** |
| **ROI Classifier v1** (tham chiếu 13 lớp) | Val (`1.238`): Top-1 `86,75%` / F1 `83,35%`; Test (`600` raw): Top-1 `80,00%` / F1 `77,76%`; Test `@0,6`: `80,50%` / `77,66%` | `ce340_roi_cls_v1` (trên crop sẵn, 11 lớp có mẫu) | `roi_classifier_context_balanced` (`MobileNetV2 α=0,50, 128×128`, `week7_roi_optimized_handoff.zip`) | [`roi_classifier_report.md`](../03_models_benchmark/roi_classifier/roi_classifier_report.md), [`roi_classifier_metrics.json`](../03_models_benchmark/roi_classifier/roi_classifier_metrics.json), [`roi_hard_background_report.md`](../03_models_benchmark/roi_experiments/hard_background/roi_hard_background_report.md) | 06/12/2026 | Phạm Thành Trung | **Đã xác minh (Lịch sử v1)** *(cần train lại 11 lớp v2; chưa đạt 85%)* |
| **Proposal ROI màu** (`roi_proposals.h`) | Recall@IoU≥0,5 (tối đa 3 vùng): **`6,69%`**; có crop dùng được: `11,50%` (góc phải cố định: `0,70%`) | Dataset v2 val (`659` ảnh, `852` biển, resize `640×480`) | `src/roi_proposals.h` (chạy trên host C++) | [`roi_localization_plan.md`](../05_firmware_esp32s3/traffic_sign_alert/roi_localization_plan.md), [`roi_proposal_metrics_val.json`](../03_models_benchmark/roi_localization/roi_proposal_metrics_val.json) | 06/12/2026 | Trung / Duy | **Đã xác minh** *(không đạt để dùng ngoài đường)* |

### 1.3 TinyML & Phần cứng thật ESP32-S3-CAM (`[S5]`, `[D5]`, `[D6]`, PR #17)

| Chỉ số | Giá trị xác nhận | Thiết bị / Điều kiện đo | Model / Firmware | Tệp nguồn trong repo | Ngày đo | Người cung cấp | Trạng thái |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| **Kích thước & Ops SSD INT8** | `.keras` `7.109.396 B` (`6.943 KB`) → `.tflite` `1.935.136 B` (`1.889,8 KB` / `1,85 MB`), giảm **`72,78%`**, `6` ops chuẩn (`0` unsupported) | Converter `TFLITE_BUILTINS_INT8`, `150` ảnh calib từ train | `mobilenetv2_ssd.keras` → `traffic_sign_model_int8.tflite` (`sha256: 8aab8e5c...`) | [`traffic_sign_model_int8.json`](../04_tinyml_optimization/traffic_sign_model_int8.json), [`week6_ai_real_report.md`](./week6_ai_real_report.md) | 01–05/12/2026 | Trung / Sơn | **Cần đồng bộ JSON** *(bo đã chạy ở `[D6]` nhưng `tflm_device_verified` vẫn là `false`)* |
| **Đo SSD INT8 trên bo thật `[D6]`** | Tensor Arena **`657,3 KB`** (PSRAM), `Invoke()` rỗng **`719,0 ms`**; Pipeline B (QVGA ROI 160): **`767,1 ms` (`1,3 FPS`)**; Pipeline C (VGA ROI 160): **`815,9 ms` (`1,2 FPS`)** | `ESP32-S3-CAM N16R8` + `OV3660`, nguồn USB MacBook | `mock_inference_test` + `traffic_sign_model_int8.h` (SSD 1,85 MB) | [`d6_2026-12-04_ssd.md`](../05_firmware_esp32s3/mock_inference_test/results/d6_2026-12-04_ssd.md), [`bench_2026-12-04_ssd_soak30m_report.md`](../05_firmware_esp32s3/mock_inference_test/results/bench_2026-12-04_ssd_soak30m_report.md) | 04/12/2026 | Vũ Văn Duy | **Đã xác minh** *(không đạt `< 150 ms`; chưa đo dòng `mA`)* |
| **Soak test 30 phút SSD INT8 `[D6]`** | `180` mốc đo (phương án B): giữ **`1,3 FPS`**, nhiệt độ `38,8–39,8 °C`, PSRAM trống min `7.142 KB`, **`0` lỗi, `0` reset** | `ESP32-S3-CAM N16R8`, env `soak` (`CE340_SOAK_CFG = 1`) | `mock_inference_test` (soak) + SSD INT8 | [`bench_2026-12-04_ssd_soak30m.csv`](../05_firmware_esp32s3/mock_inference_test/results/bench_2026-12-04_ssd_soak30m.csv), [`d6_2026-12-04_ssd.md`](../05_firmware_esp32s3/mock_inference_test/results/d6_2026-12-04_ssd.md) | 04/12/2026 | Vũ Văn Duy | **Đã xác minh** |
| **Kiểm tra ngoại vi & pipeline mẫu `[D5]`** | Flash `16 MB`, PSRAM `8 MB`, `OV3660`, `OLED 0x3C`, microSD `~1,7 MB/s`; model giả: QVGA ROI `86,2 ms` (`11,6 FPS`), VGA ROI `177,9 ms` (`5,6 FPS`) | `ESP32-S3-CAM N16R8` + mạch breadboard đầy đủ | `peripherals_test` (`[H2]`) + `mock_inference_test` / `traffic_sign_alert` | [`smoke_2026-11-28.md`](../05_firmware_esp32s3/mock_inference_test/results/smoke_2026-11-28.md) | 28–29/11/2026 | Vũ Văn Duy / Trần Hoàng Hôn | **Đã xác minh (Model giả)** |

---

## 2. Các hạng mục CHƯA XÁC MINH / thiếu bằng chứng (chờ cập nhật Tuần 8)

> **Lưu ý cho các thành viên:** Các mục dưới đây **chưa được phép điền số ước lượng** vào Báo cáo Đồ án hoặc Slide cho đến khi có tệp log/CSV/JSON nguồn hợp lệ.

| Hạng mục / Chỉ số thiếu nguồn | Hiện trạng 08/12/2026 | Vị trí đang để trống / chờ | Người cần cung cấp | Hạn hoàn thành |
| :--- | :--- | :--- | :---: | :---: |
| **Dòng tiêu thụ (`mA`) trên bo thật** | Chưa đo do chưa có USB tester khi chạy `[D6]` | Bảng 4.2 Báo cáo Đồ án, [`quantization_tradeoff_report.md`](../04_tinyml_optimization/quantization_tradeoff_report.md) | **Vũ Văn Duy** (`[D8]`) | 10–13/12 |
| **ROI Classifier 11 lớp FP32 (`v2`)** | Chỉ mới có bản `v1` 13 lớp; chưa có checkpoint/metrics 11 lớp trên `ce340_roi_cls_v2` | Bảng 4.1 Báo cáo Đồ án (`[CẬP NHẬT]`), Slide 10 | **Phạm Thành Trung** (`[T9]`) | 09–10/12 |
| **ROI Classifier 11 lớp INT8** (`.tflite`, `.h`, ops, sai lệch val) | Chưa có tệp model hoặc báo cáo so sánh FP32/INT8 trên validation | `04_tinyml_optimization/traffic_sign_model_int8.*`, Bảng 4.2 | **Hoàng Cao Sơn** (`[S8]`) | 10–12/12 |
| **Đo bo thật ROI Classifier 11 lớp INT8** (Arena, Latency, FPS, Soak 30 phút) | Chờ `.h` từ `[S8]` để nạp bo và xuất `bench_report.py` | Bảng 4.2 Báo cáo Đồ án, Slide 11–12 | **Vũ Văn Duy** (`[D8]`) | 10–13/12 |
| **Structured Pruning 20%–40% & Pareto** | Bảng trong `quantization_tradeoff_report.md` vẫn là `*TBD*`; chưa có `pareto_tradeoff.png` / `pareto_summary.json` | [`quantization_tradeoff_report.md`](../04_tinyml_optimization/quantization_tradeoff_report.md), Bảng 4.2 | **Hoàng Cao Sơn** (`[S6]`) | 09–13/12 |
| **Đồng bộ cờ `tflm_device_verified`** | File [`traffic_sign_model_int8.json`](../04_tinyml_optimization/traffic_sign_model_int8.json) vẫn để `false` dù `[D6]` đã chạy thật | `04_tinyml_optimization/traffic_sign_model_int8.json` | **Hoàng Cao Sơn** (`[S5]`) | 09/12 |
| **YOLO `640×640` (`[T7]`/`[T9]`)** (clean + 4 weather) | Chưa thấy checkpoint/CSV trong repo (tùy chọn sau ROI 11 lớp; nếu không kịp thì khóa mốc GPU tại `320ft`) | Bảng 4.1 Báo cáo Đồ án (`[CẬP NHẬT]`), Slide 10 | **Phạm Thành Trung** (`[T9]`) | 10–11/12 |
| **Xác minh `P.104` / `P.111` (Issue #19)** | Đang mở Issue #19 để tách độ chính xác riêng trên ảnh `P.104` | Issue #19, [`01_dataset/dataset_summary.md`](../01_dataset/dataset_summary.md) | **Nguyễn Duy Khang** (`[K5]`) | 09–10/12 |
| **Kết quả demo cảnh báo (`CSV,alert`, video, ảnh hộp/OLED)** | Chưa có log chạy video demo bàn test / ảnh chụp nguyên mẫu hoàn chỉnh | Mục 4.2 (`P205`) Báo cáo Đồ án, Slide 12 | **Vũ Văn Duy** + **Trần Hoàng Hôn** | 13–14/12 |
