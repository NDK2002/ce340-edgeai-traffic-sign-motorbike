# Báo cáo train ROI Classifier MobileNetV2 (T8)

- Thời điểm: 2026-12-06T07:44:42+00:00
- Cấu hình: MobileNetV2 alpha=0.5, input 128×128, 13 đầu ra.
- Khởi tạo backbone từ ImageNet; fine-tune bằng train split, chọn checkpoint theo Macro-F1 trên validation.
- Đầu vào model: `float32` trong `[-1, 1]`; đầu ra: xác suất `[1, 13]` khi dùng SavedModel.
- Chọn checkpoint theo Macro-F1 validation; test không dùng để chọn checkpoint.

## So sánh cấu hình trên validation

| Cấu hình | Val Top-1 | Val Macro-F1 | Test Top-1 | Test Macro-F1 |
|---|---:|---:|---:|---:|
| Bản gốc α=0.50, 128×128 | 81.66% | 75.33% | 72.33% | 62.23% |
| Fine-tune sâu α=0.50, 128×128 | 85.30% | 79.85% | 75.83% | 67.51% |
| Ghép nền và cân bằng loss α=0.50, 128×128 | 86.75% | 83.35% | 80.00% | 77.76% |
| ImageNet mới và ghép nền α=0.50, 128×128 | 86.59% | 83.34% | 77.50% | 73.83% |

Chọn cấu hình theo Macro-F1 validation cao nhất; không dùng test để chọn cấu hình.

Bản được chọn: roi_classifier_context_balanced; fine-tune 90 layer cuối, learning rate 2e-05, class-weight power 0.25; giữ BatchNormalization ở inference. Có 2764 ảnh ghép thêm từ foreground/nền train; 1838 ảnh val/test được giữ nguyên. Ảnh tăng cường không phải quan sát độc lập hoặc ảnh OV3660 mới. Các run warm-start giữ checkpoint đầu vào nếu không vượt Macro-F1 validation; những dòng điểm bằng nhau có thể là cùng checkpoint được giữ lại, không phải kết quả train độc lập.

## Kết quả

| Split | Số ảnh | Top-1 Accuracy | Macro-F1 (lớp có mẫu) | Báo nhầm nền | Bỏ sót biển thành nền |
|---|---:|---:|---:|---:|---:|
| val | 1238 | 86.75% | 83.35% | 9.20% | 6.06% |
| test | 600 | 80.00% | 77.76% | 18.00% | 8.00% |

## Đối chiếu mục tiêu T8

- Mục tiêu nhóm: Top-1 Accuracy và Macro-F1 ≥ 85% trên các lớp có mẫu.
- Kết quả test: Top-1 80.00%, Macro-F1 77.76%; **chưa đạt mục tiêu**.

## Phạm vi đánh giá và giới hạn dữ liệu

- Macro-F1 test tính trên 11 lớp có mẫu test: cam_di_nguoc_chieu, cam_re_trai, cam_re_phai, cam_quay_dau, cam_xe_mo_to, vong_xuyen, toc_do_40, toc_do_50, toc_do_60, di_cham, background.
- Lớp `huong_di_thang` không có ảnh ở bất kỳ split nào; model không thể học hoặc đánh giá lớp này.
- Lớp `giao_nhau_den_tin_hieu` có ảnh train nhưng không có val/test; không có kết quả độc lập cho lớp này.
- Đánh giá này đo phân loại crop đã được cung cấp; không đo khả năng detector tìm đúng ROI trong khung hình.
- Báo nhầm nền trong bảng là tỷ lệ crop nền bị argmax thành biển; chưa áp dụng ngưỡng và xác nhận 3 khung, không phải tỷ lệ cảnh báo nhầm trên thiết bị.
- Ghi chú tập test: Test đã được quan sát ở các lần thử trước; đây là benchmark tái sử dụng, không phải holdout mới. Cần tập camera/độc lập mới để xác nhận.
- Mô hình chưa lượng tử hóa INT8 và chưa được xác nhận chạy trên ESP32-S3; phần đó thuộc bước TinyML/phần cứng.

## Phân bố dữ liệu

| Lớp | Train | Val | Test |
|---|---:|---:|---:|
| cam_di_nguoc_chieu | 668 | 130 | 49 |
| cam_re_trai | 480 | 52 | 26 |
| cam_re_phai | 490 | 49 | 27 |
| cam_quay_dau | 324 | 45 | 22 |
| cam_xe_mo_to | 683 | 111 | 52 |
| huong_di_thang | 0 | 0 | 0 |
| vong_xuyen | 168 | 18 | 13 |
| toc_do_40 | 541 | 67 | 34 |
| toc_do_50 | 587 | 85 | 43 |
| toc_do_60 | 888 | 171 | 83 |
| giao_nhau_den_tin_hieu | 54 | 0 | 0 |
| di_cham | 658 | 97 | 51 |
| background | 1389 | 413 | 200 |
