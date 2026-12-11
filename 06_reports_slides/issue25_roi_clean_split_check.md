# Đối chiếu ROI Classifier 11 lớp (FP32 & INT8) trên tập val/test sạch — Issue #25 (Phương án B)

- **Ngày chạy đối chiếu:** 11/12/2026
- **Trạng thái xác minh:** Đã chạy tự động trên 4 tệp CSV dự đoán từng crop đóng băng (commit `1817477`) kết hợp `clean_val.csv` / `clean_test.csv` từ **PR #29** (`01_dataset/issue25_tap_val_test_sach.md`) và **đã đối chiếu khớp tuyệt đối (`0,00 pp`) với kết quả PR #30 của Phạm Thành Trung** (`03_models_benchmark/comparison/issue25_clean_weather/README.md`, gồm cả chấm sạch & 4 kịch bản thời tiết cho **YOLOv8n VR-TSD 640**).
- **Nguyên tắc thực hiện (tuân thủ Mục 5 của `issue25_tap_val_test_sach.md`):** giữ nguyên dự đoán `argmax` đã đóng băng (không chọn lại checkpoint/ngưỡng), tách rõ nhãn *tập đầy đủ (có rò rỉ)* và *tập sạch*, tính Macro-F1 trên đúng danh sách lớp có mặt và so song song với tập đầy đủ trên cùng danh sách lớp đó.
- **Lưu ý bộ giải mã ảnh bản INT8:** Tệp `04_tinyml_optimization/roi_classifier_int8_predictions_{val,test}.csv` (commit `1817477`) cho kết quả tập đầy đủ là `86,08%` Top-1 / `83,46%` Macro-F1 (val) và `77,74%` / `72,56%` (test), lệch nhỏ so với báo cáo `[S8]` đọc ảnh bằng `PIL.Image` (`86,40%` / `84,01%` val và `77,57%` / `71,89%` test). Mọi độ lệch `Δ` của INT8 dưới đây đều tính **cùng một bộ CSV** để bảo đảm công bằng tuyệt đối.

## 1. Bảng tổng hợp tập đầy đủ (có rò rỉ) vs tập sạch (Issue #25 B)

> **Ưu tiên đọc `test` sạch** (`7` lớp, `235` crop = `150` biển + `85` nền) vì `val` đã dùng chọn checkpoint nên `val` sạch (`9` lớp, `332` crop = `185` biển + `147` nền) vẫn hơi lạc quan. Ngoài ra, mỗi lớp sạch chỉ còn `1–4` nhóm cảnh nên phương sai theo lớp lớn — tập sạch dùng để ước lượng mức lạc quan do rò rỉ, không thay thế hoàn toàn tập đầy đủ.

| Split & Phạm vi lớp | Mô hình | Tập đầy đủ: Top-1 (11 lớp) | Tập sạch: Top-1 | `Δ` Top-1 (vs đầy đủ 11 lớp) | Tập đầy đủ: Macro-F1 *(cùng tập lớp sạch)* | Tập sạch: Macro-F1 *(cùng tập lớp)* | `Δ` Macro-F1 *(mức lạc quan rò rỉ)* | Tập sạch: BG FP / Sign FN |
| :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| **Test** (`7` lớp sạch: `0,2,3,4,7,8,10`; `235/602` crop) | ROI 11 lớp **FP32** | 81.89% | **71.06%** | -10.83 pp | 78.03% | **70.55%** | **-7.48 pp** | 12.94% / 8.00% |
| **Test** (`7` lớp sạch: `0,2,3,4,7,8,10`; `235/602` crop) | ROI 11 lớp **INT8** *(CSV)* | 77.74% | **68.09%** | -9.66 pp | 73.51% | **66.32%** | **-7.19 pp** | 12.94% / 10.67% |
| **Val** (`9` lớp sạch: `0,2,4,5,6,7,8,9,10`; `332/1.221` crop) | ROI 11 lớp **FP32** | 88.04% | **80.72%** | -7.32 pp | 89.59% | **75.55%** | **-14.04 pp** | 18.37% / 5.95% |
| **Val** (`9` lớp sạch: `0,2,4,5,6,7,8,9,10`; `332/1.221` crop) | ROI 11 lớp **INT8** *(CSV)* | 86.08% | **80.12%** | -5.96 pp | 87.71% | **74.48%** | **-13.23 pp** | 16.33% / 11.35% |

### Đối chiếu FP32 vs INT8 ngay trên tập sạch
- **Test sạch (`235` crop, 7 lớp):** INT8 đạt `68.09%` Top-1 / `66.32%` Macro-F1 — lệch `-2.98 pp` Top-1 và `-4.24 pp` Macro-F1 so với FP32 (`71.06%` / `70.55%`); tỷ lệ khớp `argmax` đạt **`91.91%`** (`216/235`).
- **Val sạch (`332` crop, 9 lớp):** INT8 đạt `80.12%` Top-1 / `74.48%` Macro-F1 — lệch `-0.60 pp` Top-1 và `-1.07 pp` Macro-F1 so với FP32 (`80.72%` / `75.55%`); tỷ lệ khớp `argmax` đạt **`93.67%`** (`311/332`).
- **Dự đoán rơi vào lớp vắng mặt:** Trên test sạch có `51` crop (FP32) và `54` crop (INT8) bị dự đoán nhầm sang 4 lớp vắng mặt (`cam_re_trai`, `vong_xuyen`, `toc_do_40`, `di_cham`) — chủ yếu là `toc_do_50` bị nhầm sang `toc_do_40` và `cam_quay_dau` / `cam_re_phai` bị nhầm sang `cam_re_trai`.

## 2. Chi tiết theo từng lớp — Test sạch (`7` lớp, ưu tiên đọc)

- Các lớp **không có mẫu sạch** trong `test`: `cam_re_trai`, `vong_xuyen`, `toc_do_40`, `di_cham`.

| ID | Lớp | Crop sạch (nhóm cảnh) | FP32 Recall (sạch / đầy đủ) | FP32 F1 (sạch / đầy đủ) | INT8 Recall (sạch / đầy đủ) | INT8 F1 (sạch / đầy đủ) |
| ---: | :--- | :---: | :---: | :---: | :---: | :---: |
| 0 | `cam_di_nguoc_chieu` | 35 (3 nhóm) | 100.00% / 100.00% | 100.00% / 99.01% | 100.00% / 98.00% | 100.00% / 97.03% |
| 2 | `cam_re_phai` | 21 (2 nhóm) | 57.14% / 66.67% | 70.59% / 73.47% | 66.67% / 74.07% | 73.68% / 80.00% |
| 3 | `cam_quay_dau` | 18 (1 nhóm) | 38.89% / 50.00% | 56.00% / 66.67% | 33.33% / 40.91% | 50.00% / 58.06% |
| 4 | `cam_xe_mo_to` | 10 (1 nhóm) | 60.00% / 92.31% | 66.67% / 94.12% | 60.00% / 92.31% | 66.67% / 92.31% |
| 7 | `toc_do_50` | 35 (2 nhóm) | 11.43% / 23.26% | 20.51% / 37.74% | 0.00% / 9.30% | 0.00% / 16.67% |
| 8 | `toc_do_60` | 31 (1 nhóm) | 93.55% / 96.39% | 93.55% / 86.02% | 80.65% / 87.95% | 89.29% / 86.39% |
| 10 | `background` | 85 (12 nhóm) | 87.06% / 88.56% | 86.55% / 89.22% | 87.06% / 89.55% | 84.57% / 84.11% |

## 3. Chi tiết theo từng lớp — Val sạch (`9` lớp, tham chiếu)

- Các lớp **không có mẫu sạch** trong `val`: `cam_re_trai`, `cam_quay_dau`.

| ID | Lớp | Crop sạch (nhóm cảnh) | FP32 Recall (sạch / đầy đủ) | FP32 F1 (sạch / đầy đủ) | INT8 Recall (sạch / đầy đủ) | INT8 F1 (sạch / đầy đủ) |
| ---: | :--- | :---: | :---: | :---: | :---: | :---: |
| 0 | `cam_di_nguoc_chieu` | 18 (4 nhóm) | 100.00% / 100.00% | 100.00% / 99.20% | 100.00% / 100.00% | 97.30% / 98.02% |
| 2 | `cam_re_phai` | 18 (1 nhóm) | 100.00% / 86.27% | 92.31% / 83.02% | 100.00% / 80.39% | 100.00% / 88.17% |
| 4 | `cam_xe_mo_to` | 14 (1 nhóm) | 21.43% / 88.99% | 30.00% / 92.38% | 21.43% / 88.99% | 31.58% / 91.94% |
| 5 | `vong_xuyen` | 18 (2 nhóm) | 100.00% / 100.00% | 100.00% / 100.00% | 100.00% / 100.00% | 94.74% / 85.71% |
| 6 | `toc_do_40` | 40 (1 nhóm) | 95.00% / 89.55% | 91.57% / 83.92% | 97.50% / 95.52% | 90.70% / 82.58% |
| 7 | `toc_do_50` | 23 (3 nhóm) | 39.13% / 81.40% | 45.00% / 82.84% | 39.13% / 80.23% | 50.00% / 84.15% |
| 8 | `toc_do_60` | 19 (3 nhóm) | 68.42% / 86.23% | 50.98% / 85.21% | 47.37% / 76.65% | 40.91% / 81.27% |
| 9 | `di_cham` | 35 (3 nhóm) | 88.57% / 94.74% | 83.78% / 91.84% | 82.86% / 93.68% | 80.56% / 91.28% |
| 10 | `background` | 147 (22 nhóm) | 81.63% / 88.45% | 86.33% / 87.91% | 83.67% / 90.17% | 84.54% / 86.25% |

## 4. Nhận xét chính & cách diễn giải trong Báo cáo / Slide

1. **Mức lạc quan do rò rỉ cảnh là có thật (~7–14 điểm % Macro-F1):** Khi loại bỏ các nhóm cảnh trùng hoặc nghi trùng với train, Macro-F1 trên cùng tập lớp giảm **`-7,48 pp`** (FP32) / **`-7,19 pp`** (INT8) ở `test` và **`-14,04 pp`** / **`-13,23 pp`** ở `val`. Top-1 trên `test` giảm từ `81,89% → 71,06%` (FP32) và `77,74% → 68,09%` (INT8).
2. **Nguyên nhân tụt điểm tập trung ở vài biển đơn lẻ:** Lớp `toc_do_50` test sạch (`35` crop từ `2` nhóm) chỉ đạt Recall `11,43%` (FP32) và `0,00%` (INT8); `cam_xe_mo_to` sạch (`10` crop từ `1` biển `P.104` độc lập) tụt từ `92,31%` xuống `60,00%`; `cam_quay_dau` sạch (`18` crop từ `1` biển) đạt `38,89%` (FP32) / `33,33%` (INT8). Ngược lại `cam_di_nguoc_chieu` (`35` crop, `3` nhóm) giữ `100,00%` ở cả FP32 lẫn INT8.
3. **Sai số lượng tử hóa INT8 trên tập sạch thấp hơn trên tập đầy đủ:** Độ tụt Top-1 của INT8 so với FP32 trên `test` sạch là **`-2,98 pp`** (`71,06% → 68,09%`) và trên `val` sạch chỉ **`-0,60 pp`** (`80,72% → 80,12%`), với tỷ lệ khớp `argmax` `91,91%–93,67%`.
4. **Lệnh tái lập:** `python 03_models_benchmark/roi/evaluate_issue25_clean_split.py`
