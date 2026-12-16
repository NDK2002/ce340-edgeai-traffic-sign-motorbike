# Khai thác nền khó và tối ưu theo ngưỡng 0,6 - 06/12

## Kết quả và quyết định

Đã thử thêm dữ liệu nền khó, hai cách train và hiệu chỉnh confidence. **Chưa có phương án vượt bản tham chiếu theo tiêu chí đã chọn**, nên giữ nguyên weights và ngưỡng firmware. Target 85% vẫn chưa đạt; chưa INT8 hoặc chạy trên camera/bo thật.

Bản tham chiếu là `roi_classifier_context_balanced`, được xét theo luồng có ngưỡng 0,6: test Top-1 **80,50%**, Macro-F1 **77,66%**. Bản ứng viên chữ số tổng hợp ở báo cáo trước vẫn có raw test 80,33% / 79,39%, nhưng không được thay thế tham chiếu vì kết quả sau ngưỡng kém hơn. Các kết quả cũ được giữ nguyên.

## Dữ liệu bổ sung

- Chỉ quét **2.307 ảnh train toàn cảnh**, không khai thác val/test để tạo mẫu.
- Tìm vùng bằng header C++ quét màu hiện có, dùng classifier tham chiếu phát hiện lỗi confidence ≥0,6. Tìm được 499 ứng viên nhầm; chọn 400 crop, giới hạn một crop/ảnh nguồn và luân phiên các lớp bị nhầm.
- Loại tất cả crop giao với bbox biển đã gán nhãn, thêm lề an toàn 8 px ở kích thước VGA.
- Rà 400 thumbnail, loại bảo thủ **18 crop giống biển báo hoặc không đủ rõ để chắc nhãn nền**. Giữ **382 crop**: đèn hậu, áo mưa, mũ, bảng chữ, biển ngoài phạm vi… Xem `roi_hard_background_exclusions.csv`.
- Nhãn dựa trên annotation và rà ảnh của nhóm thực hiện; chưa được người quản lý dữ liệu kiểm tra độc lập. Không khẳng định annotation gốc đã bao quát mọi biển.
- Train: 4.166 crop gốc + 2.764 tăng cường trước + 382 nền khó = **7.312 crop**. 382 ảnh nguồn khác nhau không đồng nghĩa 382 cảnh/video độc lập; nhiều frame vẫn tương tự nhau.
- **1.838 ảnh val/test và nhãn giữ nguyên**, kiểm tra fingerprint SHA256 giống bộ ROI gốc. Không có ảnh OV3660 mới.

## Huấn luyện

Giữ MobileNetV2 α=0,50, 128×128. Checkpoint và EarlyStopping lần này chọn bằng **Macro-F1 validation sau ngưỡng 0,6 cố định**, không lẫn với điểm raw argmax.

| Thử nghiệm | Cấu hình | Số epoch thực chạy | Macro-F1 val tốt nhất của epoch mới @0,6 |
|---|---|---:|---:|
| Tham chiếu | Điểm xuất phát | - | **82,71%** |
| Fine-tune backbone | 90 layer cuối, LR 5e-6 | 7 | 82,18% |
| Chỉ train lớp phân loại | Backbone đóng băng, head LR 1e-4 | 10 | 82,09% |

Cả hai lượt đều giữ checkpoint điểm xuất phát vì không vượt 82,71%. Đã so sánh toàn bộ tensor weights và xác nhận **bằng chính xác bản tham chiếu**; không gọi đó là hai model mới đạt cùng điểm. Báo cáo raw sau cùng vẫn 80,00% Top-1 / 77,76% Macro-F1 test; sau ngưỡng 0,6 vẫn 80,50% / 77,66%.

Lượt đầu đã train xong nhưng bước xuất SavedModel lỗi do file nguồn được sửa lúc tiến trình đang chạy khiến AutoGraph đọc sai đoạn mã. Checkpoint được giữ, đã đánh giá/xuất lại ở `runs/roi_classifier_hard_background_recovered`. Hàm phục vụ xuất model nay dùng `autograph=False` vì chỉ gọi graph và trả tensor, tránh lỗi kiểm tra nguồn này; đã kiểm tra signature batch 1 và tính tương đương số. Lượt head hoàn tất và xuất bình thường.

## Hiệu chỉnh độ tin tưởng

Thử temperature T ∈ {0,75; 1; 1,25; 1,5; 2; 3}, chọn T và ngưỡng **chỉ trên validation**, đóng băng hai tham số trước khi đọc logits test. Giới hạn đề xuất để thử: nền→biển ≤5%, biển→nền ≤15% trên validation.

Chọn T=3, ngưỡng ≈0,45497. Validation đạt nền→biển 4,60%, biển→nền 13,33%, Macro-F1 82,58%. Kết quả test:

| Policy | Top-1 | Macro-F1 | Nền→biển | Biển→nền |
|---|---:|---:|---:|---:|
| Tham chiếu T=1, ngưỡng 0,6 | **80,50%** | **77,66%** | 14,50% | **10,25%** |
| T=3, ngưỡng đã chọn trên val | 78,67% | 75,27% | **12,00%** | 16,50% |

Giảm nhầm nền nhưng bỏ sót nhiều hơn và giảm điểm tổng: **không áp dụng policy này**. Các tỷ lệ là trên từng crop, chưa lọc 3 khung và không phải tỷ lệ còi báo nhầm trên bo. Test là benchmark đã được quan sát ở các lần trước, không phải holdout mới.

## Tệp và tái lập

- `roi_hard_background_mining_summary.json`: nguồn và thống kê dữ liệu.
- `roi_hard_background_verification.json`: weights không đổi, fingerprint split, kiểm tra export.
- `roi_temperature_analysis.json` / `roi_temperature_trials.csv`: kết quả calibration đã đóng băng.
- `runs/roi_hard_background_experiment_20261206/roi_hard_background_review.zip`: phần dữ liệu bổ sung và mã để review, **không phải model mới để thay trên thiết bị**, không kèm lại toàn bộ dataset gốc.

Tạo lại phần nền bổ sung (dùng output mới; cần dữ liệu train và checkpoint tham chiếu):

```sh
python 03_models_benchmark/roi/mine_roi_hard_negatives.py --output 01_dataset/processed/roi_hard_background_repeat --exclude-review-csv 03_models_benchmark/roi_experiments/hard_background/roi_hard_background_exclusions.csv
python 03_models_benchmark/roi/train_roi_classifier.py --dataset 01_dataset/processed/roi_hard_background_repeat --alpha 0.5 --imgsz 128 --warm-start runs/roi_classifier_context_balanced/best.keras --head-epochs 0 --fine-tune-epochs 12 --fine-tune-layers 90 --fine-tune-lr 0.000005 --class-weight-power 0.25 --selection-confidence 0.6 --output runs/roi_hard_background_repeat
```

Danh sách loại thủ công gắn với thứ tự ứng viên của đúng dữ liệu/model trong lần này; nếu đổi đầu vào, cần rà lại ảnh thay vì dùng mù danh sách cũ.

Các lượt gần đây cho thấy cần thêm **cảnh thật đa dạng và ảnh camera OV3660** để kiểm chứng/cải thiện tiếp; chưa có bằng chứng tăng epoch trên cùng tập hiện tại giúp đạt target. Không đưa ảnh test vào train hoặc sửa nhãn theo dự đoán chỉ để tăng điểm.
