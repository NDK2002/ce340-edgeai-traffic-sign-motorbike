# s10–s12: thêm biển 50 ngoài đường + augment cỡ biển (17/12)

## Vì sao làm

Chẩn đoán 17/12 (`05_firmware_esp32s3/traffic_sign_alert/results/dumpin_2026-12-17/`):

- INT8 trên máy tính chạy đúng tensor đầu vào của bo cho cùng kết quả với bo. FP32 ≈ INT8. Tăng bão hoà màu không đổi kết quả. Lỗi không nằm ở firmware, lượng tử hoá hay màu camera.
- Biển 50 rõ, giữa ROI vẫn bị đọc thành nền / 40. Cắt thẳng từ video (không qua camera) S8 vẫn sai 6/11.
- Đổi tỉ lệ biển trong ô từ 60% lên 80% làm S8 đổi đáp án (50 0.99 → P.124a).
- Tập train lệch: ảnh 50 phần lớn là biển trên bảng xanh (cổng long môn cao tốc), ảnh 40/60 là biển tròn đứng riêng (`train_40_50_60_sample.jpg`). Biển 60 trên bảng xanh ở clip PVD bị đọc thành 50 ở mọi model.

## Thay đổi

- Dữ liệu `yt17` (`extract_train_crops.py`): 2 video YouTube ngoài bộ test PVD (`rec_dl_gZjGA7Xk`, `rec_DZpWmMoiXqo`), dò bằng YOLOv8n VR-TSD, nhãn kiểm bằng mắt (YOLO đọc nhầm 50 thành 40/60 ở 8/11 sự kiện). Mỗi khung cắt ở 4 mức biển/ô 45–85%. Chỉ vào split train, `source_image = yt17_<video>_e<id>`.
  - 50: 341 crop · 60: 105 · P.102: 262 · nền (biển cấm xe tải, biển quảng cáo YOLO bắt nhầm, cờ): 130.
- Augment mới trong `train_roi_classifier.py` (mặc định 0, hành vi cũ giữ nguyên):
  - `--zoom-out-probability`: thu ảnh còn 55–95% rồi reflect-pad, biển chiếm ít ô hơn.
  - `--lowres-probability`: thu về 24–64 px rồi phóng lại.
- Train: warm-start S8, `roi_context_v2` + yt17, 12 epoch fine-tune 90 lớp, lr 2e-5. INT8 bằng 150 crop calibration của S8 (`requant_calibration_probe.py`, biến thể `base`). Mỗi bản ~2 phút trên M-series CPU.

| Bản | Cấu hình |
|---|---|
| s10 | yt17 + camera aug + che 0.2 + ngược sáng 0.1 + zoom-out 0.4 + lowres 0.3 |
| s11 | yt17 + cấu hình s9b (camera aug + che 0.3 + ngược sáng 0.2) |
| s12 | s11 + zoom-out 0.3 |

## Kết quả (offline, INT8 trừ cột F1)

| Model | Test macro-F1 (FP32) | 63 crop K5.3 | PVD cắt từ video, 11 biển × 4 cỡ | Tensor thật của bo, 11 |
|---|---|---|---|---|
| S8 | 0.774 | 35 | 18/44 | 2/11 |
| s9b | 0.792 | 38 | 31/44 | 6/11 |
| s10 | 0.826 | 37 | 32/44 | 2/11 |
| **s11** | **0.835** | **38** | 29/44 | 5/11 |
| s12 | 0.812 | 36 | 31/44 | 5/11 |

- 11 tensor của bo gồm 4 ảnh hỏng do clip (biển cụt mép trên, biển phụ không nằm trong ROI, 1 khung tối). Trên 7 ảnh còn lại, s9b/s11/s12 đúng W.245 và cả 4 biển 50; S8 chỉ đúng W.245 và 1 biển 50. Hai biển 60 trên bảng xanh sai ở mọi model.
- s10 (zoom-out + lowres mạnh) tốt nhất trên crop sạch nhưng tụt trên tensor của bo → không chọn.
- Ứng viên: **s11** (F1 test cao nhất, 63 crop ngang s9b, đúng 4/4 biển 50 trên tensor bo). Firmware build sẵn ở `~/ce340-data/fw/s11/` (S8 ở `~/ce340-data/fw/s8/`) để A/B bằng `tools/ab_bench.sh`.

## Còn phải làm trên bo

1. A/B S8 ↔ s11 trên bench 63 mẫu, 2 vòng xen kẽ, chấm `bench_score.py`. Playlist demo phải giữ 27/27.
2. Chạy HUD với `demo_pvd_framed_freeze.mp4` bản mới (khung dừng hình chọn lúc biển còn nguyên) và bản phát thường, so với S8 (`results/demo_run_2026-12-16/`).
3. Invoke/arena phải giữ ~295 ms, ~400 KB (cùng kiến trúc α0.5/128).

## Hạn chế

- Bộ đo PVD chỉ 11 biển (mỗi biển ≈ 9 điểm %), dao động lớn.
- yt17 chỉ từ 2 video, ~6 biển 50 vật lý khác nhau.
- Lỗi 60 trên bảng xanh → 50 cần thêm ảnh 60/40 trên bảng xanh và 50 đứng riêng, chưa có.
