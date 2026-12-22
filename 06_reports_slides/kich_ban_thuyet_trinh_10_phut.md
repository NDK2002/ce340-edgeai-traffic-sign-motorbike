# Kịch bản thuyết trình đồ án CE340 — 10 phút

**Nhóm 007 — đồng bộ bản chốt 20 slide (21/12/2026).** Thời gian dưới đây dành cho phần thuyết trình từ **Slide 1 đến Slide 15**, bao gồm chuyển người và chuyển slide (tổng **600 giây = 10:00**, mục tiêu diễn tập giữ trong khung **9:30 – 10:00**). Không bao gồm phần demo trực tiếp / phát video dự phòng (2–3 phút) và phần hỏi đáp. **Slide 16–20** (10 lớp QCVN 41:2019 & phân công 20%/thành viên, kiểm tra tập ngoài độc lập, confusion matrix FP32/INT8, phân rã kích thước file INT8 `0,99 MB`, và so sánh 3 baseline cùng 4 kịch bản thời tiết) là các slide phụ lục Q&A — chỉ mở khi Hội đồng hỏi, không trình bày trong 10 phút.

> **Lưu ý bấm giờ:** Đây là khung thời lượng phân bổ trước buổi diễn tập tối 22/12/2026. Nhóm cần bấm giờ thực tế 2 lượt theo [Hướng dẫn diễn tập & vấn đáp Bước 7](./huong_dan_dien_tap_va_van_dap_buoc7.md), canh nhịp chuyển lời gọn và chủ động rút ngắn lời nếu lố giờ.

| Slide | Nội dung chính | Người trình bày | Thời gian | Mốc kết thúc |
|---:|---|---|---:|---:|
| 1 | Giới thiệu | Trần Hoàng Hôn | 20 giây | 0:20 |
| 2 | Nội dung trình bày | Trần Hoàng Hôn | 15 giây | 0:35 |
| 3 | Bài toán và mục tiêu | Trần Hoàng Hôn | 45 giây | 1:20 |
| 4 | Nghiên cứu liên quan | Hoàng Cao Sơn | 35 giây | 1:55 |
| 5 | TinyML, PTQ INT8 và Pruning | Hoàng Cao Sơn | 45 giây | 2:40 |
| 6 | Kiến trúc tổng thể | Vũ Văn Duy | 40 giây | 3:20 |
| 7 | Thiết kế phần cứng & sơ đồ nối dây | Vũ Văn Duy | 40 giây | 4:00 |
| 8 | Phần mềm 2 lõi và mô phỏng thời tiết | Vũ Văn Duy | 45 giây | 4:45 |
| 9 | Dữ liệu v3 và phát hiện rò rỉ cảnh | Nguyễn Duy Khang | 55 giây | 5:40 |
| 10 | Kết quả mô hình AI (ROI & YOLO) | Phạm Thành Trung | 60 giây | 6:40 |
| 11 | Tối ưu TinyML và đo trên bo ESP32-S3 | Hoàng Cao Sơn và Vũ Văn Duy | 70 giây | 7:50 |
| 12 | Tối ưu bổ sung đo trên bo | Hoàng Cao Sơn | 40 giây | 8:30 |
| 13 | Kết luận và hướng phát triển | Trần Hoàng Hôn | 60 giây | 9:30 |
| 14 | Tài liệu tham khảo | Trần Hoàng Hôn | 10 giây | 9:40 |
| 15 | Kết thúc (Hỏi & Đáp) | Trần Hoàng Hôn | 20 giây | 10:00 |
| 16 | Phụ lục: 10 lớp QCVN 41:2019 & phân công (`20%`/TV) | Phụ lục Q&A | 0 giây | Khi cần |
| 17 | Phụ lục Q&A: Kiểm tra ROI INT8 trên dữ liệu ngoài | Phụ lục Q&A | 0 giây | Khi cần |
| 18 | Phụ lục Q&A: Confusion matrix FP32 vs INT8 | Phụ lục Q&A | 0 giây | Khi cần |
| 19 | Phụ lục Q&A: Phân rã kích thước file INT8 (`0,99 MB`) | Phụ lục Q&A | 0 giây | Khi cần |
| 20 | Phụ lục Q&A: So sánh 3 baseline & 4 kịch bản thời tiết | Phụ lục Q&A | 0 giây | Khi cần |

---

## Slide 1 — Giới thiệu (0:00–0:20 · Trần Hoàng Hôn · 20 giây)

Kính chào thầy Phan Đình Duy và các bạn. Nhóm 007 xin trình bày đồ án nhận diện biển báo giao thông Việt Nam cho xe máy, ứng dụng Edge AI và TinyML. Nhóm tập trung xây dựng dữ liệu, huấn luyện mô hình, tối ưu nén và kiểm thử thực tế trên vi điều khiển ESP32-S3.

## Slide 2 — Nội dung (0:20–0:35 · Trần Hoàng Hôn · 15 giây)

Bài trình bày gồm năm phần: bối cảnh và mục tiêu, cơ sở TinyML, thiết kế phần cứng – phần mềm, kết quả thực nghiệm trên mô hình và bo thật, cuối cùng là hạn chế và hướng phát triển.

## Slide 3 — Bài toán và mục tiêu (0:35–1:20 · Trần Hoàng Hôn · 45 giây)

Khi di chuyển bằng xe máy tại Việt Nam, người lái rất dễ bỏ sót biển cấm hoặc biển tốc độ do mưa, thiếu sáng, vật che khuất và rung lắc. Các bộ ADAS ô tô có giá từ 3 đến 8 triệu đồng và dùng nguồn 12V nên không phù hợp với xe máy; vì vậy nhóm hướng tới thiết bị xử lý tại chỗ, chi phí dưới 500 nghìn đồng, không cần kết nối mạng.

Đề cương ban đầu dự kiến 12 lớp biển, nhưng hai lớp chưa đủ dữ liệu đánh giá độc lập nên phiên bản hiện tại tập trung 10 lớp QCVN 41:2019 và thêm 1 lớp nền cho bộ phân loại. Các chỉ tiêu dưới 150 ms, 5 đến 10 FPS và giảm tối đa 3 điểm % là mục tiêu thiết kế để đối chiếu ở phần kết quả. Sau đây Sơn sẽ trình bày cơ sở kỹ thuật.

## Slide 4 — Nghiên cứu liên quan (1:20–1:55 · Hoàng Cao Sơn · 35 giây)

Các nghiên cứu liên quan đạt độ chính xác cao nhưng chạy trên FPGA, GPU hoặc Jetson có giá vài triệu đồng. Dòng cuối là kết quả bản demo của nhóm: mô hình 0,99 MB chạy trên ESP32-S3 giá khoảng 450 nghìn đồng, đạt 3,3 khung hình mỗi giây và Top-1 77,74% trên tập kiểm thử cắt vùng biển.

Lưu ý: bài toán trên bo của nhóm là phân loại vùng đã cắt sẵn, còn các nghiên cứu trên là phát hiện trên toàn ảnh nên không so trực tiếp độ chính xác; bảng này chủ yếu cho thấy khoảng cách lớn về phần cứng, công suất và chi phí.

## Slide 5 — TinyML, PTQ INT8 và Pruning (1:55–2:40 · Hoàng Cao Sơn · 45 giây)

Lượng tử hóa sau huấn luyện (PTQ Full INT8) đổi số thực 32 bit thành số nguyên 8 bit theo công thức $r = S \times (q - Z)$. Trọng số dùng hệ số tỷ lệ riêng cho từng kênh; kích hoạt dùng một hệ số cho mỗi tensor, đo bằng 150 ảnh hiệu chuẩn trích từ tập huấn luyện để tránh rò rỉ.

Kỳ vọng là trọng số nhỏ gần 4 lần và suy luận nhanh hơn vì thư viện ESP-NN chỉ tăng tốc phép tính int8; đổi lại có sai số làm tròn nên phải đo lại độ chính xác. Về cắt tỉa: cắt từng trọng số không giúp giảm thời gian trên ESP-NN do không có nhân tính cho ma trận thưa; chỉ cắt nguyên kênh kèm huấn luyện lại mới mang lại hiệu quả. Xin chuyển sang Duy trình bày thiết kế hệ thống.

## Slide 6 — Kiến trúc tổng thể (2:40–3:20 · Vũ Văn Duy · 40 giây)

Nhóm thiết kế theo hai nhánh rõ ràng. Nhánh đối chứng dùng YOLO chạy trên máy tính để đánh giá bài toán phát hiện biển báo toàn khung ảnh. Nhánh biên dùng bộ phân loại vùng quan tâm, gọi tắt là ROI, triển khai trực tiếp trên ESP32-S3.

Hai kết quả này không tương đương nhau: detector phải vừa tìm vị trí vừa phân loại toàn khung, còn classifier nhận đầu vào là vùng biển đã chọn. Ở bản demo hiện tại, vùng biển được kiểm soát trên bàn thử; nhóm chưa chứng minh thiết bị tự tìm biển ổn định ngoài đường phố.

## Slide 7 — Thiết kế phần cứng & sơ đồ nối dây (3:20–4:00 · Vũ Văn Duy · 40 giây)

Nguyên mẫu sử dụng bo ESP32-S3-CAM N16R8 kèm camera OV3660, màn hình OLED 1,3 inch giao tiếp I2C, đèn LED đỏ, còi PWM và nút tắt tiếng. Như thể hiện ở sơ đồ nối dây trên slide, toàn bộ chân ngoại vi đều né dải chân Octal PSRAM (GPIO33 đến 37).

Nhóm gắn tụ hóa 470 µF lọc nguồn chống sụt áp khi camera chụp đồng thời với lúc phát còi, và dùng transistor S8050 để cách ly dòng còi khỏi chân vi điều khiển. Phương án gắn cố định trên ghi-đông là thiết kế đề xuất, chưa kiểm thử khi xe lưu thông ngoài đường.

## Slide 8 — Phần mềm 2 lõi và mô phỏng thời tiết (4:00–4:45 · Vũ Văn Duy · 45 giây)

Ở nhánh firmware, hai nhân ESP32-S3 chạy song song qua hàng đợi FreeRTOS: Core 1 chụp ảnh và chạy suy luận, Core 0 cập nhật OLED, LED, còi và đọc nút tắt tiếng. Chính sách cảnh báo yêu cầu trùng lớp ít nhất 3 khung liên tiếp cùng thời gian nghỉ để chống báo nhầm nhất thời, kèm kiểm tra chất lượng khung hình khi camera bị che hoặc thiếu sáng.

Để khảo sát độ bền mô hình dưới điều kiện bất lợi, nhóm dùng Albumentations mô phỏng bốn kịch bản: mưa, mờ chuyển động, che khuất và ban đêm. Đây là dữ liệu tổng hợp, không thay thế kiểm thử thực địa. Sau đây Khang sẽ trình bày phần dữ liệu.

## Slide 9 — Dữ liệu v3 và phát hiện rò rỉ cảnh (4:45–5:40 · Nguyễn Duy Khang · 55 giây)

Dataset v3 gồm 3.275 ảnh và 4.177 biển báo từ hai nguồn ảnh giao thông Việt Nam, chốt 10 lớp biển; dữ liệu huấn luyện ROI có 11 lớp gồm 10 lớp biển và 1 lớp nền.

Một phát hiện quan trọng trong quá trình kiểm chứng là không trùng ảnh từng pixel chưa đủ bảo đảm các tập tách biệt hoàn toàn về bối cảnh. Sau khi rà 107 nhóm cảnh bằng đặc trưng SIFT/FLANN kết hợp kiểm tra trực quan, nhóm phát hiện hiện tượng rò rỉ cảnh giữa các tập và tách riêng tập kiểm tra sạch độc lập: chỉ giữ được 32% ảnh validation và 46% ảnh test; một số lớp còn rất ít cảnh độc lập.

Vì vậy điểm trên tập đầy đủ có xu hướng lạc quan, còn tập sạch giúp đối chiếu trung thực hơn nhưng chưa phủ đều cả 10 lớp. Xin chuyển sang Trung trình bày kết quả mô hình AI.

## Slide 10 — Kết quả mô hình AI (5:40–6:40 · Phạm Thành Trung · 60 giây)

Trên nhánh triển khai bo, bộ phân loại ROI MobileNetV2 đạt Top-1 81,89% và Macro-F1 77,37% ở FP32 trên 602 mẫu test đầy đủ; sau lượng tử hóa INT8 đạt Top-1 77,74% và Macro-F1 72,56%. Trên tập test sạch độc lập 235 mẫu (gồm 7 lớp có mẫu sạch), Top-1 đạt 71,06% ở FP32 và 68,09% ở INT8.

Ở nhánh đối chứng toàn khung trên máy tính, YOLOv8n độ phân giải 640×640 đạt mAP@0.5 là 73,69% và mAP@0.5:0.95 là 52,03% trên 327 ảnh test; mô hình này chưa chạy trên bo và nhóm không so sánh trực tiếp mAP của detector với Top-1 của classifier. Tiếp theo Sơn và Duy sẽ trình bày phần tối ưu TinyML và đo thực tế trên bo.

*(Ghi chú Q&A — Macro-Precision / Macro-Recall ROI 11 lớp: Val FP32 `88,14% / 87,26%` → INT8 `85,37% / 83,74%`; Test FP32 `84,44% / 77,05%` → INT8 `81,56% / 72,47%`; Test sạch 7 lớp FP32 `92,41% / 64,01%` → INT8 `77,08% / 61,10%`.)*

## Slide 11 — Tối ưu TinyML và đo trên bo ESP32-S3 (6:40–7:50 · Hoàng Cao Sơn và Vũ Văn Duy · 70 giây)

**Sơn (~35 giây):** Bảng bên trái so sánh cùng mô hình ROI INT8 chính (128×128) trước và sau lượng tử hóa. File giảm 63,9%, từ 2,75 xuống 0,99 MB; riêng trọng số nhỏ 3,85 lần, phần còn lại là tham số lượng tử theo từng kênh. Trên tập validation, Top-1 chỉ giảm 1,96 điểm % (đạt chỉ tiêu dưới 3 điểm %), nhưng trên tập test giảm 4,15 điểm %, chủ yếu do biển đi chậm W.245 bị nhận nhầm thành nền; hướng khắc phục là áp dụng QAT. Về cắt tỉa, che 20 đến 40% kênh trên SSD mà không huấn luyện lại làm mAP sụp về gần 0 nên nhóm chưa dùng pruning.

**Duy (~35 giây):** Đo trực tiếp trên bo ESP32-S3 cho thấy bản INT8 chạy suy luận mất 283,7 ms — nhanh gấp 16,7 lần bản FP32 — và giảm Tensor Arena từ 1.106 xuống 359,7 KB trên PSRAM. Toàn bộ chu trình ở bản demo đạt 301,7 ms, tương đương 3,3 FPS, chưa đạt chỉ tiêu dưới 150 ms và từ 5 FPS trở lên. Chạy liên tục 30 phút ghi nhận 0 lỗi, 0 reset, nhiệt độ chip ổn định 42,8 đến 45,8 °C (SSD là 38,8 đến 39,8 °C), riêng dòng điện mA nhóm chưa đo trực tiếp do thiếu USB tester. Tiếp theo Sơn sẽ trình bày hai tối ưu bổ sung trên bo.

## Slide 12 — Tối ưu bổ sung đo trên bo (7:50–8:30 · Hoàng Cao Sơn · 40 giây)

Để vượt mốc 5 FPS và dưới 150 ms ngay trên bo thật, nhóm thử nghiệm hai hướng tối ưu bổ sung. Thứ nhất, nâng cấp thư viện tăng tốc ESP-NN từ bản 1.5.0 lên 1.6.0 và giữ nguyên mô hình ROI INT8 chính: đầu ra khớp từng bit trên 13/13 khung hình, thời gian suy luận giảm từ 295,4 xuống 172,2 ms, đạt 5,6 FPS và chạy bền 15 phút không lỗi.

Thứ hai, áp dụng chưng cất tri thức sang mô hình học sinh (Student KD) kích thước 64×64: thời gian suy luận chỉ còn 40,2 ms, đạt 19,9 FPS và nằm gọn trong 182 KB SRAM nội, đạt 88,5% trên tập test sạch và 10/13 biển dừng hình ngoài đường phố. Tuy nhiên, trên playlist demo 3 vòng mô hình học sinh chỉ đạt 24/27 do sót biển đi chậm và báo nhầm biển 80, nên bản demo chính vẫn giữ ROI INT8 (128×128) ổn định 27/27. Xin chuyển sang Hôn tổng kết.

## Slide 13 — Kết luận và hướng phát triển (8:30–9:30 · Trần Hoàng Hôn · 60 giây)

Tổng kết lại, nhóm đã hoàn thiện trọn vẹn chuỗi xử lý từ chuẩn hóa dữ liệu, mô phỏng 4 kịch bản thời tiết, huấn luyện AI, tối ưu TinyML đến kiểm thử trên phần cứng ESP32-S3-CAM. Bản demo ROI INT8 chính chạy ổn định 30 phút và đạt 27/27 trên bộ mẫu thử; hai tối ưu bổ sung đã chứng minh khả năng đạt 5,6 FPS với ESP-NN 1.6.0 và 19,9 FPS trong 182 KB SRAM nội với mô hình học sinh (Student KD) 64×64.

Điểm quan trọng không kém là nhóm nhìn rõ các giới hạn: rò rỉ cảnh làm kết quả đầy đủ lạc quan hơn 7 đến 14 điểm % Macro-F1, bản hiện tại mới phân loại vùng ROI kiểm soát (clip tốc độ thật 1× còn 0/13) và chưa đo trực tiếp dòng điện mA. Hướng phát triển tiếp theo là xây dựng Dataset v4 gom cụm cảnh toàn cục trước khi chia, bổ sung hai lớp còn thiếu và đưa biển P.124b vào lớp nền, ghép bộ tìm vùng kết hợp QAT và hoàn thiện vỏ chống nước IP65. Nhóm xác định đây là nguyên mẫu nghiên cứu, chưa phải thiết bị thương mại sẵn sàng lưu thông.

## Slide 14 — Tài liệu tham khảo (9:30–9:40 · Trần Hoàng Hôn · 10 giây)

Danh mục tài liệu tham khảo được lập theo chuẩn IEEE, khớp thứ tự trích dẫn trong báo cáo, gồm bốn công trình nhận diện biển báo, YOLO, MobileNetV2, ESP-NN, tài liệu ESP32-S3, TFLite Micro và quy chuẩn QCVN 41:2019/BGTVT.

## Slide 15 — Kết thúc / Hỏi & Đáp (9:40–10:00 · Trần Hoàng Hôn · 20 giây)

Nhóm 007 xin cảm ơn thầy Phan Đình Duy và các bạn đã lắng nghe. Phần thuyết trình đến đây kết thúc; nhóm xin chuyển sang phần demo trực tiếp trên bo thật (và video dự phòng) cũng như sẵn sàng tiếp nhận câu hỏi. Slide 16 đến 20 là các phụ lục về danh sách lớp, phân công, dữ liệu ngoài, phân tích chi tiết INT8, so sánh 3 baseline và 4 kịch bản thời tiết, sẽ mở ngay khi Hội đồng cần.

---

## Slide 16–20 — Phụ lục Q&A (chỉ mở khi Hội đồng hỏi, không trình bày trong 10 phút)

- **Slide 16:** Danh sách 10 lớp QCVN 41:2019/BGTVT và bảng phân công Nhóm 007 (tỷ lệ đóng góp chia đều `20%` mỗi thành viên, khớp Bảng 1.2 Mục 1.5 Báo cáo).
- **Slide 17:** Kết quả kiểm tra mô hình ROI INT8 chính trên tập dữ liệu kiểm tra độc lập bên ngoài Roboflow (`278` ảnh gốc / `352` crop, `3/10` lớp: đúng `82,3%` trên biển, báo nhầm `10,5%` nền chủ yếu do biển `P.124b` ngoài danh mục `22/29` lần).
- **Slide 18:** Confusion matrix FP32 vs Full INT8 trên `602` crop test (`roi_int8_evidence.py`) giải thích phần suy giảm tập trung ở `W.245` (`44/51 → 26/51`) và lỗi `50 → 40` có sẵn từ FP32 (`31/43`).
- **Slide 19:** Phân rã kích thước file INT8 `1.038.768 B` (`0,99 MB`): trọng số int8 + bias int32 nhỏ `3,85×` so với FP32, phần tăng thêm chủ yếu là tham số lượng tử per-channel (`218 KB` cho `18.632` kênh); file `.h` `6,49 MB` chỉ là mảng C dạng chữ.
- **Slide 20:** So sánh 3 họ mô hình baseline Đợt 1 (`MobileNetV2-SSD 160` vs `YOLOv8n 160` vs `YOLOv5u-nano 160 & 320ft` — Hình 4.2) và độ bền `YOLOv8n VR-TSD 640` qua 4 kịch bản thời tiết tổng hợp (Chuẩn `73,7%` → Ban đêm `57,1%` → Mưa `45,7%` → Che khuất `43,5%` → Mờ chuyển động `36,5%` — Hình 4.4).

## Tài liệu liên kết cho buổi diễn tập & bảo vệ

- [Bộ slide bản chốt (20 trang)](./Slide%20B%C3%A1o%20c%C3%A1o%20%C4%90%E1%BB%93%20%C3%A1n%20CE340%20Nh%C3%B3m%20007.pptx) và [Báo cáo Đồ án CE340 Nhóm 007](./B%C3%A1o%20c%C3%A1o%20%C4%90%E1%BB%93%20%C4%93n%20CE340%20Nh%C3%B3m%20007.docx).
- [Hướng dẫn diễn tập bấm giờ 10 phút, checklist 5 giây & Q&A 5 vai trò (Bước 7)](./huong_dan_dien_tap_va_van_dap_buoc7.md).
- [Hướng dẫn quay Video Demo & chụp ảnh phần cứng thật (Bước 3)](../05_firmware_esp32s3/huong_dan_quay_demo_va_chup_anh_buoc3.md).
- [Hướng dẫn đo dòng điện mA & vấn đáp năng lượng (Bước 6)](../05_firmware_esp32s3/huong_dan_do_dong_va_van_dap_buoc6.md).
- [Kịch bản demo và câu hỏi bảo vệ tổng hợp](./kich_ban_demo_va_thuyet_trinh.md).
