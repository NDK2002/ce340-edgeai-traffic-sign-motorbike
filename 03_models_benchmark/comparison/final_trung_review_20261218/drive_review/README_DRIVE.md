# Chỉ mục bàn giao CE340 — Nhóm 007

Cập nhật 18/12/2026. Đây là file đã chuẩn bị để đặt ở thư mục gốc Drive. Tên/thư mục lưu trữ bên dưới là **phương án cần áp dụng**, chưa xác nhận đã di chuyển trên Drive.

| Gói | Dùng cho phần nào | Trạng thái |
|---|---|---|
| `datasets/ce340_dataset_v3.zip` | Dataset hiện hành 3.275 ảnh, 4.177 bbox; phần dữ liệu và đánh giá YOLO v3 | Giữ ở dữ liệu hiện hành |
| `datasets/ce340_roi_cls_v2.zip` | Crop cho ROI 11 lớp, 1.221 val / 602 test | Giữ ở dữ liệu hiện hành |
| `AI_Models_Handoff/ROI_MobileNetV2_11classes_v2.zip` | FP32 ROI v2, batch 1, calibration 150 crop train; Bảng 4.1 và Slide 10 | Model huấn luyện tham chiếu |
| `AI_Models_Handoff/ce340_week8_s8_roi11_int8_handoff_v2.zip` | INT8 S8 và FP32 TFLite do Sơn đóng gói; Slide 11, Bảng 4.4–4.5, phụ lục 17–18 | Gói TinyML hiện hành, không thay bằng bản v1 |
| `AI_Models_Handoff/YOLOv8n_VRTSD_10classes_v3.zip` | Mốc đối chứng toàn ảnh: test mAP@0.5 73,69%, conf 0,531; Bảng 4.1/Slide 10 | Chưa kiểm chứng ESP32; chưa xác minh trùng nguồn pretrain |
| `Week6_T5_T6/ce340_week6_real_handoff.zip` | Bảng Đợt 1: SSD/YOLO 160/YOLO 320 và số test/thời tiết cũ | Giữ để truy vết bảng lịch sử |
| `Week6_T5_T6/ce340_week6_test_weather.zip` | Kịch bản thời tiết Tuần 6, không phải weather v3 | Giữ để truy vết |
| `ce340_k5_3_demo_bench.zip` | Ảnh/video **đầu vào** bàn test 63 mẫu | Giữ; kết quả/log bo nằm trong repo, không nằm trong ZIP này |
| `_luu_tru/week7_roi_optimized_handoff.zip` | ROI v1 13 đầu ra: val 85,30% / test 75,83% | Lịch sử, không phải ROI v2/S8 |
| `_luu_tru/ce340_dataset_v1.zip`, `ce340_dataset_v2.zip`, `ce340_roi_cls_v1.zip` | Các phiên bản dữ liệu cũ | Lưu trữ; không dùng nhầm để chạy lại v3 |
| `_luu_tru/ce340_espdet_pico_localizer_handoff.zip` | Detector một lớp thử nghiệm, test AP50 18,71% | Chưa dùng cho demo cuối |
| `_luu_tru_tuan4_mock/TUAN4_CHI_KIEM_TRA_QUY_TRINH_mock_outputs.zip` | Chạy thử pipeline 5 ảnh, train=val=test | **Không phải benchmark thật**, không dùng cho kết luận độ chính xác |

Số liệu chuẩn và lệnh mở lại: `03_models_benchmark/comparison/final_trung_review_20261218/README.md` trong repo. Metric classifier và detector khác nhau; số trên máy tính không phải FPS của ESP32. Kết quả playlist chọn lọc không thay cho toàn bộ bench.

Số `86,75% / 80,00%` trong lịch sử là bản ghép nền `roi_classifier_context_balanced`, không phải gói `week7_roi_optimized_handoff.zip`. Nguồn checkpoint và SHA256 đã được lưu trong repo.

Thời tiết v3 được chạy lại sau gói bàn giao 09/12; xem `03_models_benchmark/comparison/issue25_clean_weather/` trong repo, không suy ra rằng ZIP YOLO cũ tự chứa toàn bộ báo cáo bổ sung.
