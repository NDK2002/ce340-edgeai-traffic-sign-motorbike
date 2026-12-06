# Kế hoạch thực hiện Đồ án Tuần 8 (09/12 - 15/12/2026)

Môn: **Trí tuệ nhân tạo cho Hệ thống nhúng (CE340.G12.LT.TTNT)** - **Nhóm 007**  
Mục tiêu tuần: tiếp nhận góp ý buổi hướng dẫn ngày 09/12, chốt phạm vi demo dựa trên bằng chứng, hoàn thiện tích hợp phần cứng và đóng gói báo cáo/slide/mã nguồn trước đợt bảo vệ dự kiến ngày 16/12.

Tài liệu liên quan: [Đề cương chi tiết Đồ án CE340.md](./Đề%20cương%20chi%20tiết%20Đồ%20án%20CE340.md) | [Kế hoạch thực hiện Tuần 7.md](./Kế%20hoạch%20thực%20hiện%20Tuần%207.md) | [README.md](./README.md) | [roi_classifier_report.md](./03_models_benchmark/roi_classifier_report.md) | [roi_localization_plan.md](./05_firmware_esp32s3/traffic_sign_alert/roi_localization_plan.md)

## 1. Điểm xuất phát và nguyên tắc tuần 8

- Đã có ROI Classifier MobileNetV2 α=0,50, 128×128: validation 86,75% Top-1 / 83,35% Macro-F1; test 80,00% / 77,76%. Kết quả test chưa đạt mục tiêu 85%, và đo trên crop đã có sẵn chứ không đo khả năng tự tìm biển trong toàn khung hình.
- Chưa có trong repo minh chứng classifier Full INT8 chạy trên ESP32-S3, log đo model thật/soak test, hoặc kết quả YOLO 640 và Pareto pruning. Đây là việc cần xác minh/đóng trước khi khẳng định demo hoặc báo cáo đã hoàn tất.
- Lớp `huong_di_thang` chưa có mẫu; lớp `giao_nhau_den_tin_hieu` chưa có val/test. Không suy diễn độ chính xác cho các lớp không có dữ liệu đánh giá độc lập.
- Tìm ROI bằng màu chỉ đạt recall proposal 6,69% trên validation và chưa chạy trên bo thật; không sử dụng như một giải pháp định vị đã đạt yêu cầu ngoài đường.
- Mọi số liệu báo cáo phải truy ra được log, CSV, checkpoint hoặc phép đo có ngày tháng. Phân biệt rõ kết quả crop, kết quả mô hình, kết quả trên bo và kết quả toàn pipeline.

## 2. Mục tiêu và đầu ra nghiệm thu

| Mã | Mục tiêu | Đầu ra | Tiêu chí nghiệm thu |
| :--- | :--- | :--- | :--- |
| `[H11]` | Chốt phạm vi sau góp ý giảng viên, điều phối và kiểm tra chéo | Biên bản góp ý/việc cần sửa; checklist phạm vi demo; nhánh `main` ổn định | Mỗi yêu cầu có người phụ trách, thời hạn và minh chứng; không ghi việc chưa đo thành kết quả đạt |
| `[S8]` | Hoàn tất đường lượng tử hóa model được chọn | `.tflite`, header C/C++ và metadata; báo cáo sai lệch FP32/INT8 | Batch 1, shape/chuẩn hóa/lớp đúng; ghi kích thước, toán tử và sai lệch trên cùng tập validation; xác nhận runtime thực tế |
| `[D8]` | Chạy luồng demo có thể tái lập trên ESP32-S3-CAM | Firmware, log benchmark, ảnh/video kiểm thử và cấu hình nguồn/phần cứng | Build/test đạt; model nạp và suy luận không lỗi; log FPS/latency/arena/RAM/dòng điện. Chạy soak 30 phút nếu cấu hình model ổn định; nêu rõ thiết bị và điều kiện đo |
| `[T9][K5]` | Đánh giá giới hạn tự định vị và dữ liệu camera | Kết quả thử detector/ROI hoặc tập ảnh camera độc lập đã gán nhãn | Không dùng test để train/chọn ngưỡng; báo cáo rõ số ảnh, split và recall. Chỉ đưa detector vào demo khi qua cổng khả thi ở mục 5 |
| `[H12]` | Hoàn thiện bộ hồ sơ bảo vệ và phát hành bản mã nguồn | Báo cáo đồ án Word/PDF, slide, video demo 1–2 phút, README hướng dẫn chạy | Số liệu nhất quán với artefact; nêu giới hạn dữ liệu/runtime; mã nguồn có hướng dẫn build và không kèm weights/tệp nặng ngoài quy ước repo |

## 3. Phân công đề xuất theo vai trò

| Thành viên | Đầu việc tuần 8 | Sản phẩm bàn giao |
| :--- | :--- | :--- |
| Trần Hoàng Hôn (`26410046`) | `[H11][H12]` ghi nhận góp ý 09/12, chốt phạm vi demo với nhóm, theo dõi các việc còn mở tuần 7; rà soát số liệu, hoàn thiện báo cáo/slide và kiểm tra phát hành | Checklist có người nhận; bảng nguồn số liệu; báo cáo và slide bản ứng viên; tag/commit phát hành sau khi nhóm duyệt |
| Nguyễn Duy Khang (`26410055`) | `[K5]` rà soát lớp/dữ liệu và chuẩn bị tập ảnh camera thật nếu nhóm có thể thu; giữ độc lập train/val/test; cập nhật giới hạn dữ liệu và mẫu thiếu | Danh mục ảnh có nhãn/split và biên bản kiểm tra; thống kê lớp; không bổ sung mẫu tổng hợp vào test |
| Phạm Thành Trung (`26410141`) | `[T9]` đồng bộ gói ROI Classifier đã chọn; hoàn tất hoặc ghi rõ trạng thái YOLO 640; phối hợp đánh giá một detector định vị một lớp nếu nhóm chốt cần thiết | Checkpoint/config và benchmark có thể tái lập; báo cáo định vị riêng classifier; nếu chưa đủ bằng chứng thì đề xuất giới hạn demo thay vì tuyên bố hoàn tất |
| Hoàng Cao Sơn (`25730061`) | `[S8]` lượng tử hóa Full INT8 cho model được chốt, kiểm tra đầu vào/đầu ra, toán tử, kích thước và sai lệch sau lượng tử hóa | Model/header/metadata có checksum; bảng so sánh FP32–INT8; ghi rõ trạng thái hỗ trợ runtime và kết quả trên thiết bị (nếu có) |
| Vũ Văn Duy (`26410031`) | `[D8]` tích hợp model và ngoại vi, đo trên bo thật, kiểm tra cảnh báo và độ bền; hoàn thiện hộp/giá đỡ để demo tĩnh an toàn | Firmware build được; log đo có cấu hình; video/ảnh setup và demo; ghi rõ việc nào chỉ thử trên bàn |

Phân công trên là đề xuất theo vai trò đã có; trưởng nhóm xác nhận lại sau buổi hướng dẫn ngày 09/12 và cập nhật nếu giảng viên yêu cầu đổi phạm vi.

## 4. Lịch thực hiện theo ngày

| Ngày | Công việc và mốc kiểm tra |
| :--- | :--- |
| Thứ Tư (09/12) | Cả nhóm dự buổi hướng dẫn; `[H11]` ghi góp ý, yêu cầu nộp và tiêu chí demo. Cuối ngày chốt model/luồng demo, danh sách việc còn thiếu, phân công và tiêu chí chấp nhận; không cam kết ngoài năng lực đã đo. |
| Thứ Năm (10/12) | `[S8][D8]` xác minh trạng thái classifier INT8 và chạy smoke test trên bo. Nếu chưa có model chạy được, ưu tiên hoàn tất một cấu hình nhỏ, ghi log lỗi/phụ thuộc và báo nhóm ngay; `[T9]` xác định lựa chọn định vị khả thi. |
| Thứ Sáu (11/12) | `[D8]` tích hợp camera, classifier và OLED/LED/buzzer trên bàn; `[K5]` chuẩn bị tập kiểm tra camera có nhãn; `[T9]` benchmark detector/định vị trên validation nếu được duyệt. |
| Thứ Bảy (12/12) | Cổng quyết định định vị: kiểm tra recall/độ trễ/tài nguyên và khả năng tích hợp thực tế. Chỉ giữ detector cho demo nếu có bằng chứng validation và runtime; nếu không, khóa demo ở phạm vi phân loại crop/khung hình kiểm soát và nêu giới hạn rõ ràng. |
| Chủ Nhật (13/12) | `[D8]` chạy test tích hợp và soak 30 phút với cấu hình ổn định; chụp log dòng điện, RAM/PSRAM, arena, FPS và latency. `[H12]` hoàn thiện nội dung kết quả, giới hạn và phụ lục tái lập. |
| Thứ Hai (14/12) | Cả nhóm chạy diễn tập demo, kiểm tra dây/nguồn/camera/ngoại vi và khôi phục cấu hình; hoàn tất video 1–2 phút, slide và rà trích dẫn/số liệu báo cáo. |
| Thứ Ba (15/12) | Đóng băng nội dung và mã nguồn sau review; build/test trên bản sạch, xuất Word/PDF và slide; sao lưu weights/log theo quy định; lập phương án dự phòng cho ngày bảo vệ 16/12. |

## 5. Cổng quyết định phạm vi demo và phương án dự phòng

1. **Cổng tự định vị (chốt muộn nhất 12/12):** không dùng kết quả crop classifier làm bằng chứng tự nhận diện toàn khung hình. Không dùng màu segmentation hiện tại làm detector đã đạt yêu cầu. Detector mới chỉ được tích hợp nếu có đánh giá validation độc lập, đo được thời gian/tài nguyên trên thiết bị và không làm mất ổn định phần cảnh báo.
2. **Nếu chưa có định vị tự động đáng tin cậy:** demo classifier trên crop/biển được đặt trước camera trong môi trường bàn test có kiểm soát; nói rõ đây là minh họa phân loại, không phải nhận diện biển tự động khi xe đang chạy. Ghi giới hạn và công việc cần tiếp tục trong báo cáo.
3. **Nếu model INT8 chưa chạy được trên bo:** không thay bằng kết quả mô phỏng; giữ bản demo firmware đã build được, trình bày lỗi/phụ thuộc và báo cáo model/metrics offline tách biệt. Ưu tiên sửa compile/runtime và thu log trước khi tiếp tục thêm tính năng.
4. **Nếu không hoàn thành soak test hoặc hộp gắn xe:** demo tĩnh trên bàn, nguồn ổn định và có dây cố định; không thử nghiệm trên đường giao thông công cộng. Ghi chính xác thời lượng test và điều kiện môi trường.
5. **Nếu dữ liệu camera ít hoặc thiếu lớp:** công bố số mẫu và lớp được đánh giá; không mở rộng kết luận ra 13 lớp. Không đưa ảnh test vào huấn luyện hoặc chọn ngưỡng.

## 6. Danh mục kiểm tra trước khi phát hành

- [ ] Góp ý buổi hướng dẫn 09/12 được chuyển thành checklist có người phụ trách và hạn.
- [ ] Model được chọn có file nguồn, checksum, preprocessing, class order, shape và metadata lưu cùng nhau.
- [ ] Kết quả FP32/INT8 và số đo bo được tách riêng, có cấu hình và ngày đo.
- [ ] Firmware build sạch; unit/host tests hiện có chạy đạt; có log trên bo cho chức năng được trình diễn.
- [ ] Soak test, dòng điện, FPS, latency, RAM/PSRAM và Tensor Arena chỉ được đánh dấu hoàn tất khi có log tương ứng.
- [ ] Demo phân biệt rõ phân loại crop với định vị biển toàn khung; có phương án dự phòng đã diễn tập.
- [ ] Báo cáo Word/PDF, slide, video, README và mã nguồn đồng bộ cùng số liệu; các lớp thiếu mẫu và kết quả chưa đạt được nêu minh bạch.
- [ ] Bản phát hành được review bởi ít nhất một thành viên khác; lưu một bản sao dự phòng của mã nguồn và artefact nặng ngoài Git.
