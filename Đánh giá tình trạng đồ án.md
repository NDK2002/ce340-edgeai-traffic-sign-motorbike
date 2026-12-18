# Đánh giá tình trạng hiện tại của đồ án

- **Đề tài:** Hệ thống nhận diện biển báo giao thông Việt Nam cho xe máy dựa trên Edge AI & TinyML
- **Nhóm:** 007 — CE340.G12.LT.TTNT
- **Ngày đánh giá:** 13/12/2026
- **Căn cứ:** các kế hoạch, báo cáo, số liệu và mã nguồn hiện có trong thư mục đồ án. Đây là đánh giá theo hồ sơ, không thay thế việc xác minh trực tiếp trên bo mạch.

## 1. Nhận định chung

Đồ án đã hoàn thành phần lớn công việc nghiên cứu, xử lý dữ liệu, huấn luyện/đánh giá mô hình, chuyển đổi INT8 và chuẩn bị hồ sơ. Hướng sản phẩm cũng đã được thu hẹp hợp lý: **10 lớp biển báo và 1 lớp nền; demo ESP32-S3 theo hướng phân loại ROI trong môi trường bàn test có kiểm soát**.

**Đánh giá hiện tại: gần hoàn thiện nhưng chưa đủ bằng chứng để xác nhận sẵn sàng nghiệm thu kỹ thuật.** Điểm nghẽn quyết định là chưa có log xác nhận ROI Classifier 11 lớp INT8 chạy trên ESP32-S3, số đo FPS/độ trễ/arena/dòng điện và kiểm thử end-to-end của firmware cảnh báo. Hồ sơ Word và slide còn phụ thuộc các kết quả này, ảnh/video demo và một số thông tin phát hành.

Kế hoạch Tuần 8 ghi nhận khoảng **78%** tại ngày 12/12; README cũ ghi khoảng **72%** ngày 11/12. Các tỷ lệ này chưa được tính lại cho ngày 13/12, nên không xem là chỉ số đo độc lập; trạng thái từng đầu việc và minh chứng cụ thể đáng tin cậy hơn. Ngày 12/12, model ROI 11 lớp INT8 đã được nạp và chạy thật trên ESP32-S3: `301,7 ms/khung`, `3,3 FPS`, Arena `396,6 KB` ở PSRAM và soak 30 phút `0 lỗi/không reset`, nhưng cổng hiệu năng và số đo dòng điện chưa đạt. Ngày 13/12, **PR #32 đã merge**: firmware được cập nhật tối ưu FPS/giảm nhòe, sửa ngưỡng xác nhận theo số khung có Invoke thật và thay viewer bằng logger Serial. Đây là cập nhật mã nguồn, **chưa có build/CI mới hoặc log bo xác nhận sau PR #32**.

## 2. Tình trạng theo hạng mục

| Hạng mục                   | Tình trạng                                            | Đánh giá và bằng chứng chính                                                                                                                                                                                                                                                                                                                                    |
| -------------------------- | ----------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Phạm vi và dữ liệu         | **Hoàn thành, có giới hạn**                           | Dataset v3 có 3.275 ảnh, 4.177 biển, 10 lớp; chia train/val/test theo nhóm. Hai lớp dự kiến ban đầu bị loại do thiếu dữ liệu độc lập. Đã phát hiện rò rỉ cảnh giữa các split và tạo tập sạch; tập sạch chỉ còn 32% ảnh val và 46% ảnh test, nên kết quả trên tập sạch có cỡ mẫu nhỏ và số lớp không đầy đủ.                                                     |
| Mô hình nhận diện          | **Hoàn thành thực nghiệm, chưa đạt mục tiêu đầy đủ**  | YOLOv8n VR-TSD 640 đạt mAP@0.5 73,69% trên test đầy đủ 10 lớp, dưới mục tiêu 75%; kết quả 83,07% trên test sạch chỉ có 6 lớp, không thể dùng để kết luận đạt mục tiêu 10 lớp. ROI Classifier FP32 đạt Top-1 81,89% trên 602 crop đầy đủ; trên test sạch 235 crop/7 lớp là 71,06%. Đây là phân loại crop, không phải khả năng tự tìm biển trong toàn khung hình. |
| Chuyển đổi TinyML          | **Host hoàn thành; bo xác nhận được model nhưng chưa đạt cổng hiệu năng** | ROI Classifier Full INT8 có kích thước 0,99 MB, giảm 63,94% so với FP32 `.tflite`, 6/6 toán tử thuộc tập hỗ trợ ESP-NN. INT8 đạt Top-1 77,74% trên test crop đầy đủ và 68,09% trên test sạch 7 lớp. Ngày 12/12 đã nạp và chạy model trên ESP32-S3; `tflm_device_verified` cần được quản lý theo log cuối sau PR #32. |
| Đo ESP32-S3                | **Một phần hoàn thành; model demo chưa đạt mục tiêu tốc độ** | SSD INT8 đã chạy thật và soak 30 phút ổn định, khoảng 1,3 FPS, arena 657 KB trên PSRAM, chưa đo dòng điện. ROI 11 lớp INT8 đã nạp: Invoke 283,6 ms (benchmark), pipeline 301,7 ms/khung = 3,3 FPS, Arena 396,6 KB ở PSRAM, soak 30 phút có 178/180 mốc do mất 2 dòng Serial; 0 lỗi, không reset, PSRAM không giảm. Chưa có USB tester và chưa đo mA. |
| Tự định vị biển            | **Chưa đạt; không đưa vào demo**                      | Proposal màu chỉ đạt recall@IoU≥0,5 là 6,69% trên validation. Hồ sơ đã đề xuất rõ không tuyên bố hệ thống tự phát hiện biển ngoài đường; demo giới hạn ở ROI được kiểm soát.                                                                                                                                                                                    |
| Firmware, ngoại vi và demo | **Phần mềm và phần khởi động đã chạy; end-to-end sau PR #32 còn mở** | Ngày 12/12 đã khởi động OLED/LED/nút/buzzer, chạy pipeline 57 giây ở 3,3 FPS và logger mẫu. PR #32 đã merge tối ưu nhòe, xác nhận `confirm_frames` theo Invoke thật và logger USB; chưa có build/CI hoặc log bo mới sau merge. Còn cần soak đủ 180 mốc, log `CSV,alert`, FPS/latency/arena/RAM/PSRAM/mA, kiểm tra end-to-end, ảnh setup và video demo 1–2 phút. |
| Báo cáo và slide           | **Gần hoàn thành; còn phụ thuộc số liệu cuối**        | Báo cáo Word, slide 15 trang, speaker notes và bảng truy vết đã được cập nhật theo số liệu đến PR #30. Còn cập nhật kết quả đo bo ROI, ảnh/video, ghi chú buổi hướng dẫn và lịch bảo vệ; sau đó cần rà soát và đóng băng bộ hồ sơ.                                                                                                                              |
| Kiểm thử mã nguồn          | **Có kết quả xanh được ghi nhận**                     | Kế hoạch ghi nhận 4 bộ unit test Python đã chạy `105 passed, 1 skipped` ngày 12/12. Đây là số liệu báo cáo trong tài liệu, chưa được chạy lại trong lần đánh giá này.                                                                                                                                                                                           |

## 3. Rủi ro và giới hạn cần trình bày trung thực

1. **Rủi ro đường găng — phần cứng:** nếu ROI INT8 không cấp phát arena hoặc latency trên bo vượt ngưỡng, nhánh demo chính chưa được xác nhận. Cần có phương án giảm model/kích thước đầu vào và khóa một cấu hình fallback bằng số đo thật.
2. **Khả năng khái quát hóa:** rò rỉ cảnh làm điểm trên tập đầy đủ lạc quan hơn khoảng 7–14 điểm phần trăm Macro-F1 trong một số phép so sánh ROI. Tập sạch hữu ích để chỉ ra giới hạn, nhưng số mẫu ít và thiếu lớp nên không phải benchmark độc lập đủ mạnh.
3. **Phạm vi sản phẩm:** kết quả ROI Classifier không chứng minh khả năng tự định vị. Không nên mô tả nguyên mẫu hiện tại là hệ thống tự tìm biển và hoạt động thời gian thực trên xe.
4. **Hiệu năng mô hình:** SSD INT8 đã xác nhận chạy trên bo nhưng không đạt mục tiêu tốc độ; pruning kiểu masking một lần làm giảm mạnh mAP. YOLO 640 là kết quả đối chứng trên host/GPU, chưa chứng minh chạy được trên ESP32-S3.
5. **Khả năng tái lập và hồ sơ phát hành:** weights/dataset lớn lưu ngoài Git; cần bảo đảm gói bàn giao có checksum, hướng dẫn lấy dữ liệu/model, log đo gốc và bản firmware dự phòng.

## 4. Việc cần ưu tiên trước khi chốt

### P0 — Chốt cổng kỹ thuật trên bo

- Nạp đúng ROI Classifier 11 lớp INT8 và lưu log build/nạp/inference; xác nhận shape, thứ tự lớp, tiền xử lý và checksum.
- Đo và lưu dữ liệu gốc cho latency/FPS, tensor arena, heap/PSRAM và dòng điện bằng USB tester; ghi rõ bo, camera, nguồn, cấu hình frame/ROI và điều kiện đo.
- Nếu cấu hình ổn định, chạy soak 30 phút; nếu không đạt ngưỡng kỹ thuật đã chọn, ghi rõ kết quả và chuyển sang cấu hình fallback có đo kiểm.
- Chỉ đánh dấu `tflm_device_verified: true` sau khi có bằng chứng chạy thật trên bo.

### P1 — Xác nhận luồng demo end-to-end

- Kiểm tra camera → ROI đầu vào → classifier → quy tắc xác nhận nhiều khung → OLED/LED/buzzer/mute.
- Lưu log `CSV,alert`, số ca đúng/sai/bỏ sót trên bộ mẫu demo và ghi rõ đây là phép thử bàn có kiểm soát.
- Chụp ảnh nguyên mẫu, OLED, USB tester và Serial; quay video demo 1–2 phút, chuẩn bị video/log dự phòng.

### P2 — Hoàn thiện và phát hành hồ sơ

- Cập nhật các số đo thật vào bảng truy vết, báo cáo Word/PDF và slide; không thay số chưa đo bằng ước lượng.
- Điền thông tin buổi hướng dẫn và ngày bảo vệ đã đăng ký; rà lại tính nhất quán giữa số liệu, chú thích hình và kết luận.
- Rà soát hướng dẫn build/nạp, danh sách phụ thuộc, checksum và bản backup model/firmware; đóng băng bản nộp sau khi nhóm kiểm tra chéo.

## 5. Kết luận

Phần nghiên cứu và hồ sơ đã có nền tảng tốt, với phạm vi thực nghiệm được giới hạn tương đối minh bạch. Tuy nhiên, **mức sẵn sàng hiện tại là “cần hoàn tất xác minh phần cứng và demo”, chưa phải “đã nghiệm thu end-to-end”**. Điều kiện để chuyển sang trạng thái sẵn sàng bảo vệ là có log đo ROI INT8 trên ESP32-S3, kiểm thử cảnh báo end-to-end, bộ minh chứng demo và cập nhật đồng bộ hồ sơ cuối.

## 6. Tài liệu đối chiếu

- [Kế hoạch thực hiện Tuần 8](./Kế%20hoạch%20thực%20hiện%20Tuần%208.md)
- [Bảng truy vết số liệu AI – TinyML – Nhúng](./06_reports_slides/bang_truy_vet_so_lieu.md)
- [Đối chiếu ROI Classifier trên tập sạch](./06_reports_slides/issue25_roi_clean_split_check.md)
- [Báo cáo lượng tử hóa ROI INT8](./04_tinyml_optimization/roi_int8_validation_report.md)
- [Kết quả SSD INT8 trên bo ESP32-S3](./05_firmware_esp32s3/mock_inference_test/results/d6_2026-12-04_ssd.md)
- [Kịch bản demo và thuyết trình](./06_reports_slides/kich_ban_demo_va_thuyet_trinh.md)
