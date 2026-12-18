# Hoàn thiện phần Trung trước bảo vệ — 18/12/2026

Bản này kế thừa PR #37 tại `064d964`, giữ phần TinyML, Insert Citation IEEE và slide 11/17/18 của Sơn. Chưa áp dụng đề xuất giản lược slide 11 ở mục 3b vì Sơn đang chờ ý kiến nhóm. Không train, đổi checkpoint, ngưỡng hoặc firmware.

| Việc được giao | Kết quả |
|---|---|
| Sửa Slide 10 dùng model cuối | Đã thay biểu đồ Dataset v2 bằng bảng ROI FP32/INT8 val/test/full/clean từ CSV đóng băng; YOLO toàn ảnh tách riêng. Đồng bộ PPTX, PDF và lời thoại 65 giây. |
| Nguồn số ROI v1 (mục 3c.3) | Đã tải lại ZIP Drive, đối chiếu metrics khớp SHA256 và sửa Bảng 4.1 thành 85,30% val / 75,83% test. Số 86,75% / 80,00% thuộc `roi_classifier_context_balanced`, không phải gói optimized trên Drive và cũng không phải ứng viên speed curriculum. Xem `roi_v1_provenance.json` và ba JSON metrics gốc kèm theo. |
| Nguồn MACs (mục 3c.4) | Đã đếm đúng ONNX bàn giao: **4.046.208.000 MACs phần Conv**, 64 toán tử, batch 1/input 640. Lưu hash, shape, công thức và từng lớp ở `../week8_vr_tsd/onnx_compute_profile.json`. Bỏ số 4,35 G MACs cũ. Không quy đổi số MACs thành FPS. |
| Giới hạn VR-TSD (mục 3c.5) | Đã ghi trên Slide 10, README và phụ lục báo cáo Word/PDF: chưa xác minh trùng nguồn pretrain; test đã được quan sát, không phải holdout mới. Test cao hơn val không tự chứng minh rò rỉ. |
| Mock và gói cũ trên Drive (mục 3c.6–7) | Đã kiểm kê công khai theo ID, chuẩn bị README gốc, CSV kế hoạch và Apps Script. **Chưa thực hiện di chuyển hay tải README lên Drive**: phiên này chỉ có truy cập công khai đọc, không có kết nối ghi Drive. Xem `drive_review/`. |
| Đồng bộ mã nguồn trong gói nộp | Bổ sung script/bằng chứng INT8 của Sơn và các file AI mới vào `AI_TinyML`; cập nhật kiểm kê SHA256. Không đưa weights/ZIP/video mới vào Git. |

## Mở nguồn trong 30 giây

- Bảng ROI: `../issue25_clean_weather/summary.csv`; nguồn từng crop ở `../../roi_classifier/roi_classifier_predictions_{val,test}.csv` và `../../../04_tinyml_optimization/roi_classifier_int8_predictions_{val,test}.csv`.
- Số YOLO: `../week8_vr_tsd/before_after_benchmark.csv`, checkpoint epoch 17, `conf=0,531` chọn trên validation.
- INT8: chạy `python 04_tinyml_optimization/roi_int8_evidence.py`; số chuẩn val Top-1 **88,04 → 86,08%**, test **81,89 → 77,74%**.
- Conv MACs: `python 03_models_benchmark/detection/profile_handoff_onnx.py --onnx PATH/best.onnx --output runs/onnx_profile.json`. Đây là graph ONNX sau export/fusion, không gồm NMS, resize, activation và truyền dữ liệu.
- ROI v1: `roi_v1_provenance.json`; link tải đã kiểm tra có ZIP SHA256 `c575ebdbba67f024a35083ee3afdf0a15a05cd7420a3ea586eccf140fc7fa4c5`.

## Góp ý mục 3b để nhóm chốt

Đồng ý giữ trên slide chính kích thước cùng định dạng `.tflite`, Top-1/Macro-F1 cùng nguồn, số Invoke/arena/FPS có log bo và kết luận chỉ tiêu chưa đạt. Đồng ý đưa số SSD cũ, kiểm thử microSD và nhiệt độ sang phụ lục/quyển; bỏ giá/công suất Jetson nếu không có nguồn. Số đo CPU laptop nên chuyển phụ lục và ghi đủ môi trường/số lần đo, không dùng để chứng minh tăng tốc trên MCU. Hai ô FP32 trên bo vẫn chờ Duy đo hoặc lưu log không chạy được; không tự điền bằng số host.

## Giải thích ngắn phần mô hình (không phải bộ câu hỏi)

- Top-1 = số crop argmax đúng / tổng crop. Precision = TP/(TP+FP), Recall = TP/(TP+FN), F1 = 2PR/(P+R); xử lý mẫu số 0 theo quy ước evaluator. Macro-F1 là trung bình F1 **từng lớp có mẫu**, không phải F1 của precision/recall macro.
- mAP@0.5: AP theo đường precision–recall, ghép dự đoán với nhãn cùng lớp và IoU ≥ 0,5, không đếm một nhãn nhiều lần; lấy trung bình AP theo phạm vi lớp được báo cáo. Evaluator của repo nội suy 101 điểm.
- 81,89% → 77,74% là giảm **4,15 pp** trên số đã làm tròn; giảm tương đối khoảng **5,07%**. Nêu rõ pp khác %.
- Lỗi tốc độ 50 → 40 đã có ở FP32: 31/43 crop test. Chữ số nhỏ, ảnh/split hạn chế; QAT không tự sửa được mọi lỗi dữ liệu. Cần thêm mẫu độc lập, giữ chi tiết vùng biển và đánh giá lại ngoài nguồn.
- Tập sạch khác số mẫu/lớp, nên phải so full/clean trên cùng danh sách lớp khi phân tích mức tụt. Đã lọc cảnh trong dữ liệu nhóm không đồng nghĩa đã kiểm tra được nguồn pretrain bên ngoài.

## Còn thuộc nhóm khác

FP32 trên bo, log sau thay đổi firmware, video demo và nhánh che camera: Duy/nhóm xác minh. Mục đóng góp 1.5, ghép bản nộp và cập nhật trường Word: Hôn. Đây không phải các kết quả mà việc sửa hồ sơ AI có thể tự tạo ra.
