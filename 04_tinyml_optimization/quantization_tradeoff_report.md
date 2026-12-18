# Báo cáo phân tích tối ưu hóa TinyML: Quantization INT8 và Structured Pruning (`[S4]` / `[S6]`)

- **Dự án:** Nhận diện biển báo giao thông Việt Nam cho xe máy trên Edge AI (CE340 — Nhóm 007)
- **Phụ trách:** Hoàng Cao Sơn (`25730061`)
- **Phần cứng mục tiêu:** `ESP32-S3-CAM N16R8` (16 MB Flash, 8 MB OPI PSRAM, cảm biến `OV3660`, nhân tăng tốc vector `ESP-NN` qua `tflite-micro`)
- **Trạng thái (cập nhật 14/12/2026):** Đã hoàn thành khảo sát thực nghiệm **`[S6]`** trên `mobilenetv2_ssd.keras` thật (`α=0,35`, `160×160`, SHA-256 `87628033...` từ gói `ce340_week6_real_handoff.zip`) và `Dataset v2` (`val` 659 ảnh, `test` 329 ảnh, cố định ngưỡng `conf=0,144`), tổng hợp với số đo bo thật **`[D6]`** (`04/12/2026`, SHA-256 `8aab8e5c...`). Cột dòng điện (`mA`) trên bo ghi `N/A` do chưa đo (chưa có USB tester); bản **ROI Classifier 11 lớp INT8 (`[S8]`)** đã hoàn thành nén Full INT8 và được Duy đo thật trên ESP32-S3 ngày `12/12/2026` (`[D8]-2`, trước PR #32 — xem chi tiết tại [`roi_int8_validation_report.md`](./roi_int8_validation_report.md) và [`roi_classifier_model_int8.json`](./roi_classifier_model_int8.json)).

> **Kết luận ngắn (đọc trước):**
> - Mô hình **SSD** dùng trong báo cáo này chỉ đạt **mAP@0.5 test `2,29%`** (val `11,52%`), tức là phát hiện gần như không hoạt động. Vì vậy các so sánh FP32/INT8 và pruning trên SSD **chỉ cho biết quy trình nén chạy đúng và mô hình nạp được lên bo**, **không dùng để kết luận "INT8 giữ nguyên độ chính xác"**. Kết luận về độ chính xác sau INT8 lấy từ **ROI Classifier** ([`roi_int8_validation_report.md`](./roi_int8_validation_report.md), mục 2a).
> - **Pruning chưa thành công.** Phép thử là *masking* một lần theo L1-norm (đặt filter về 0), **chưa thu hẹp kênh vật lý và chưa fine-tune**: kích thước file không đổi, mAP rơi về gần 0. Không có mô hình pruned nào được nạp lên bo.

## 1. Cấu hình lượng tử hóa Full Integer (PTQ INT8)

Quy trình lượng tử hóa được cài đặt tại [`04_tinyml_optimization/quantize_real_model.py`](./quantize_real_model.py):

- **Chế độ lượng tử hóa:** Full Integer Quantization (`TFLITE_BUILTINS_INT8`), toàn bộ trọng số, kích hoạt, đầu vào và đầu ra đều dùng kiểu `int8`.
- **Dữ liệu hiệu chuẩn:** 150 ảnh thực tế lấy từ tập `train` (không dùng `val`/`test`):
  - Nhánh TensorFlow/Keras (`MobileNetV2-SSD` `160×160` và `ROI Classifier` `128×128`): chuẩn hóa về dải `[-1.0, 1.0]`.
  - Nhánh PyTorch/ONNX (`YOLOv8n` / `YOLOv5u nano`): chuyển qua `onnx2tf` (`-oiqt`, `per-tensor`) với đầu vào NCHW chuẩn hóa `[0.0, 1.0]`.
- **Đầu ra bàn giao cho firmware:**
  - `traffic_sign_model_int8.tflite` (`1.935.136 B` = `1.889,8 KB` / `1,85 MB` cho SSD)
  - `traffic_sign_model_int8.h` (mảng `alignas(16) const unsigned char`, kèm macro `INPUT_SCALE`, `INPUT_ZERO_POINT` và alias `g_traffic_sign_model_int8`)
  - `traffic_sign_model_int8.json` (metadata tensor I/O, scale, zero-point, danh sách 6 ops chuẩn TFLM/ESP-NN và trạng thái xác minh bo).

## 2. Vì sao Unstructured Pruning không tăng tốc trên ESP32-S3

Khi khảo sát cắt tỉa mô hình (`[S6]`), cần phân biệt rõ hai cách làm:

1. **Unstructured Pruning (đặt từng trọng số nhỏ về 0):** tạo ra ma trận thưa với các số `0` nằm rải rác. Nhân `ESP-NN` trên ESP32-S3 thực hiện phép nhân tích lũy (`CONV_2D`, `DEPTHWISE_CONV_2D`) bằng tập lệnh SIMD trên tensor đặc (dense tensor) và hiện không có sparse kernel để bỏ qua phép nhân với `0` ở cấp phần tử. Do đó dù tỷ lệ số `0` đạt 50% - 80%, kích thước file `.tflite` (không nén zip), dung lượng SRAM/PSRAM Tensor Arena, số phép tính MACs và độ trễ trên ESP32-S3 gần như không đổi.
2. **Structured Pruning (cắt bỏ nguyên filter / channel):** đánh giá tầm quan trọng theo chuẩn L1-norm của từng filter `Conv2D` (bảo toàn 12 head dự đoán `ssd_class_*` / `ssd_box_*` và zero hóa đồng bộ 27 lớp `BatchNormalization` liền sau) ở các mức 20%, 30%, 40% để đo độ nhạy (sensitivity), sau đó thu hẹp kênh vật lý và fine-tune lại trước khi lượng tử hóa INT8. Mô hình sau khi thu gọn vẫn là dense tensor tương thích hoàn toàn với `ESP-NN` nhưng số chiều kênh giảm trực tiếp, giúp giảm đồng thời dung lượng Flash (`.h`), Tensor Arena, FLOPs và độ trễ. Lưu ý: `tf.keras.applications.MobileNetV2` chỉ cung cấp pretrained ImageNet cho các mốc rời rạc `alpha` thuộc `{0.35, 0.50, 0.75, 1.0}` (tương ứng giảm 25% kênh ở `0.75` và 50% ở `0.50`); với nhánh YOLO dùng `torch_pruning`.

## 3. Bảng đối chiếu thực nghiệm: FP32, INT8 và Structured Pruning (`MobileNetV2-SSD α=0,35, 160×160`)

- **Nguồn dữ liệu đo:** [`tradeoff_results.csv`](./tradeoff_results.csv) (đo ngày `09/12/2026` trên `Dataset v2` `val` 659 ảnh và `test` 329 ảnh, cố định `conf=0,144` bằng `03_models_benchmark/detection/evaluate_benchmark.py`); đối chiếu bo thật từ [`d6_2026-12-04_ssd.md`](../05_firmware_esp32s3/mock_inference_test/results/d6_2026-12-04_ssd.md) (`04/12/2026`).
- **Lưu ý minh bạch phương pháp đo:** Các bản `Pruned 20/30/40%` ở bảng dưới là **one-shot L1-norm filter masking (chưa thu hẹp kênh vật lý và chưa fine-tune)** nên giữ nguyên kích thước tệp `.keras` (`7.425,0 KB`) và chỉ chạy đo độ nhạy trên Host CPU (`N/A` ở cột ESP32-S3). Bản `SSD INT8` được nén từ `.keras` (`7.603.202 B` = `7.425,0 KB`) xuống `.tflite` (`1.935.136 B` = `1.889,8 KB`, giảm **74,5%** so với tệp `.keras` và **72,78%** so với kích thước trọng số FP32 tham chiếu `7.109.396 B`).

| Cấu hình mô hình | Định dạng | Tỉ lệ cắt tỉa (kênh Conv2D) | Kích thước (KB) | Nén vs FP32 `.keras` | Val mAP@0.5 (%) | Δ Val mAP | Test mAP@0.5 (%) | Δ Test mAP | Latency Host (ms) | Latency ESP32-S3 (ms) | FPS ESP32-S3 | Tensor Arena (KB) | Dòng (mA) | 100% Ops TFLM/ESP-NN |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `ssd035_fp32` (Baseline) | FP32 | 0% (`0/3016`) | 7425.0 | 0.0% | 11.52% | 0.00 pp | 2.29% | 0.00 pp | 23.2 | N/A *(chỉ chạy host)* | N/A | N/A | N/A | N/A |
| `ssd035_int8` (PTQ Full INT8) | INT8 | 0% (`0/3016`) | **1889.8** | **74.5%** | **11.63%** | **+0.11 pp** | **2.25%** | **-0.04 pp** | **15.7** | **767.1** *(Pipe B)* | **1.3** | **657.3** *(PSRAM)* | N/A *(chưa đo)* | **Có (6/6 ops)** |
| `ssd035_pruned20_mask` | FP32 (mask) | 20% (`587/3016`) | 7425.0 | 0.0% *(chưa thu gọn)* | 0.47% | -11.05 pp | 0.30% | -1.99 pp | 21.4 | N/A *(masking host)* | N/A | N/A | N/A | N/A |
| `ssd035_pruned30_mask` | FP32 (mask) | 30% (`888/3016`) | 7425.0 | 0.0% *(chưa thu gọn)* | 0.19% | -11.33 pp | 0.00% | -2.29 pp | 22.6 | N/A *(masking host)* | N/A | N/A | N/A | N/A |
| `ssd035_pruned40_mask` | FP32 (mask) | 40% (`1191/3016`) | 7425.0 | 0.0% *(chưa thu gọn)* | 0.01% | -11.51 pp | 0.00% | -2.29 pp | 23.1 | N/A *(masking host)* | N/A | N/A | N/A | N/A |

### Nhận xét thực nghiệm rút ra từ `[S6]`

1. **Full INT8 PTQ trên SSD: quy trình chạy đúng, nhưng chưa chứng minh được độ chính xác:** `ssd035_int8` giảm `72,78%` dung lượng (so với trọng số FP32) và 100% (6/6) toán tử chạy ổn định trên ESP32-S3 suốt soak test 30 phút (`0` lỗi, `0` reset). mAP gần như không đổi (`11,52% → 11,63%` val, `2,29% → 2,25%` test), nhưng vì mô hình gốc đã gần như không phát hiện được biển (test `2,29%`) nên **sự "không đổi" này không có ý nghĩa** về khả năng giữ độ chính xác. Nhóm không dùng SSD làm bằng chứng cho luận điểm đó.
2. **Vì sao masking 20%–40% filter (bước đo độ nhạy của structured pruning, chưa fine-tune) làm mô hình sụp trên `MobileNetV2-SSD α=0,35`:** Backbone `MobileNetV2` đã bị thu hẹp sẵn ở hệ số độ rộng nhỏ nhất có pretrained ImageNet (`α=0,35`, tức đã cắt sẵn 65% chiều rộng kênh so với `α=1,0`). Do không còn dư thừa kênh đáng kể, việc mask trực tiếp 20%–40% filter `Conv2D` (587–1.191 / 3.016 kênh) cùng các lớp `BatchNormalization` đi kèm mà không fine-tune lại làm lệch phân bố đặc trưng qua cả 6 tầng dự đoán đa tỉ lệ của SSD, kéo Val mAP@0.5 từ `11,52%` xuống `0,47%` (20%), `0,19%` (30%) và `0,01%` (40%).
3. **Kết luận định hướng triển khai trên ESP32-S3 (`[S8]`):**
   - Trong 5 cấu hình SSD `α=0,35` đã đo, `ssd035_int8` là điểm duy nhất trên biên Pareto (nhỏ nhất, nhanh nhất, mAP không thấp hơn). Biên Pareto này chỉ có ý nghĩa so sánh nội bộ, vì cả 5 cấu hình đều có mAP rất thấp. **Pruning chưa đạt**: muốn có lợi thật phải thu hẹp kênh vật lý rồi fine-tune, việc này để ở hướng phát triển.
   - Tuy nhiên, ngay cả `ssd035_int8` vẫn cần Tensor Arena `657,3 KB` (phải đặt trên PSRAM) và độ trễ `767,1 ms/khung` (`1,3 FPS`), không đạt mục tiêu `< 150 ms` và `>= 5 FPS`. Do `α=0,35` đã là mốc nhỏ nhất của MobileNetV2-SSD và không thể cắt thêm kênh mà giữ được mAP, kết quả `[S6]` củng cố quyết định của nhóm chuyển nhánh demo sang **ROI Classifier 11 lớp Full INT8 (`[S8]`)** nhẹ hơn (`0,99 MB`). Khi đo thật trên bo ESP32-S3 ngày `12/12/2026` (`[D8]-2`, trước PR #32), ROI INT8 giảm mạnh Arena xuống `396,6 KB` (nhưng vẫn chạy trên **PSRAM** do sau khi khởi tạo camera khối SRAM trống lớn nhất còn `216 KB`) và đạt `301,7 ms/khung` (`3,3 FPS`, nhanh hơn `2,54×` so với SSD INT8 dù chưa đạt mục tiêu `< 150 ms` / `>= 5 FPS`).

## 4. Phân tích Pareto và tiêu chí chọn cấu hình đóng gói

Biểu đồ Pareto được sinh tự động từ [`tradeoff_results.csv`](./tradeoff_results.csv) tại [`pareto_tradeoff.png`](./pareto_tradeoff.png) và tóm tắt biên tối ưu tại [`pareto_summary.json`](./pareto_summary.json):

![Biểu đồ Pareto Trade-off TinyML](./pareto_tradeoff.png)

Cấu hình được chọn nạp lên thiết bị cần thỏa mãn đồng thời 4 điều kiện:
1. Tỷ lệ nén dung lượng `>= 70%` so với bản FP32 gốc để nằm gọn trong phân vùng Flash.
2. Mức suy giảm độ chính xác sau lượng tử hóa và cắt tỉa `<= 3.0%` so với bản FP32.
3. Độ trễ suy luận một khung hình trên ESP32-S3 `< 150 ms` (đạt `>= 5 - 10 FPS` với pipeline ROI).
4. 100% toán tử thuộc tập hỗ trợ của `tflite-micro` / `ESP-NN`, không lỗi cấp phát Tensor Arena.

Lệnh tái lập khảo sát pruning và biểu đồ Pareto từ dữ liệu đo:

```bash
# 1. Chạy khảo sát độ nhạy Structured Pruning (20%, 30%, 40%)
python 04_tinyml_optimization/prune_and_tradeoff.py prune \
  --model path/to/mobilenetv2_ssd.keras \
  --ratios 0.2 0.3 0.4 \
  --out-dir 04_tinyml_optimization/pruned_models

# 2. Sinh bảng đối chiếu, JSON và biểu đồ Pareto từ CSV thật
python 04_tinyml_optimization/prune_and_tradeoff.py pareto \
  --csv 04_tinyml_optimization/tradeoff_results.csv \
  --latency-label "ms trên Host CPU" \
  --out-png 04_tinyml_optimization/pareto_tradeoff.png \
  --out-json 04_tinyml_optimization/pareto_summary.json
```
