# Báo cáo train ROI Classifier MobileNetV2 (T9, 11 lớp)

> **Cập nhật 11/12 (kiểm định tập sạch):** các số val/test đầy đủ bên dưới có rò rỉ cảnh so với train đã được Khang xác minh. Giữ nguyên để truy vết; xem [đánh giá tập sạch, cùng checkpoint/ngưỡng](../comparison/issue25_clean_weather/README.md): FP32 test sạch Top-1 **71,06%**, Macro-F1 **70,55%**, trên 235 crop và 7 lớp có mẫu. Không so trực tiếp F1 full 11 lớp với clean thiếu lớp; báo cáo mới có cột full trên cùng danh sách lớp.

- Thời điểm: 2026-12-08T17:52:53+00:00
- Cấu hình: MobileNetV2 alpha=0.5, input 128×128, 11 đầu ra.
- Khởi tạo backbone từ ImageNet; fine-tune bằng train split, chọn checkpoint theo Macro-F1 trên validation.
- Đầu vào model: `float32` trong `[-1, 1]`; đầu ra: xác suất `[1, 11]` khi dùng SavedModel.
- Chọn checkpoint theo Macro-F1 validation; test không dùng để chọn checkpoint.

## Kết quả

| Split | Số ảnh | Top-1 Accuracy | Macro-F1 (lớp có mẫu) | Báo nhầm nền | Bỏ sót biển thành nền |
|---|---:|---:|---:|---:|---:|
| val | 1221 | 88.04% | 87.17% | 11.55% | 6.39% |
| test | 602 | 81.89% | 77.37% | 11.44% | 4.99% |

## Đối chiếu mục tiêu T8

- Mục tiêu nhóm: Top-1 Accuracy và Macro-F1 ≥ 85% trên các lớp có mẫu.
- Kết quả test: Top-1 81.89%, Macro-F1 77.37%; **chưa đạt mục tiêu**.

## Phạm vi đánh giá và giới hạn dữ liệu

- Macro-F1 test tính trên 11 lớp có mẫu test: cam_di_nguoc_chieu, cam_re_trai, cam_re_phai, cam_quay_dau, cam_xe_mo_to, vong_xuyen, toc_do_40, toc_do_50, toc_do_60, di_cham, background.
- Đánh giá này đo phân loại crop đã được cung cấp; không đo khả năng detector tìm đúng ROI trong khung hình.
- Báo nhầm nền trong bảng là tỷ lệ crop nền bị argmax thành biển; chưa áp dụng ngưỡng và xác nhận 3 khung, không phải tỷ lệ cảnh báo nhầm trên thiết bị.
- Mô hình chưa lượng tử hóa INT8 và chưa được xác nhận chạy trên ESP32-S3; phần đó thuộc bước TinyML/phần cứng.

## Phân bố dữ liệu

| Lớp | Train | Val | Test |
|---|---:|---:|---:|
| cam_di_nguoc_chieu | 673 | 124 | 50 |
| cam_re_trai | 480 | 52 | 26 |
| cam_re_phai | 488 | 51 | 27 |
| cam_quay_dau | 324 | 45 | 22 |
| cam_xe_mo_to | 685 | 109 | 52 |
| vong_xuyen | 168 | 18 | 13 |
| toc_do_40 | 541 | 67 | 34 |
| toc_do_50 | 586 | 86 | 43 |
| toc_do_60 | 892 | 167 | 83 |
| di_cham | 660 | 95 | 51 |
| background | 1385 | 407 | 201 |
