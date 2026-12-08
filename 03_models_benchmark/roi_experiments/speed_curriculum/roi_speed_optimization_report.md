# Tối ưu lớp tốc độ và lọc confidence — 06/12

## Kết luận

Ứng viên `MobileNetV2 alpha=0.50, 128×128` có cải thiện nhỏ ở **phân loại chưa lọc confidence**, đặc biệt lớp tốc độ 50. Tuy nhiên, tại ngưỡng firmware 0,6, accuracy và Macro-F1 test giảm do bỏ sót thêm biển. **Chưa thay bản tham chiếu và chưa áp dụng các ngưỡng mới vào firmware.** Không coi ứng viên đã đạt mục tiêu 85% hoặc đã phù hợp camera thật.

## Thử nghiệm

1. Tăng trọng số loss từ lỗi validation: lớp 1 ×1,5; lớp 7 ×0,8; lớp 8 ×1,5; lớp 9 ×1,15; nền ×1,5. Không vượt Macro-F1 validation 83,35% của điểm xuất phát; checkpoint tốt nhất vẫn là model đầu vào. Điểm bằng nhau không phải hai model độc lập đạt cùng kết quả.
2. Thêm **1.000 ảnh tổng hợp chỉ vào train**: 200 ảnh mỗi loại 40/50/60, cùng 100 ảnh mỗi loại ngoài phạm vi 30/70/80/100 gán lớp nền. Dùng font có sẵn trên máy, nền từ scene train, biến đổi góc, ánh sáng và độ phân giải. Cộng với 2.764 ảnh tăng cường trước: train có 7.930 ảnh, gồm 4.166 ảnh gốc và 3.764 ảnh tăng cường/tổng hợp. Val 1.238 và test 600 ảnh giữ nguyên nhãn/nội dung.
3. Fine-tune 90 layer cuối, LR `1e-5`, class-weight power `0.25`, hệ số nền `1.2`, khởi tạo từ bản ghép nền trước. Chọn checkpoint theo Macro-F1 validation, dừng sớm ở epoch 8; checkpoint được giữ từ epoch 3.
4. Chọn ngưỡng chung và ngưỡng theo lớp trên **validation trước khi đánh giá test**. Thử giới hạn đề xuất: nền→biển ≤5%, biển→nền ≤15%. Đây là tiêu chí thử nghiệm, không phải tiêu chuẩn đã được trưởng nhóm chốt.

## Kết quả model chưa lọc confidence

| Chỉ số | Bản tham chiếu ghép nền | Ứng viên thêm chữ số |
|---|---:|---:|
| Val Top-1 | 86,75% | 86,51% |
| Val Macro-F1 | 83,35% | 83,51% |
| Test Top-1 | 80,00% | 80,33% |
| Test Macro-F1 | 77,76% | 79,39% |
| Test nền→biển | 18,00% | 17,00% |
| Test biển→nền | 8,00% | 9,50% |

Mức tăng validation nhỏ (0,16 điểm phần trăm Macro-F1), chưa có nhiều seed hoặc tập camera độc lập để kết luận tăng ổn định. Test đã được quan sát trong các lần thử trước; đây là benchmark tái sử dụng, không phải holdout mới.

Lớp `toc_do_50`: số ảnh test nhận đúng tăng **6/43 → 13/43**; recall **13,95% → 30,23%**, F1 **24,49% → 46,43%**. Vẫn bỏ sót 30/43 ảnh, chưa giải quyết được lớp này. Một số lớp khác giảm, ví dụ `cam_quay_dau` và `toc_do_60`; xem CSV per-class thay vì chỉ nhìn điểm tổng.

## Đánh đổi sau confidence

Các số dưới đây là **trên từng crop**, chưa áp dụng xác nhận 3 khung và không phải tỷ lệ còi báo nhầm trên thiết bị.

| Model / policy | Test Top-1 | Test Macro-F1 | Nền→biển | Biển→nền |
|---|---:|---:|---:|---:|
| Tham chiếu, ngưỡng 0,6 | 80,50% | 77,66% | 14,50% | 10,25% |
| Ứng viên, ngưỡng 0,6 | 78,83% | 76,80% | 13,50% | 15,00% |
| Ứng viên, ngưỡng chung ≈0,67455 | 78,83% | 76,25% | 11,00% | 17,50% |
| Ứng viên, ngưỡng riêng theo lớp | 77,83% | 75,40% | 12,50% | 17,25% |

Ngưỡng chung không đạt đồng thời hai giới hạn đề xuất trên validation; fallback giảm lỗi nền trong ngân sách bỏ sót nhưng vẫn ghi `constraints_feasible_on_validation=false`. Ngưỡng theo lớp đạt giới hạn trên validation (nền→biển 4,84%, biển→nền 14,06%) nhưng không duy trì được trên test. Không diễn giải là đã giảm nhầm nền mà không mất recall; chưa khuyến nghị dùng các ngưỡng thử nghiệm này trên bo.

## Bàn giao và bước tiếp theo

- Gói `runs/week7_roi_speed_candidate_20261206/week7_roi_speed_candidate.zip` là **ứng viên FP32 để review**, không ghi đè gói tham chiếu trước. Có Keras/SavedModel batch 1, mapping lớp, calibration chỉ từ train và số liệu các thử nghiệm.
- Giữ các báo cáo tham chiếu `roi_classifier/roi_classifier_report.md` / `roi_classifier/roi_classifier_metrics.json`; kết quả mới nằm ở `roi_speed_candidate_metrics.json`, `roi_speed_confidence_analysis.json` và CSV liên quan trong cùng thư mục `roi_experiments/speed_curriculum/`.
- Cần đánh giá lại ngưỡng bằng **model INT8** và ảnh camera OV3660 thật. Chưa có dữ liệu này, chưa lượng tử hóa và chưa đo trên bo.
- Lớp 5 vẫn không có mẫu; lớp 10 gốc chỉ có 18 ảnh train và không có val/test. Ảnh tăng cường không tạo ra bằng chứng độc lập cho các lớp này.
- Tự tìm vị trí/cắt biển vẫn là bước riêng của luồng camera; cải thiện phân loại crop không chứng minh khả năng nhận diện toàn khung hình.
