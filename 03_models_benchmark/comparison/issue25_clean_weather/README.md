# T9 — chấm lại tập sạch Issue #25 B và benchmark thời tiết YOLO

Không train lại. Giữ ROI FP32/INT8 và YOLO epoch 17; ngưỡng YOLO **0,531** từ validation cũ, ROI argmax giữ nguyên. Không chọn lại checkpoint/ngưỡng trên tập sạch.

## ROI 11 lớp: ảnh crop

| Split | Model | Full Top-1 | Clean Top-1 | Full F1, cùng lớp sạch | Clean F1 | Δ F1 (pp) |
|---|---|---:|---:|---:|---:|---:|
| val | FP32 | 88.04% | 80.72% | 89.59% | 75.55% | -14.04 |
| val | INT8 | 86.08% | 80.12% | 87.71% | 74.48% | -13.23 |
| test | FP32 | 81.89% | 71.06% | 78.03% | 70.55% | -7.48 |
| test | INT8 | 77.74% | 68.09% | 73.51% | 66.32% | -7.19 |

Full có 1.221/602 crop val/test, clean còn **332/235 crop**. Macro-F1 sạch chỉ tính lớp có mẫu: val IDs **0,2,4,5,6,7,8,9,10**; test IDs **0,2,3,4,7,8,10**. Cột Full F1 dùng cùng danh sách lớp để đối chiếu; khi tính precision, dự đoán từ lớp khác vào lớp được chấm vẫn là false positive.

Số liệu tính trực tiếp từ CSV dự đoán đã merge tại `1817477`, join chính xác `file` với clean lists. **Có sai khác so với báo cáo INT8 PR #23:** CSV test cho Top-1 **77,74%** / Macro-F1 **72,56%**, còn báo cáo trước ghi **77,57% / 71,89%**. Không tự sửa dự đoán để ép khớp; cần Sơn đối chiếu phiên bản/preprocessing của lần xuất CSV. Bảng này lấy CSV làm nguồn chuẩn cho phép lọc tập sạch; FP32 CSV khớp báo cáo train 81,89% / 77,37%.

## YOLOv8n VR-TSD: toàn ảnh, checkpoint epoch 17

| Split | Full mAP50, 10 lớp | Full mAP50, cùng lớp sạch | Clean mAP50 | Clean macro P | Clean macro R |
|---|---:|---:|---:|---:|---:|
| val | 71.13% | 78.23% | 75.07% | 72.07% | 75.50% |
| test | 73.69% | 90.13% | 83.07% | 97.10% | 68.85% |

Clean có **208 ảnh val / 149 ảnh test**, tương ứng **188 / 152 bbox**. Val sạch có 8 lớp biển; test sạch chỉ 6 lớp **0,2,3,4,7,8** (thiếu cấm rẽ trái, vòng xuyến, tốc độ 40, đi chậm). **83,07% clean test không chứng minh đạt mục tiêu ≥75% trên đủ 10 lớp.** Trên đúng 6 lớp đó, full test đạt 90,13%, clean giảm khoảng 7,06 pp. Không kết luận model tốt hơn khi chỉ nhìn 83,07% > 73,69%; mẫu/lớp đánh giá đã đổi.

## YOLO trên bốn kịch bản thời tiết tổng hợp

| Kịch bản | Full test mAP50 (327 ảnh) | Full cùng lớp sạch | Clean test mAP50 (149 ảnh) | Clean P | Clean R |
|---|---:|---:|---:|---:|---:|
| rain | 45.68% | 62.00% | 66.23% | 80.47% | 47.36% |
| motion_blur | 36.54% | 46.61% | 37.95% | 62.28% | 25.40% |
| occlusion | 43.54% | 62.59% | 55.26% | 90.00% | 34.38% |
| night | 57.13% | 75.22% | 71.37% | 95.84% | 60.75% |

Ảnh thời tiết **tạo mới trong RAM từ đúng 327 ảnh test Dataset v3**, seed 42, dùng `02_augmentation/augment_weather.py`; không sửa dataset gốc, không tải ảnh mới và không train bằng test. Không dùng lại bộ weather v2 vì chỉ 275/327 ảnh nguồn khớp split v3. Không nén JPEG lại nên đây là stress test in-memory, không so trực tiếp với benchmark weather JPEG cũ. Bbox đánh giá giữ nguyên; chỉ clamp sai số biên ≤1e-6 và inset 1e-7 khi gọi Albumentations. Mức che mỗi bbox được validator kiểm tra. Ảnh tổng hợp từ test không phải quan sát thời tiết/camera độc lập.

## Truy vết và giới hạn

- `protocol.json`: SHA256 clean lists, checkpoint, kiểm tra toàn bộ 1.964 ảnh/nhãn val/test theo fingerprint lưu trước train.
- `roi_clean_metrics.json`, `yolo_clean_metrics.json`, `yolo_weather_metrics.json`: đầy đủ số mẫu, lớp thiếu, recall từng lớp và số nhóm cảnh. File JSON từng detector kèm confusion matrix CSV.
- Mỗi lớp sạch chỉ 1–4 nhóm cảnh; val sạch vốn đã tham gia chọn checkpoint. Chưa kiểm chứng trùng nguồn pretrain VR-TSD. Không gọi đây là holdout độc lập hoặc khẳng định số giảm chỉ do rò rỉ: phân bố lớp/cảnh cũng thay đổi.
- ROI test sạch giảm FP32→INT8: Top-1 **71,06%→68,09%**, F1 **70,55%→66,32%**. Báo cáo trung thực; chưa tự ý QAT/train model mới trước hạn khóa demo.
- Theo Issue #28: demo chính **ROI 11 lớp INT8**; YOLO là đối chứng GPU/Edge mạnh, ESPDet tạm gác. **Không có số đo bo ROI mới** nên chưa đánh dấu verified, không tự tuyên bố FPS/RAM/soak đạt.
- Phần Trung hoàn tất chấm lại; cần Sơn rà chênh CSV INT8 với báo cáo S8, Duy gửi đo bo và Hôn/Khang dùng số liệu cùng giới hạn khi đóng slide/báo cáo.

## Chạy lại

Cần dataset v3, cached predictions/checkpoint epoch 17 từ lần bàn giao và dependencies Albumentations 2.x. Chạy từ root repo:

```powershell
python 03_models_benchmark/detection/evaluate_clean_weather.py --assets-root PATH_TO_TRAINING_WORKSPACE --output runs/issue25_clean_weather
# Chỉ chấm lại tập sạch, không chạy inference thời tiết:
python 03_models_benchmark/detection/evaluate_clean_weather.py --assets-root PATH_TO_TRAINING_WORKSPACE --output runs/issue25_clean_weather --skip-weather
```

Script đọc CSV FP32/INT8 và clean lists từ repo đang chạy; dùng ảnh/cache/checkpoint trong `--assets-root`. Mặc định không tune lại bất kỳ tham số nào. Không commit weights, ảnh hoặc predictions JSONL lớn.
