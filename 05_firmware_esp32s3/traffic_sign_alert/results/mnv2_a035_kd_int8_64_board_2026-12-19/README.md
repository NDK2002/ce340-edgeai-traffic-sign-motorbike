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

## Đo bổ sung trên bo (tối 19/12/2026) — Bench 63 mẫu, Playlist 3 vòng và Clip PVD 1x

| Phép đo | S8 (đã khóa demo) | `mnv2_a035_kd_int8_64` (QQVGA, `esp-nn 1.6.0`) |
| :--- | :--- | :--- |
| Bench 63 mẫu K5.3 (18–20 cm) | TB 2 lượt `39,5/63` đa số, `30,5/51` đúng lớp, nền im `9/12` | **`43/63`** đa số (`23/27` dễ, `11/24` khó, `9/12` nền), `24` + `10` cooldown (`34/51`), sai `4`, sót `13`, nền im `10/12`, ổn định `0,96`, `0` reset |
| Playlist demo 3 vòng (15 cm) | `27/27`, nền im `6/6` | `25/27` (hụt 2 ở vòng 3: `#28 E06` sót và `#31 E09` bị cooldown chặn do `#30 E08` nhảy sang `di_cham` `3,6 s` trước), nền im `4/6` (báo nhầm `N01` 2/3 vòng) |
| Playlist demo 3 vòng (18–20 cm) | `27/27`, nền im `6/6` | **`24/27`** (8/9 lớp đúng tuyệt đối `24/24`, trễ `0,3–0,5 s` ở 23/24 mẫu và `2,6 s` ở `#30 E08` vòng 3, sót `3/3` ở `E09` `di_cham`), nền im **`3/6`** (báo nhầm `3/3` ở `N01` biển 80 thành `toc_do_60`), ổn định `0,97`, `0` reset |
| Clip PVD phát thường 1x (`framed`) | `0/13` (`3,26–5,64 FPS`, `765/765` khung nền) | **`0/13`** (`19,93 FPS`, `40,2 ms/khung`, `1` sai lớp `W.245`, `12` sót, `1` báo nhầm `W.245`, `148 s` trạng thái) |

## Kết luận chốt Phương án A và giới hạn hệ thống

- **Chốt Phương án A (giữ S8 cho demo chính theo PR #40):** Student QQVGA vượt S8 ở tốc độ (`19,9 FPS`, `40,2 ms`, arena `182 KB` SRAM nội), bộ 63 mẫu (`43/63` vs `39,5/63`) và 13 biển PVD tĩnh (`10/13` vs `5/13`), nhưng không đạt điều kiện `27/27` playlist 3 vòng (`24/27` ở 20 cm, sót `3/3` ở `E09`) và báo nhầm mẫu nền `N01` (biển 80 ngoài tập lớp) cả `3/3` vòng. Giữ S8 cho demo trực tiếp và dùng Student QQVGA làm kết quả tối ưu nâng cao trong báo cáo (Mục 4.3.4 / Bảng 4.6) và Slide 12.
- **Giới hạn thực tế với video xe chạy 1x:** tăng FPS gấp 3,5–6× lên `19,93 FPS` vẫn cho `0/13` trên clip PVD 1x `framed` (trong khi cùng model đạt `10/13` trên ảnh tĩnh PVD). Nguyên nhân chính là motion blur khi zoom 4–10× vào fixed ROI và độ sáng giảm khi OV3660 quay màn hình.
- **Phạm vi phần cứng:** firmware hiện tại dùng fixed ROI, chưa có Auto Detect toàn khung (proposal lọc màu chỉ đạt Recall@IoU≥0,5 `6,69%` trên tập val Dataset v2 theo `../../roi_localization_plan.md`; biển ngoài đường nhỏ `6–15 px` trên QVGA và nhiều nhiễu màu nền). ESP32-S3 (240 MHz, không NPU) phù hợp cho bài toán TinyML ROI định hướng, còn triển khai xe chạy ngoài đường cần ống kính góc hẹp, detector CNN 1 lớp (`ESPDet-Pico`/`FOMO`) hoặc SoC có NPU kết hợp GPS.

## Còn lại

- So từng bit đầu ra student trên bo với máy tính (đã làm cho S8 + esp-nn 1.6.0, chưa làm cho model có op PAD này).

## Tệp

- `mnv2_a035_kd_int8_64.tflite`, `sha256.txt` (kèm SHA firmware).
- `eval_*.json`: kết quả offline từng model. `train_*.json`: lịch sử train 2 student.
- `alert_*.log`, `soak600_summary.txt`: log trên bo. `signs_*.csv`: 13 biển đứng hình, S8 và student.
- `plan_b_bench/`: kết quả chấm điểm bench 63 mẫu (`plan_b_63mau_20cm_score.md`), playlist 3 vòng 15 cm và 20 cm (`plan_b_demo_3vong_*_score.md`), và clip PVD 1x `framed` (`pvd_framed_1x_summary.*`; cùng firmware `qqvga_mnv2_a035_kd_int8_64_espnn160` trong `sha256.txt`, chưa lưu kèm `serial.log` thô).
- Script: `kd_train.py`, `quant_eval.py`, `sign_loop.py`, `soak_alert.py`.
