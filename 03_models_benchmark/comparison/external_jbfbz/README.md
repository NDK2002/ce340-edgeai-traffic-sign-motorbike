# Tập kiểm tra ngoài `jbfbz`: ROI Classifier INT8 trên ảnh độc lập với Dataset v3 (14/12/2026)

Mục đích: đo model **đã đóng băng** (gói `ce340_week8_s8_roi11_int8_handoff.zip`, `.tflite` SHA-256 `8400f48a…`) trên ảnh không thuộc `roboflow_vn` hay `vn_dashcam`. Không train, không chỉnh ngưỡng theo tập này. Đây là **phụ lục tham khảo**, không thay số chính của báo cáo (tập test sạch Issue #25).

## Nguồn

- [Vietnamese Traffic Signs Detection](https://universe.roboflow.com/vietnamese-traffic-signs-detection-jbfbz/vietnamese-traffic-signs-detection/dataset/7) v7, CC BY 4.0, export YOLOv8 tải ngày 14/12/2026 (xem [`khao_sat_nguon_du_lieu_v4.md`](../../../01_dataset/khao_sat_nguon_du_lieu_v4.md)).
- 844 ảnh gốc sau khi gộp bản augment `.rf.<hash>` và bản `- Copy`. **Số chính chỉ lấy 278 ảnh valid/test** (không augment). 566 ảnh chỉ có bản train (đã thêm nhiễu muối tiêu, mờ, đổi sáng) để riêng làm tham khảo.
- Ánh xạ, đã kiểm tra bằng ảnh crop:

| Lớp nguồn | Đích | Ghi chú |
| :--- | :--- | :--- |
| `No going opposite` | `cam_di_nguoc_chieu` | P.102 |
| `Roundabout ahead` | `vong_xuyen` | R.303 |
| `Speed limit 60kmh` | `toc_do_60` | P.127; vài ảnh là hình vẽ/ảnh web |
| `No U-turn` | `background` | Thực chất là **P.124b** (cấm ô tô quay đầu, có hình ô tô) → mẫu âm khó, đúng quy tắc `sources.yaml` |
| `No stopping`, `No waiting` | `background` | P.130, P.131a |

Tái lập:

```powershell
python 01_dataset/tools/build_external_roi_test.py --raw 01_dataset/raw/jbfbz --out 01_dataset/external_roi/jbfbz `
  --map "No going opposite=cam_di_nguoc_chieu" "Roundabout ahead=vong_xuyen" "Speed limit 60kmh=toc_do_60" `
        "No U-turn=background" "No stopping=background" "No waiting=background"
python 03_models_benchmark/roi/evaluate_external_roi.py --model <handoff>/traffic_sign_model_int8.tflite `
  --crops 01_dataset/external_roi/jbfbz --out 03_models_benchmark/comparison/external_jbfbz
```

## Kết quả chính (ảnh sạch, 352 crop; chi tiết ở [`summary.md`](./summary.md), từng crop ở [`predictions.csv`](./predictions.csv))

| Lớp | Crop | Recall | Cụm cảnh | Nhận xét |
| :--- | ---: | ---: | ---: | :--- |
| `cam_di_nguoc_chieu` | 75 | **100%** | 34 | Tổng quát hóa tốt sang nguồn mới |
| `vong_xuyen` | 26 | **46,2%** | 12 | Nhầm sang nền 9/26. Lớp ít mẫu nhất lúc train (96 biển) |
| `toc_do_60` | 12 | **50,0%** | 11 | Nhầm sang `toc_do_40` 5/12. Trên ảnh train augment còn 15,9%, 44/63 nhầm thành 40 |
| Tổng 3 lớp biển | 113 | **82,3%** | | Chỉ 3/10 lớp, không so trực tiếp với Top-1 10 lớp |
| Nền thường (P.130/P.131a) | 210 | 98,6% đúng nền | | 3/210 báo nhầm |
| Nền khó **P.124b** | 29 | 24,1% đúng nền | 6 | **22/29 bị nhận thành biển**, 14 thành `cam_quay_dau` |

## Đọc kết quả

1. **Khớp với điểm yếu đã biết ở [K5]-3:** đọc chữ số tốc độ chưa chắc (ở đó là `toc_do_50`, ở đây 60 bị nhầm thành 40), và các lớp ít dữ liệu (`vong_xuyen`) giảm mạnh khi gặp cảnh mới.
2. **Rủi ro báo nhầm cụ thể:** biển *cấm ô tô quay đầu* (P.124b) rất giống *cấm quay đầu* (P.124a) và model gần như không phân biệt được, vì hai nguồn train chỉ có 23 biển P.124b (`roboflow_vn` 7, `vn_dashcam` 16) và chỉ một phần được lấy làm mẫu âm. Đây là lỗi nguy hiểm theo hướng báo thừa với xe máy. Hướng sửa: thêm P.124b vào nền khi xây Dataset v4.
3. **Biển cấm đỗ/dừng không gây báo nhầm** (3/210), dù có màu xanh-đỏ, cùng dạng tròn với biển cấm.
4. Giới hạn: tập nhỏ (12–75 biển mỗi lớp, nhiều frame cùng clip), ảnh đã qua auto-contrast của Roboflow, và chỉ phủ 3/10 lớp. Kết quả là crop có bbox đúng, chưa phải toàn pipeline trên bo.

## Kiểm chứng tái lập

Chạy lại cùng model trên 602 crop test v3 (`ce340_roi_cls_v2.zip`) và so với [`roi_classifier_int8_predictions_test.csv`](../../../04_tinyml_optimization/roi_classifier_int8_predictions_test.csv):

- 96,5% crop cho cùng dự đoán. Top-1: 78,07% khi chạy lại, so với 77,74% trong CSV đã lưu.
- Phần lệch nhỏ đến từ bộ giải mã JPEG (máy chạy dùng OpenCV vì `.venv` không có Pillow). Đổi kernel LiteRT (XNNPACK hay tham chiếu) không đổi kết quả đáng kể.
- Môi trường: `ai-edge-litert 2.4.1`, `numpy 2.5.5`, `opencv-python 4.11.0`.
