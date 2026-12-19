# Knowledge distillation teacher → student, đo trên ESP32-S3 – 19/12/2026

Kiểm tra kỹ thuật thầy nêu ở buổi 5 (knowledge distillation) có giải quyết 2 vấn đề của S8 không: chậm (3,3 FPS, bộ nhớ làm việc ở PSRAM) và đọc sai biển ngoài phố, nhất là biển 50.

## Tên model (quy ước `<kiến trúc>_<kỹ thuật nén>_<kiểu>_<input>` trong `models.h`)

| Tên | Vai trò | Mô tả |
| :--- | :--- | :--- |
| S8 | bản đang demo | ROI Classifier 11 lớp INT8, MobileNetV2 α0,5, ảnh 128 |
| `mnv2_a050_fp32_128` | teacher | MobileNetV2 α0,5, ảnh 128, fine-tune từ S8 thêm 838 crop YouTube (`03_models_benchmark/roi_experiments/s11_yt17_scale/`, bản s11) |
| `mnv2_a035_kd_int8_64` | student | MobileNetV2 α0,35, ảnh 64, học từ teacher, full INT8 |
| `mnv2_a035_int8_64` | student đối chứng | cùng kiến trúc và dữ liệu, train thường, không học từ teacher |

α là hệ số độ rộng: α0,35 nghĩa là mỗi tầng còn 35% số kênh của MobileNetV2 gốc.

## Cách làm

- Student train lại toàn mạng từ ImageNet, 25 epoch, trên `roi_context_v2` + 838 crop YouTube (2 video ngoài bộ test PVD). Augment như S8/s9b (camera, che 0,3, ngược sáng 0,2) thêm zoom-out 0,3.
- Loss distill = 0,3 × cross-entropy với nhãn + 0,7 × KL với phân bố mềm của teacher (nhiệt độ T = 4). Teacher nhìn ảnh 128, student nhìn bản thu về 64 (`kd_train.py`).
- INT8: 150 crop calibration của S8 thu về 64, scale/zero-point đầu vào giống S8 (`quant_eval.py`).
- Firmware `traffic_sign_alert` env mới `esp32s3_qqvga`: camera 160×120, ROI 80 góc trên-phải (cùng góc nhìn với 320×240 + ROI 160), resize 80 → 64. esp-nn 1.6.0. Build ở thư mục gương `~/ce340-build-nn160`, header model không vào repo.

## Kết quả offline (INT8)

| Model | Test macro-F1 (FP32) | 63 crop K5.3 | Test sạch (issue #25) | Biển PVD cắt từ video (11 × 4 cỡ) |
| :--- | ---: | ---: | ---: | ---: |
| S8 | 0,774 | 35 | 158/235 (67,2%) | 18/44 |
| teacher (bản INT8) | 0,835 | 38 | 165/235 (70,2%) | 29/44 |
| `mnv2_a035_int8_64` (không KD) | 0,890 | 46 | 198/235 (84,3%) | 40/44 |
| **`mnv2_a035_kd_int8_64`** | **0,909** | **51** | **208/235 (88,5%)** | 37/44 |

- S8 test sạch 67,2% khớp số nhóm đã báo (68,09%), nên cách đo đáng tin.
- Phần lớn mức tăng đến từ train lại toàn mạng với dữ liệu mới và ảnh nhỏ (bản đối chứng). Distillation thêm +1,9 pp F1 test, +5/63 crop, +4,2 pp test sạch, nhưng kém bản đối chứng ở crop PVD (37 so với 40). Mỗi cấu hình mới train 1 lần (seed 42), chưa biết dao động giữa các lần train.
- Student vượt teacher trên các bộ đo: teacher chỉ fine-tune 90 lớp với lr 2e-5 từ S8, student train toàn mạng.

## Trên bo

| | S8 (QVGA, esp-nn 1.6.0) | `mnv2_a035_kd_int8_64` (QQVGA) |
| :--- | ---: | ---: |
| Kích thước model | 1.038.768 B | 637.376 B |
| Bộ nhớ làm việc | PSRAM | 186.523 B cấp (182 KB), **SRAM** |
| ms/khung (`CSV,pred`) | 172,2 | **40,2** |
| FPS | 5,6 | **19,9** (chạy 10 phút, 11.894 khung) |
| Lỗi khi chạy dài | 0 / 900 s | 0 / 600 s (0 panic, 0 watchdog, 0 tràn stack) |
| 13 biển PVD đứng hình, lớp đa số đúng (`sign_loop.py`) | 5/13 | **10/13** |
| Riêng 6 biển 50 | 3/6 | **6/6** (điểm ~0,88) |

- Lần đầu đạt cả 3 chỉ tiêu ban đầu: thời gian chạy model < 150 ms, ≥ 5 FPS, bộ nhớ làm việc vừa SRAM.
- Ảnh 320×240 + student chỉ được 11,1 FPS (`alert_mnv2_a035_kd_int8_64_qvga_150s.log`): khi model còn 40 ms, camera RGB565 320×240 (~90 ms/khung) thành nút cổ chai. Ảnh 160×120 lên ~20 FPS.
- 3 biển còn sai: biển 60 trên bảng xanh (đọc thành 50, lỗi cũ của dữ liệu) và 2 biển phụ (P.104 ở 32,8 s, P.102 ở 61,6 s) không nằm trong ROI của khung đã căn.

## Chưa làm

- Bench 63 mẫu chiếu trên màn hình và playlist demo 27/27 với student (cần căn lại box màn hình).
- So từng bit đầu ra student trên bo với máy tính (đã làm cho S8 + esp-nn 1.6.0, chưa làm cho model có op PAD này).
- Clip PVD phát thường (tạm hoãn 19/12).
- Dùng cho bản nộp/demo là đổi model và đổi khung hình camera, cần cả nhóm quyết.

## Tệp

- `mnv2_a035_kd_int8_64.tflite`, `sha256.txt` (kèm SHA firmware).
- `eval_*.json`: kết quả offline từng model. `train_*.json`: lịch sử train 2 student.
- `alert_*.log`, `soak600_summary.txt`: log trên bo. `signs_*.csv`: 13 biển đứng hình, S8 và student.
- Script: `kd_train.py`, `quant_eval.py`, `sign_loop.py`, `soak_alert.py`.
