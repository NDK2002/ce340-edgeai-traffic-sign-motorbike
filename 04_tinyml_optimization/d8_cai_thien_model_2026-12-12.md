# D8 – Cải thiện model S8 theo lỗi đo trên bo (12/12/2026)

Đầu vào là các lỗi model đo trên bo ở lượt 63 mẫu K5.3
(`05_firmware_esp32s3/traffic_sign_alert/results/bench_2026-12-12/run1_63mau/score.md`):

- biển 50 đọc thành 40;
- biển "đi chậm", ảnh ngược sáng và biển bị che bị coi là nền;
- 2 mẫu nền báo nhầm (N03 0.68, N05 0.92).

Bản dự phòng là demo đã chốt ở commit `8c72027` (model S8, firmware SHA `f54091e8…`), vẫn nằm trên bo.

**Kết luận ngắn:**

- Chưa có model mới để đề xuất thay.
- Toàn bộ các lỗi mục tiêu đã sai ngay ở FP32, nên không sửa được bằng cách lượng tử hoá lại. Muốn sửa phải train lại.
- Bộ train `ce340_roi_cls_v2` không có trên máy này và không có trong Drive mà tài khoản Duy mở được.
- Đã chuẩn bị sẵn augment cho lỗi bị che / ngược sáng (có test) và quy trình nghiệm thu trên bo.

## 1. ESP-NN – đã bật và chạy thật (đo trên bo)

| Kiểm tra | Kết quả |
| :--- | :--- |
| `sdkconfig` của `traffic_sign_alert` (`esp32s3_qvga`) | `CONFIG_ESP_TFLITE_MICRO_USE_ESP_NN=y`, `CONFIG_NN_OPTIMIZED=y` |
| Cờ biên dịch (`compile_commands.json`) | `esp_nn/conv.cc`, `esp_nn/depthwise_conv.cc` có `-DESP_NN` |
| Ký hiệu trong `firmware.elf` (đã `--gc-sections`) | có `esp_nn_conv_s8_esp32s3`, `esp_nn_depthwise_conv_s8_esp32s3`, `esp_nn_fc_s16_esp32s3`, … |
| **A/B trên bo** (`mock_inference_test`, S8, arena PSRAM, 20 lần) | **bật: 283,6 ms/invoke** (`bench_2026-12-12_roi11_run1.log`) · **tắt** (`-DESP_NN_OFF_PROBE=1`, chỉ build trong thư mục gương, không đổi repo): **14 866,6 ms/invoke** (`bench_2026-12-12_espnn_off_probe.log`) → ESP-NN nhanh hơn ~52 lần |

Bản tắt ESP-NN còn làm task watchdog báo lỗi, vì một lần invoke dài quá 5 s. Đây chỉ là bản thử, không dùng. Như vậy không còn khoảng tăng tốc nào ở chỗ bật ESP-NN. Muốn tăng FPS thì xem bảng roi_sweep: α0.35/96 cho 126 ms.

## 2. Lỗi nằm ở đâu: FP32 hay lượng tử hoá

`requant_calibration_probe.py` chạy Keras FP32 gốc của S8 (SHA `cd93e2b5…`, gói `ROI_MobileNetV2_11classes_v2.zip`) và các bản INT8 trên 63 crop K5.3 ở máy tính. 63 mẫu chỉ dùng để đo, không dùng để calibrate. Kết quả đầy đủ ở `requant_calibration_probe_2026-12-12.json`.

| Model | Đúng /63 (offline) | Khớp argmax FP32 /63 | Khớp trên 150 crop calibration |
| :--- | ---: | ---: | ---: |
| FP32 (trần của bản weights này) | 38 | – | – |
| S8 INT8 gốc (`8400f48a…`) | 34 | 56 | 145/150 |
| Lượng tử lại, cùng 150 crop | 34 | 56 | 144/150 |
| Lượng tử lại, 150 crop + 4 biến thể/crop (zoom, sáng, tương phản, mờ; không lật) | 35 | 58 | 142/150 |

Lỗi mục tiêu, theo FP32 (offline):

| Lỗi mục tiêu | FP32 | Nhận xét |
| :--- | :--- | :--- |
| 50 → 40 (E07 ×3, K02 ×3/4) | sai giống INT8 | Chỉ K02 #33 là lỗi do lượng tử hoá (FP32 đúng 0.71 → INT8 40 0.97) |
| `di_cham` → nền (E09 #25, #27) | sai | E09 #26 do lượng tử hoá; bản tăng cường calibration sửa được mẫu này |
| Bị che K04 (3/3) → nền | sai | |
| Ngược sáng K01 | sai 2/3 | |
| Nền N03 → `cam_re_trai`, N05/N06 → `di_cham` | sai | Thấy cả ở FP32, score cao |

Score trên bo của các lỗi này cũng cao (50→40: 0.6–0.97; N05: 0.89–0.99), nên đổi ngưỡng hoặc cộng bias sau suy luận không cứu được.

Bản lượng tử lại "+aug4" **không đề xuất**:

- chỉ hơn 1/63 offline, nhỏ hơn mức dao động giữa hai lượt đo trên bo (E02, E09 đổi kết quả giữa run1 và run2);
- không chạm vào lỗi mục tiêu nào trừ E09 #26.

Mỗi lần thử trên bo phải nạp lại firmware và chạy 63 mẫu khoảng 8 phút, nên chỉ đáng làm cho model train lại.

Ghi chú: offline và trên bo khác nhau ở vài mẫu (ví dụ K06 trên bo đúng 50, offline ra 60), vì camera chụp lại màn hình. Số offline chỉ để khoanh vùng lỗi; số quyết định là số trên bo.

## 3. Cập nhật 13/12: đã có dữ liệu, ứng viên s9b

Đã tìm thấy `ce340_roi_cls_v2.zip` trong Drive `ce340-edgeai-traffic-sign-motorbike/datasets/`; lần tìm trước sót vì kết quả bị chia trang. Ứng viên **s9b** được fine-tune từ S8 với augment che khuất / ngược sáng. Chi tiết ở `03_models_benchmark/roi_experiments/s9_occlusion_backlight/README.md`.

So với S8 (offline):

| Chỉ số | S8 | s9b |
| :--- | ---: | ---: |
| Macro-F1 test | 77.4 | 79.2 |
| Biển → nền (test) | 5.0 % | 3.0 % |
| Recall `di_cham` (test) | 0.86 | 0.98 |
| INT8, 63 crop K5.3 | 34/63 | 38/63 |

Lỗi 50 → 40 và báo nhầm N03/N05 vẫn còn.

**Đo trên bo 13/12** (S8 ↔ s9b xen kẽ, mỗi model 2 lượt hợp lệ, `05_firmware_esp32s3/traffic_sign_alert/results/bench_2026-12-13_ab_s8_s9b/`):

| Model | Cảnh báo đúng | Sai lớp | Sót | Nền báo nhầm | Playlist demo |
| :--- | ---: | ---: | ---: | ---: | ---: |
| S8 | 21 | 3 | 17.5 | 3 | 27/27 |
| s9b | 22 | 5 | 12.5 | 3 | 22/27 |

Không lỗi mục tiêu nào được sửa trên bo, và s9b làm sai E02 trong playlist demo. **Quyết định: giữ S8 (`8c72027`) cho buổi 16/12.**

Muốn sửa 50→40 và báo nhầm nền cần thêm dữ liệu: ảnh biển 50/40 ở nhiều cảnh khác nhau, và ảnh âm giống N03/N05. Chỉnh augment hay trọng số trên dữ liệu hiện có không sửa được. Phần dưới đây ghi tình trạng trước khi có dữ liệu.

## 3b. (12/12) Vì sao lúc đó chưa có model mới

Phải train lại, mà cần đúng dữ liệu S8 đã dùng: `01_dataset/processed/roi_context_v2` / `ce340_roi_cls_v2.zip` (train 6 882 crop, có `manifest.csv`).

- Đã có: checkpoint Keras S8 và 288 crop calibration (2 gói handoff).
- Chưa có: bộ train. Dựng lại từ nguồn thô (`roboflow_vn` v6, `vn_dashcam` Kaggle) cần tài khoản Roboflow/Kaggle; máy này không có.
- Không dùng 63 crop K5.3 để train: chúng là crop val/test, và là bộ đo để so với `8c72027`.

**Cần nhóm (Sơn/Trung) gửi:** `ce340_roi_cls_v2.zip`, hoặc `ce340_dataset_v3.zip` để chạy `01_dataset/build_roi_classifier_dataset.py`.

## 4. Đã chuẩn bị cho lần train lại

- `03_models_benchmark/roi/train_roi_classifier.py` có thêm 2 tuỳ chọn, mặc định 0 nên hành vi cũ giữ nguyên:
  - `--occlusion-probability`: che một hình chữ nhật 8–30 % crop bằng màu phẳng, cho lỗi K04 và biển bị che;
  - `--backlight-probability`: làm tối biển và thêm dải chói từ một phía, cho lỗi K01 ngược sáng.

  Chỉ áp dụng cho train. Test: `03_models_benchmark/tests/test_roi_occlusion_backlight.py`. Cả bộ `03_models_benchmark/tests` qua: 46 passed, 2 skipped, chạy trong venv TF 2.17.1 + tf-keras 2.17 + numpy < 2 theo `requirements.txt`.
- Lệnh đề xuất (**chưa chạy, vì chưa có dữ liệu**). Warm-start từ S8, giữ α0.5/128 để so ngang với bản dự phòng:

  ```bash
  python 03_models_benchmark/roi/train_roi_classifier.py --dataset <ce340_roi_cls_v2> \
    --alpha 0.5 --imgsz 128 --warm-start <ROI_MobileNetV2_11classes_v2>/mobilenetv2_roi_cls.keras \
    --camera-augmentation --occlusion-probability 0.3 --backlight-probability 0.2 \
    --class-weight-power 0.25 --class-weight-multipliers 7:1.5,9:1.3,10:1.2 \
    --fine-tune-layers 90 --fine-tune-lr 2e-5
  ```

  Hệ số lớp lấy theo lỗi trên bo:
  - 7 = `toc_do_50` bị đọc thành 40;
  - 9 = `di_cham` bị bỏ sót;
  - 10 = nền, vì N03/N05 báo nhầm.

  Cần chỉnh lại theo validation, không theo 63 mẫu.
- Lượng tử hoá: `04_tinyml_optimization/quantize_real_model.py` hoặc `requant_calibration_probe.py` với cả 288 crop calibration.

## 5. Quy trình nghiệm thu trước khi đề xuất thay model

1. Nạp model mới, build env `esp32s3_qvga`, không đổi gì khác. Bàn test và vị trí bo giống 12/12 (box `650,165,1110,625`, calibrate lại nếu đã dịch bo).
2. Chạy 63 mẫu, mỗi model **2 lượt**, xen kẽ: S8 `8c72027` → mới → S8 → mới. Chấm bằng `traffic_sign_alert/tools/bench_score.py`.
3. Mốc phải vượt (S8, run1 12/12):

   | Chỉ số | S8, run1 12/12 |
   | :--- | :--- |
   | Lớp đa số đúng | dễ 20/27, khó 9/24, nền 8/12 |
   | Cảnh báo | đúng 20, sai lớp 5, sót thật 17, bị cooldown chặn 9 |
   | Nền | im lặng 10, báo nhầm 2 |
   | Độ ổn định | 0.96 |

4. Không được làm hỏng bản demo: `demo/demo_playlist_3vong.csv` phải giữ 27/27 cảnh báo đúng và 0 báo nhầm.
5. Invoke và arena đo bằng `mock_inference_test`. Cùng kiến trúc α0.5/128 thì phải giữ khoảng 284 ms và 360 KB.
