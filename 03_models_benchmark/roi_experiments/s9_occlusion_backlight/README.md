# S9 – fine-tune S8 với augment che khuất / ngược sáng (13/12/2026)

Mục tiêu là các lỗi model đo trên bo ở lượt 63 mẫu ngày 12/12 (`04_tinyml_optimization/d8_cai_thien_model_2026-12-12.md`).
Số trong trang này là **offline**: crop val/test, và 63 crop K5.3 chạy trên máy. **Chưa phải số trên bo.**

## Thiết lập chung

- **Dữ liệu:** `ce340_roi_cls_v2.zip` (Drive `ce340-edgeai-traffic-sign-motorbike/datasets/`), rồi
  `augment_roi_backgrounds.py --per-class 300 --seed 42` → `roi_context_v2`. Số ảnh từng split và từng lớp khớp đúng
  với `roi_classifier/roi_classifier_metrics.json` của S8: train 6 882 / val 1 221 / test 602.
- **Khởi tạo:** trọng số S8 (Keras SHA `cd93e2b5…`), chuyển sang batch động bằng `roi/s8_to_dynamic_batch.py`
  (lệch đầu ra 1.3e-11).
- **Train:** `--head-epochs 0 --fine-tune-epochs 12 --fine-tune-layers 90 --fine-tune-lr 2e-5 --camera-augmentation
  --occlusion-probability 0.3 --backlight-probability 0.2 --class-weight-power 0.25`, TF 2.17.1, Keras 3.5.0, CPU.
  Checkpoint chọn theo Macro-F1 val; điểm xuất phát S8 cũng được tính là một ứng viên.
- **Hai biến thể:**
  - s9a thêm `--class-weight-multipliers 7:1.5,9:1.3,10:1.2`;
  - s9b không thêm hệ số lớp.
- **INT8:** `04_tinyml_optimization/requant_calibration_probe.py`, cùng 150 crop calibration của S8 (biến thể `base`).

| Model | Keras SHA | INT8 tflite SHA | Kích thước |
| :--- | :--- | :--- | ---: |
| S8 | `cd93e2b5…` | `8400f48a…` | 1 038 768 B |
| s9a | `e963e202…` | `5fecb791…` | 995 992 B |
| s9b | `7ab943b2…` | `c048bd23…` | 995 992 B |

## Kết quả FP32 trên val/test

| Chỉ số | S8 val | s9a val | **s9b val** | S8 test | s9a test | **s9b test** |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Top-1 | 88.0 | 89.3 | **90.3** | 81.9 | 81.4 | **83.6** |
| Macro-F1 | 87.2 | 88.9 | **90.2** | 77.4 | 75.0 | **79.2** |
| Nền → báo biển | 11.6 % | 8.4 % | 10.1 % | 11.4 % | 8.5 % | 11.0 % |
| Biển → nền | 6.4 % | 4.8 % | 3.0 % | 5.0 % | 3.7 % | 3.0 % |

Recall trên test, theo lớp:

| Lớp | S8 → s9b |
| :--- | :--- |
| `di_cham` | 0.86 → **0.98** |
| `cam_quay_dau` | 0.50 → **0.73** |
| `toc_do_50` | 0.23 → 0.26 |
| `toc_do_40` | 0.44 → 0.47 |
| `cam_re_phai` | 0.67 → 0.59 |
| `background` | 0.89 → 0.89 |

**s9a bị loại.** Hệ số lớp làm Macro-F1 test giảm 2.4 điểm (rẽ phải, quay đầu, tốc độ đều kém đi). Offline, s9a còn làm sai E02 và N07, hai mẫu nằm trong playlist demo.

## 63 crop K5.3, INT8, offline

| Model | Đúng /63 |
| :--- | ---: |
| S8 INT8 | 34 |
| s9a INT8 | 35 |
| **s9b INT8** | **38** |

So với S8, s9b sửa 5 mẫu: E09 `di_cham` ×3, E03, K01 #30. Nó làm hỏng 1 mẫu: N11, nền bị đọc thành `cam_di_nguoc_chieu`; N11 không nằm trong playlist demo.

## Chưa giải quyết

- **Biển 50 → 40 vẫn còn.** Trên test, 31/43 biển 50 bị đọc thành 40 với S8, s9b cũng tương tự. Cùng kiểu lỗi đã thấy trên bo. Train chung trên dữ liệu hiện có không sửa được: các biển 50 của test đến từ ít đoạn đường, nên đây là bài toán dữ liệu (cần thêm cảnh 50/40 khác nhau), không phải bài toán chọn trọng số.
- **N03, N05 vẫn báo nhầm** (offline, cả S8 và s9b).

## Kết quả trên bo (13/12) — không thay S8

Chi tiết ở `05_firmware_esp32s3/traffic_sign_alert/results/bench_2026-12-13_ab_s8_s9b/README.md`. Mỗi model 2 lượt hợp lệ:

| Model | Cảnh báo đúng | Sai lớp | Sót | Nền báo nhầm | Playlist demo |
| :--- | ---: | ---: | ---: | ---: | ---: |
| S8 | 21 | 3 | 17.5 | 3 | 27/27 (12/12) |
| s9b | 22 | 5 | 12.5 | 3 | **22/27**: E02 bị đọc thành `cam_quay_dau` |

Lỗi mục tiêu trên bo không đổi: 50→40, ngược sáng, bị che, nền N03/N04/N05. Phần cải thiện thấy offline không chuyển thành cải thiện trên bo.

## Bước tiếp theo đã làm

Đo trên bo bằng `05_firmware_esp32s3/traffic_sign_alert/tools/ab_bench.sh`: S8 (`8c72027`) ↔ s9b, chạy xen kẽ 2 vòng × 63 mẫu, chấm bằng `bench_score.py`. Sau đó chạy playlist demo 3 vòng. Chỉ đề xuất thay S8 khi s9b vượt mốc trên bo; mốc ghi ở mục 5 của `04_tinyml_optimization/d8_cai_thien_model_2026-12-12.md`.
