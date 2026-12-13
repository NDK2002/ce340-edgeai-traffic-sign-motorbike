# Kế hoạch thực hiện Đồ án Tuần 9 (16/12 - 23/12/2026)

Môn: **Trí tuệ nhân tạo cho Hệ thống nhúng (CE340.G12.LT.TTNT)** - **Nhóm 007**  
Mốc báo cáo và bảo vệ đã đăng ký: **23/12/2026**.  
Mục tiêu tuần: bảo toàn bản hồ sơ và cấu hình đã đóng băng sau Tuần 8; kiểm tra khả năng tái lập, diễn tập bài trình bày và demo theo đúng phạm vi có bằng chứng; bảo vệ đồ án ngày 23/12. Không mở rộng tính năng hoặc thay mô hình sát ngày bảo vệ nếu chưa có đủ thời gian kiểm thử hồi quy.

Tài liệu liên quan: [Kế hoạch thực hiện Tuần 8.md](./Kế%20hoạch%20thực%20hiện%20Tuần%208.md) | [Kế hoạch công việc còn lại theo từng thành viên](./ke_hoach_ca_nhan/README.md) | [Đánh giá tình trạng đồ án.md](./Đánh%20giá%20tình%20trạng%20đồ%20án.md) | [Báo cáo đồ án](./06_reports_slides/) | [Kịch bản demo và thuyết trình](./06_reports_slides/kich_ban_demo_va_thuyet_trinh.md) | [Hướng dẫn chạy firmware](./05_firmware_esp32s3/traffic_sign_alert/README.md)

## 1. Điểm xuất phát và nguyên tắc Tuần 9

### Tình trạng theo hồ sơ đến 13/12/2026

- Phạm vi thực nghiệm được chốt là **10 lớp biển báo**; ROI Classifier có **11 lớp đầu ra** (10 lớp biển + nền). Hai lớp R.301a và W.209 chưa đủ dữ liệu độc lập để đánh giá, cần nêu là giới hạn/hướng phát triển.
- Mô hình ROI INT8 đã chạy trên ESP32-S3 ngày 12/12: pipeline khoảng `301,7 ms/khung`, `3,3 FPS`, Arena `396,6 KB` ở PSRAM; soak 30 phút ghi nhận 0 lỗi/reset nhưng chỉ có `178/180` mốc Serial. Chưa có số đo dòng điện. Đây là kết quả trước khi xác minh lại sau PR #32.
- PR #32 đã cập nhật firmware/policy/logger; **chưa có build và log bo thật xác nhận sau PR #32** tại thời điểm lập kế hoạch. Không trình bày bản cập nhật mã là kết quả đã kiểm chứng trên thiết bị.
- Demo an toàn theo phạm vi đã thống nhất: phân loại ROI/biển mẫu trong **môi trường bàn test có kiểm soát**. Kết quả classifier trên crop không chứng minh khả năng tự tìm biển trong toàn khung hình hoặc hoạt động đáng tin cậy khi xe đang chạy.
- YOLOv8n 640 và các kết quả host là đối chứng mô hình; không gọi đó là mô hình đang chạy trên ESP32-S3. Số liệu test sạch chỉ bao phủ một phần lớp và tập mẫu nhỏ, cần ghi rõ khi trả lời.
- Không có minh chứng thì ghi **chưa đo/chưa xác minh**; không nội suy hoặc thay số đo bo thật bằng kết quả host/mô phỏng. Nếu phép đo bổ sung không đạt hoặc không kịp, giữ bản đã xác minh trước đó và nêu giới hạn trung thực.

### Mục tiêu nghiệm thu

| Mã | Mục tiêu | Đầu ra | Tiêu chí hoàn thành |
| :--- | :--- | :--- | :--- |
| `[H13]` | Điều phối bảo vệ và kiểm soát phiên bản hồ sơ | Bản PDF/slide cuối, checklist phát hành, bản sao dự phòng | Các tài liệu dùng cùng một bộ số liệu và phạm vi; không còn placeholder; có xác nhận review chéo |
| `[K6]` | Chuẩn bị minh chứng dữ liệu và giới hạn | Bảng phân lớp, nguồn ảnh/nhãn minh họa, ghi chú tập sạch | Mọi ảnh và số mẫu có nguồn; nêu rõ thiếu lớp, cỡ mẫu và giới hạn khái quát hóa |
| `[T10]` | Chuẩn bị phần mô hình và trả lời vấn đáp | Bảng kết quả FP32/INT8/YOLO và ghi chú phương pháp | Phân biệt split, metric, kết quả crop và kết quả toàn pipeline; không tuyên bố vượt mục tiêu nếu số liệu không đạt |
| `[S9]` | Chuẩn bị phần TinyML có thể tái lập | Metadata, checksum, cấu hình chuyển đổi và bảng đánh đổi | Nêu đúng kích thước, toán tử, kết quả host/device; trạng thái xác minh thiết bị khớp log thực tế |
| `[D9]` | Khóa demo phần cứng và diễn tập | Firmware/model đã kiểm tra, checklist thao tác, log/video dự phòng | Khởi động và trình diễn lặp lại được trên bàn; có fallback; không thử thiết bị trên đường công cộng |

## 2. Phân công từng thành viên

### 2.1. Trần Hoàng Hôn (`26410046`) - Điều phối, báo cáo và thuyết trình

| Thời hạn | Mã việc | Công việc | Bàn giao/tiêu chí |
| :--- | :--- | :--- | :--- |
| 16/12 | `[H13]` | Đối chiếu bản Word/PDF, 15 slide, speaker notes và bảng truy vết với trạng thái cuối sau Tuần 8; chỉ cập nhật khi có artefact/log mới | Danh sách phiên bản tài liệu và nguồn số liệu; mục chưa xác minh được ghi rõ |
| 17–19/12 | `[H13]` | Điều phối review chéo; sửa lỗi chính tả, bố cục, chú thích hình/bảng, trích dẫn và nội dung có thể bị hiểu nhầm là tự định vị | Không còn placeholder; người review và ngày review được ghi trong checklist |
| 20–22/12 | `[H13]` | Tổ chức diễn tập trình bày và hỏi đáp; kiểm tra thời lượng, phân đoạn nói, chuyển slide và cách giải thích hạn chế | Mỗi thành viên nắm phần trình bày; có phương án khi demo lỗi |
| 23/12 | `[H13]` | Điều phối nộp/trình bày theo lịch, quản lý thứ tự trình diễn và ghi nhận câu hỏi/ý kiến giảng viên | Hồ sơ và slide mở được; trình bày đúng phạm vi, không khẳng định quá dữ liệu |

### 2.2. Nguyễn Duy Khang (`26410055`) - Dữ liệu và giới hạn thực nghiệm

| Thời hạn | Mã việc | Công việc | Bàn giao/tiêu chí |
| :--- | :--- | :--- | :--- |
| 16–18/12 | `[K6]` | Rà bảng phân bố Dataset v3/ROI v2, tập sạch và bộ mẫu demo; chuẩn hóa cách giải thích lớp 4 gộp P.104/P.111, R.301a/W.209 và lớp tốc độ yếu | Bảng/ghi chú có số lượng và nguồn; không diễn giải điểm của tập 7 lớp thành kết quả đủ 10 lớp |
| 19–20/12 | `[K6]` | Chọn ảnh minh họa có thể truy xuất nguồn và phù hợp với kết luận; kiểm tra nhãn, không đưa dữ liệu ngoài phạm vi đã xác minh vào slide | Bộ ảnh minh họa cuối, chú thích đúng lớp và điều kiện thu thập |
| 21–22/12 | `[K6]` | Cùng nhóm diễn tập phần dữ liệu, rò rỉ cảnh và giới hạn đánh giá; chuẩn bị trả lời câu hỏi về tính đại diện | Ghi chú vấn đáp ngắn, thống nhất với báo cáo và bảng truy vết |
| 23/12 | `[K6]` | Hỗ trợ minh họa tập mẫu khi được yêu cầu và trả lời phần dữ liệu | Nêu rõ cỡ mẫu, split, các lớp không đánh giá được và giới hạn kết luận |

### 2.3. Phạm Thành Trung (`26410141`) - Mô hình và đánh giá

| Thời hạn | Mã việc | Công việc | Bàn giao/tiêu chí |
| :--- | :--- | :--- | :--- |
| 16–18/12 | `[T10]` | Kiểm tra bảng metric ROI FP32/INT8, YOLO 640 và bốn tập thời tiết khớp báo cáo chuyên môn/truy vết; xác nhận tập đánh giá và ngưỡng tương ứng | Bảng kết quả có đường dẫn nguồn, split, metric, cấu hình và ngày; mọi chênh lệch được ghi chú |
| 19–20/12 | `[T10]` | Chuẩn bị giải thích vì sao kết quả trên tập sạch thấp hơn, giới hạn của tập sạch, ngưỡng và khác biệt giữa detector với classifier | Ghi chú vấn đáp; không lựa chọn lại ngưỡng từ test hoặc gọi test dùng lại là holdout mới |
| 21–22/12 | `[T10]` | Diễn tập phần mô hình và kiểm tra slide không gộp kết quả crop, benchmark host, weather và kết quả trên bo | Nội dung nói khớp số liệu trong bản phát hành |
| 23/12 | `[T10]` | Trình bày phần huấn luyện/đánh giá và trả lời câu hỏi mô hình | Báo cáo đúng metric và giới hạn; không tuyên bố đạt ngưỡng mục tiêu khi kết quả chưa đạt |

### 2.4. Hoàng Cao Sơn (`25730061`) - TinyML và lượng tử hóa

| Thời hạn | Mã việc | Công việc | Bàn giao/tiêu chí |
| :--- | :--- | :--- | :--- |
| 16–18/12 | `[S9]` | Đối chiếu metadata/checksum của ROI INT8, kích thước, shape, preprocessing và danh sách ops với artefact đã phát hành | Bảng đối chiếu có checksum và phiên bản; không đặt `tflm_device_verified=true` nếu log không chứng minh |
| 19–20/12 | `[S9]` | Rà bảng Pareto/pruning và trạng thái cột mA/điểm device; đánh dấu N/A/chưa đo nếu thiếu số liệu | Không dùng ước lượng thay số đo; kết quả host và bo thật tách riêng |
| 21–22/12 | `[S9]` | Chuẩn bị diễn giải lựa chọn INT8, mức giảm kích thước, độ suy giảm metric và tương thích runtime | Ghi chú vấn đáp thống nhất với báo cáo và log cuối |
| 23/12 | `[S9]` | Trình bày phần TinyML và trả lời câu hỏi về chuyển đổi/chạy trên thiết bị | Nêu được phần đã đo trên host, phần đã xác nhận trên bo và phần còn hạn chế |

### 2.5. Vũ Văn Duy (`26410031`) - Firmware, phần cứng và demo

| Thời hạn | Mã việc | Công việc | Bàn giao/tiêu chí |
| :--- | :--- | :--- | :--- |
| 16–18/12 | `[D9]` | Nếu còn đủ thời gian và phần cứng sẵn có, build/nạp lại sau PR #32; chạy smoke test và ghi log phiên bản firmware/model, Invoke, FPS, latency, Arena, RAM/PSRAM và mA. Nếu không làm được, giữ nguyên trạng thái chưa xác minh | Log gốc có ngày, cấu hình và điều kiện đo; không thay số liệu cũ bằng số mới nếu chưa tái lập |
| 19–20/12 | `[D9]` | Khóa cấu hình demo bàn, kiểm tra nguồn/dây/camera/OLED/LED/buzzer/mute; chạy thử từ lúc cấp nguồn đến kết quả cảnh báo | Checklist phần cứng; thao tác lặp lại được; ghi lỗi và cách phục hồi |
| 21–22/12 | `[D9]` | Diễn tập ít nhất hai lượt; chuẩn bị firmware/model đã xác minh, USB/cáp/nguồn dự phòng, biển mẫu in sẵn và video dự phòng | Hai lượt diễn tập có kết quả; biết cách chuyển sang fallback mà không gây nhầm lẫn |
| 23/12 | `[D9]` | Vận hành demo trực tiếp theo kịch bản; nếu thiết bị lỗi, chuyển sang video/log đã kiểm chứng và giải thích rõ | Không đưa ra tuyên bố tự định vị; thiết bị đặt cố định trên bàn, dây/nguồn an toàn |

## 3. Bàn giao và cổng sẵn sàng

| Bàn giao | Người giao → người nhận | Hạn | Điều kiện nhận |
| :--- | :--- | :--- | :--- |
| Log cuối/ghi chú “chưa xác minh” sau PR #32 | Duy → Hôn, Sơn, Trung | 18/12 | Có firmware/model hash, ngày đo, cấu hình, điều kiện và log gốc; nếu không có thì xác nhận rõ chưa đo lại |
| Bảng metric và giới hạn đã khóa | Trung, Khang, Sơn → Hôn | 19/12 | Khớp báo cáo chuyên môn, tập dữ liệu và bảng truy vết; số thiếu ghi N/A |
| Bản hồ sơ phát hành ứng viên | Hôn → cả nhóm review | 20/12 | Word/PDF/slide cùng phiên bản; không còn placeholder, số liệu có nguồn |
| Cấu hình demo và fallback | Duy → cả nhóm | 21/12 | Smoke test hoặc diễn tập có ghi nhận; fallback là video/log đã xác minh, không phải kết quả mô phỏng trình bày như thật |
| Xác nhận sẵn sàng bảo vệ | Cả nhóm → Hôn | 22/12 | Tài liệu, thiết bị, bản sao lưu và phần trình bày được kiểm tra bởi ít nhất một thành viên khác |

## 4. Lịch thực hiện theo ngày

| Ngày | Công việc và mốc kiểm tra |
| :--- | :--- |
| Thứ Tư (16/12) | Khởi động Tuần 9; kiểm kê bản hồ sơ, model/firmware, log và thiết bị; xác nhận mọi người dùng cùng phiên bản phát hành |
| Thứ Năm (17/12) | Khang rà ảnh/bảng dữ liệu; Trung đối chiếu metric mô hình; Sơn kiểm tra metadata và trạng thái xác minh TinyML |
| Thứ Sáu (18/12) | Duy hoàn thành build/smoke test sau PR #32 nếu điều kiện cho phép; bàn giao log hoặc xác nhận rõ chưa có phép đo mới |
| Thứ Bảy (19/12) | Hôn cập nhật các số liệu đã có nguồn; review chéo nội dung kết quả, kết luận, trích dẫn và giới hạn |
| Chủ Nhật (20/12) | Khóa ứng viên Word/PDF/slide; sao lưu bộ nộp và các artefact lớn ngoài Git; kiểm tra mở file trên máy khác nếu có thể |
| Thứ Hai (21/12) | Diễn tập lần 1: trình bày đúng thời lượng, kiểm tra demo trên bàn, nguồn và fallback; ghi lại lỗi cần sửa |
| Thứ Ba (22/12) | Diễn tập lần cuối; chỉ sửa lỗi nội dung/kỹ thuật có kiểm chứng; đóng băng tài liệu, mã nguồn, model và cấu hình trình diễn |
| Thứ Tư (23/12) | Bảo vệ và demo theo lịch đã đăng ký; mang bản sao lưu, thiết bị/nguồn dự phòng, mẫu biển và video minh chứng; ghi nhận góp ý sau buổi |

## 5. Kịch bản demo và phương án dự phòng

1. **Demo chính:** trình bày pipeline đã khóa và phân loại ROI/biển mẫu trong môi trường bàn test có kiểm soát. Nêu rõ ROI được cung cấp/kiểm soát; không giới thiệu là tự nhận diện biển ngoài đường.
2. **Trước khi trình diễn:** kiểm tra nguồn ổn định, dây cố định, camera, màn hình và trạng thái logger; chạy một lượt ngắn trước khi hội đồng vào phần demo.
3. **Nếu demo trực tiếp không ổn định:** dừng thử nghiệm, chuyển sang video và log đã xác minh. Nói rõ video được ghi trong cấu hình/điều kiện nào; không mô tả log mô phỏng là log thiết bị thật.
4. **Nếu được hỏi về tốc độ:** công bố số đo có ngày và điều kiện; số liệu hiện có trước khi xác minh lại sau PR #32 là khoảng `301,7 ms/khung` (`3,3 FPS`) cho pipeline ROI, chưa đạt mục tiêu thời gian thực đã đặt.
5. **Nếu được hỏi về độ chính xác:** phân biệt điểm trên crop, detector YOLO, tập đầy đủ và tập sạch; báo rõ số lớp/số mẫu và không suy rộng từ tập sạch thiếu lớp.
6. **An toàn:** chỉ demo trên bàn hoặc giá đỡ cố định; không vận hành thử trên đường giao thông công cộng.

## 6. Checklist trước và sau bảo vệ

- [ ] Lịch 23/12 được cả nhóm xác nhận; thành viên biết giờ, địa điểm/hình thức và phần trình bày của mình.
- [ ] Word/PDF, slide, speaker notes và bảng truy vết cùng phiên bản; không còn placeholder hoặc con số không có nguồn.
- [ ] Các giới hạn 10 lớp, nền, dữ liệu thiếu R.301a/W.209, tập sạch nhỏ và giới hạn tự định vị được nêu đúng.
- [ ] Tình trạng firmware sau PR #32 được ghi theo log thực tế; không nhầm build với chạy trên bo.
- [ ] Model/firmware/checksum và hướng dẫn khôi phục được sao lưu; weights và dữ liệu lớn nằm ngoài Git theo quy ước.
- [ ] Thiết bị, nguồn, cáp, camera, OLED/LED/buzzer, biển mẫu và video dự phòng đã được kiểm tra.
- [ ] Demo đã diễn tập, có fallback an toàn; thành viên được phân vai vận hành và chuyển slide.
- [ ] Sau bảo vệ, ghi nhận câu hỏi/góp ý, yêu cầu chỉnh sửa và người phụ trách/hạn hoàn thành.
