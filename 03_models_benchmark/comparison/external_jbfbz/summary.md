# ROI Classifier INT8 trên tập kiểm tra ngoài

- Ngày chạy: `2026-12-14`
- Model: `traffic_sign_model_int8.tflite` (SHA-256 `8400f48a...`), argmax trực tiếp, chưa áp luật cảnh báo 3 khung.
- Crop: `01_dataset/external_roi/jbfbz` (`manifest.csv`), 1 crop cho mỗi biển của mỗi ảnh gốc.
- **Ảnh sạch** = valid/test của nguồn (không augment). **Ảnh train** = bản train của nguồn, đã bị Roboflow thêm nhiễu/mờ/đổi sáng; chọn bản ít nhiễu nhất nhưng vẫn khác ảnh thật.
- Mọi ảnh nguồn đã qua *auto-contrast* của Roboflow, khác ảnh camera thật.

### Ảnh sạch (352 crop) - số chính

| Lớp | Crop | Đúng | Recall | Cụm cảnh | Nhầm nhiều nhất |
| :--- | ---: | ---: | ---: | ---: | :--- |
| `cam_di_nguoc_chieu` | 75 | 75 | 100.0% | 34 | - |
| `vong_xuyen` | 26 | 12 | 46.2% | 12 | `background` 9, `toc_do_40` 2 |
| `toc_do_60` | 12 | 6 | 50.0% | 11 | `toc_do_40` 5, `background` 1 |
| `background` | 239 | 214 | 89.5% | 71 | `cam_quay_dau` 14, `toc_do_50` 5 |
| **Tổng lớp biển (không tính nền)** | **113** | **93** | **82.3%** | | |

Nền bị nhận thành biển (báo nhầm nếu qua luật 3 khung): **25/239** (10.5%). Theo lớp nguồn:

- `No U-turn`: 22/29 nhận thành biển (`cam_quay_dau` 14, `toc_do_50` 5)
- `No stopping`: 0/62 nhận thành biển (-)
- `No waiting`: 3/148 nhận thành biển (`cam_xe_mo_to` 1, `cam_re_trai` 1)

### Ảnh train đã augment (770 crop) - tham khảo

| Lớp | Crop | Đúng | Recall | Cụm cảnh | Nhầm nhiều nhất |
| :--- | ---: | ---: | ---: | ---: | :--- |
| `cam_di_nguoc_chieu` | 190 | 178 | 93.7% | 45 | `background` 12 |
| `vong_xuyen` | 24 | 9 | 37.5% | 5 | `toc_do_40` 6, `background` 4 |
| `toc_do_60` | 63 | 10 | 15.9% | 40 | `toc_do_40` 44, `toc_do_50` 7 |
| `background` | 493 | 468 | 94.9% | 86 | `cam_quay_dau` 8, `cam_re_trai` 7 |
| **Tổng lớp biển (không tính nền)** | **277** | **197** | **71.1%** | | |

Nền bị nhận thành biển (báo nhầm nếu qua luật 3 khung): **25/493** (5.1%). Theo lớp nguồn:

- `No U-turn`: 21/25 nhận thành biển (`cam_quay_dau` 8, `cam_re_trai` 5)
- `No stopping`: 1/165 nhận thành biển (`di_cham` 1)
- `No waiting`: 3/303 nhận thành biển (`cam_re_trai` 2, `cam_xe_mo_to` 1)
