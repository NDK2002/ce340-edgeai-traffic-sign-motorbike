# Kịch bản thuyết trình & Demo đồ án CE340 — Tổng 10 phút

**Nhóm 007 — cập nhật tối 22/12/2026 theo thông báo mới của GVHD ThS. Phan Đình Duy (19:42 ngày 22/12).**
- **Lịch bảo vệ:** **18:45, Thứ Tư 23/12/2026** (11 nhóm; **Nhóm 007 xếp thứ 8/11**, sau Nhóm 12-2 và trước Nhóm B-Side).
- **Quy định thời lượng CỨNG:** **Tổng cộng tối đa 10 phút (`600 giây`) BAO GỒM CẢ TRÌNH BÀY SLIDE VÀ VIDEO DEMO.**
- **Phân bổ mục tiêu:** Thuyết trình **Slide 1–12 & 14–15** trong **`7:20` (`440 giây`)** + bấm phát **Video Demo nhúng trực tiếp trên Slide 13** (`Demo_CE340_Nhom007.mp4`, dài chính xác **`2:18` = `138 giây`**, không cần `Alt+Tab`) = **Tổng `9:38` (`578 giây`)**, dư **`22 giây`** biên an toàn để tuyệt đối không lố `10:00`. *(Tài liệu tham khảo đầy đủ gồm 10 nguồn chuẩn IEEE nằm ở trang 29–30 Báo cáo để giữ đúng 20 slide kèm Slide 13 Demo.)*
- **Slide 16–20** là các slide phụ lục Q&A (10 lớp QCVN & phân công `20%`/TV, dữ liệu ngoài, confusion matrix FP32/INT8, phân rã kích thước `0,99 MB`, so sánh 3 baseline & 4 thời tiết) — chỉ mở khi Hội đồng hỏi, không trình bày trong 10 phút. Bo mạch thật của Duy cắm sẵn để kiểm chứng thêm trong phần Q&A nếu thầy yêu cầu.

> **Lưu ý bấm giờ:** Cả nhóm chạy thử 2 lượt bấm giờ theo [Hướng dẫn diễn tập & vấn đáp Bước 7](./huong_dan_dien_tap_va_van_dap_buoc7.md), giữ đúng nhịp chuyển lời. Nếu cần thêm biên an toàn (~25 giây), có thể phát `Demo_CE340_Nhom007.mp4` ở tốc độ `1,2×` (`1:55`).

| Phần / Slide | Nội dung chính | Người trình bày | Thời gian | Mốc kết thúc |
| :---: | :--- | :--- | :---: | :---: |
| 1 | Giới thiệu | Trần Hoàng Hôn | 15 giây | 0:15 |
| 2 | Nội dung trình bày *(lướt nhanh)* | Trần Hoàng Hôn | 10 giây | 0:25 |
| 3 | Bài toán và mục tiêu | Trần Hoàng Hôn | 30 giây | 0:55 |
| 4 | Nghiên cứu liên quan | Hoàng Cao Sơn | 25 giây | 1:20 |
| 5 | TinyML, PTQ INT8 và Pruning | Hoàng Cao Sơn | 35 giây | 1:55 |
| 6 | Kiến trúc tổng thể | Vũ Văn Duy | 30 giây | 2:25 |
| 7 | Thiết kế phần cứng & sơ đồ nối dây | Vũ Văn Duy | 30 giây | 2:55 |
| 8 | Phần mềm 2 lõi và mô phỏng thời tiết | Vũ Văn Duy | 35 giây | 3:30 |
| 9 | Dữ liệu v3 và phát hiện rò rỉ cảnh | Nguyễn Duy Khang | 45 giây | 4:15 |
| 10 | Kết quả mô hình AI (ROI & YOLO) | Phạm Thành Trung | 45 giây | 5:00 |
| 11 | Tối ưu TinyML & đo trên bo ESP32-S3 | Sơn (30s) + Duy (25s) | 55 giây | 5:55 |
| 12 | Tối ưu bổ sung đo trên bo | Hoàng Cao Sơn | 30 giây | 6:25 |
| **13** | **Demo thực tế trên ESP32-S3-CAM (Video nhúng sẵn)** | **Hôn bấm Play · Duy thuyết minh ngắn** | **2:18 (`138s`)** | **8:43** |
| 14 | Kết luận và hướng phát triển | Trần Hoàng Hôn | 45 giây | 9:28 |
| 15 | Kết thúc (Hỏi & Đáp) | Trần Hoàng Hôn | 10 giây | **9:38** |
| 16–20 | Phụ lục Q&A (`16`..`20` + `Enter`) | Phụ lục Q&A | 0 giây | Khi thầy hỏi |

---

## Slide 1 — Giới thiệu (0:00–0:15 · Trần Hoàng Hôn · 15 giây)

Kính chào thầy Phan Đình Duy và các bạn. Nhóm 007 xin trình bày đồ án nhận diện biển báo giao thông Việt Nam cho xe máy ứng dụng Edge AI và TinyML, triển khai trực tiếp trên vi điều khiển ESP32-S3.

## Slide 2 — Nội dung (0:15–0:25 · Trần Hoàng Hôn · 10 giây)

Bài báo cáo gồm năm phần: bài toán và mục tiêu, cơ sở TinyML, thiết kế hệ thống, kết quả thực nghiệm kèm video demo, và cuối cùng là kết luận, hướng phát triển.

## Slide 3 — Bài toán và mục tiêu (0:25–0:55 · Trần Hoàng Hôn · 30 giây)

Xe máy chiếm hơn 80% lưu lượng tại Việt Nam nhưng người lái dễ bỏ sót biển cấm, tốc độ khi mưa, thiếu sáng hoặc bị che khuất. Các bộ ADAS ô tô giá 3 đến 8 triệu đồng, dùng nguồn 12V nên không hợp xe máy; vì vậy nhóm hướng tới thiết bị xử lý ngoại tuyến dưới 500 nghìn đồng.

Từ 12 lớp dự kiến ban đầu, hai lớp thiếu dữ liệu độc lập nên bản hiện tại chốt 10 lớp QCVN 41:2019 và 1 lớp nền, với mục tiêu thiết kế dưới 150 ms, 5 đến 10 FPS và INT8 giảm tối đa 3 điểm %. Sau đây Sơn trình bày cơ sở kỹ thuật.

## Slide 4 — Nghiên cứu liên quan (0:55–1:20 · Hoàng Cao Sơn · 25 giây)

Các công trình trước đạt độ chính xác cao nhưng chạy trên FPGA, GPU hoặc Jetson có giá vài triệu đồng. Dòng cuối là bản demo của nhóm trên ESP32-S3 giá khoảng 450 nghìn đồng: mô hình 0,99 MB đạt 3,3 FPS và Top-1 77,74% trên tập kiểm thử cắt vùng. Do nhóm phân loại vùng cắt sẵn còn các nghiên cứu trên phát hiện toàn ảnh nên bảng này chủ yếu đối chiếu khoảng cách về phần cứng và chi phí.

## Slide 5 — TinyML, PTQ INT8 và Pruning (1:20–1:55 · Hoàng Cao Sơn · 35 giây)

Lượng tử hóa PTQ Full INT8 chuyển số thực 32-bit sang số nguyên 8-bit theo công thức $r = S \times (q - Z)$, dùng hệ số tỷ lệ riêng cho từng kênh trọng số và hiệu chuẩn kích hoạt bằng 150 ảnh tập train để tránh rò rỉ. Trọng số giảm gần 4 lần và chạy nhanh hơn vì ESP-NN chỉ tăng tốc phép tính int8. Về cắt tỉa, cắt từng trọng số rời rạc không giảm thời gian trên ESP-NN do thiếu nhân tính thưa; chỉ cắt nguyên kênh kèm huấn luyện lại mới có tác dụng. Xin chuyển sang Duy trình bày thiết kế hệ thống.

## Slide 6 — Kiến trúc tổng thể (1:55–2:25 · Vũ Văn Duy · 30 giây)

Nhóm tách rõ hai nhánh: nhánh đối chứng dùng YOLO phát hiện toàn khung trên máy tính, còn nhánh biên dùng bộ phân loại vùng quan tâm ROI chạy trực tiếp trên ESP32-S3. Hai chỉ số này không tương đương nhau; ở bản demo hiện tại, vùng biển được kiểm soát trên bàn thử và nhóm chưa chứng minh thiết bị tự tìm biển ổn định ngoài đường phố.

## Slide 7 — Thiết kế phần cứng & sơ đồ nối dây (2:25–2:55 · Vũ Văn Duy · 30 giây)

Phần cứng gồm bo ESP32-S3-CAM N16R8, camera OV3660, màn hình OLED 1,3 inch I2C, đèn LED đỏ, còi PWM và nút tắt tiếng. Toàn bộ chân ngoại vi theo sơ đồ nối dây đều né dải chân Octal PSRAM (GPIO33 đến 37). Nhóm lắp thêm tụ 470 µF chống sụt áp Brownout khi chụp ảnh đồng thời phát còi, và dùng transistor S8050 cách ly dòng còi khỏi chân vi điều khiển.

## Slide 8 — Phần mềm 2 lõi và mô phỏng thời tiết (2:55–3:30 · Vũ Văn Duy · 35 giây)

Firmware chia hai tác vụ FreeRTOS chạy song song: Core 1 chụp ảnh và suy luận, Core 0 điều khiển OLED, LED, còi và nút tắt tiếng. Bộ lọc chống báo nhầm yêu cầu trùng lớp 3 khung liên tiếp kèm thời gian nghỉ và kiểm tra camera bị che hoặc quá tối. Song song, nhóm dùng Albumentations mô phỏng 4 kịch bản mưa, mờ rung, che khuất và ban đêm để đánh giá độ nhạy, không thay thế thử nghiệm ngoài trời. Sau đây Khang trình bày phần dữ liệu.

## Slide 9 — Dữ liệu v3 và phát hiện rò rỉ cảnh (3:30–4:15 · Nguyễn Duy Khang · 45 giây)

Dataset v3 gồm 3.275 ảnh và 4.177 biển báo từ hai nguồn Việt Nam cho 10 lớp biển; bộ ROI có 11 lớp gồm 10 lớp biển và 1 lớp nền.

Khi kiểm chứng 107 nhóm cảnh bằng đặc trưng SIFT/FLANN kết hợp rà trực quan, nhóm phát hiện không trùng pixel vẫn còn rò rỉ cảnh giữa các tập nên đã tách tập kiểm tra sạch độc lập: giữ 32% ảnh validation và 46% ảnh test. Nhờ đó, nhóm đánh giá minh bạch rằng điểm trên tập đầy đủ có xu hướng lạc quan hơn thực tế. Xin chuyển sang Trung trình bày kết quả AI.

## Slide 10 — Kết quả mô hình AI (4:15–5:00 · Phạm Thành Trung · 45 giây)

Trên nhánh triển khai bo, bộ phân loại ROI MobileNetV2 đạt Top-1 81,89% và Macro-F1 77,37% ở FP32 trên 602 mẫu test đầy đủ; sau lượng tử hóa INT8 đạt Top-1 77,74% và Macro-F1 72,56%. Trên tập test sạch 235 mẫu (7 lớp), Top-1 đạt 71,06% ở FP32 và 68,09% ở INT8.

Ở nhánh đối chứng toàn khung trên máy tính, YOLOv8n 640×640 đạt mAP@0.5 là 73,69% và mAP@0.5:0.95 là 52,03% trên 327 ảnh test; mô hình này chưa chạy trên bo và không so trực tiếp với Top-1 của classifier. Tiếp theo Sơn và Duy trình bày phần tối ưu và đo bo thật.

*(Ghi chú Q&A — Macro-Precision / Macro-Recall ROI 11 lớp: Val FP32 `88,14% / 87,26%` → INT8 `85,37% / 83,74%`; Test FP32 `84,44% / 77,05%` → INT8 `81,56% / 72,47%`; Test sạch 7 lớp FP32 `92,41% / 64,01%` → INT8 `77,08% / 61,10%`.)*

## Slide 11 — Tối ưu TinyML & đo trên bo ESP32-S3 (5:00–5:55 · Sơn 30s + Duy 25s · 55 giây)

**Sơn (~30 giây):** Bảng bên trái so sánh mô hình ROI INT8 chính (128×128) trước và sau nén: file giảm 63,9%, từ 2,75 xuống 0,99 MB; riêng trọng số nhỏ 3,85 lần, phần chênh là tham số lượng tử theo từng kênh. Trên tập validation Top-1 chỉ giảm 1,96 điểm %, còn trên tập test giảm 4,15 điểm % chủ yếu ở biển đi chậm W.245 — hướng sửa là QAT. Về cắt tỉa, che 20–40% kênh trên SSD không fine-tune làm mAP tụt gần 0 nên nhóm không dùng. Mời Duy trình bày đo bo.

**Duy (~25 giây):** Trên ESP32-S3 thật, bản INT8 suy luận mất 283,7 ms — nhanh gấp 16,7 lần FP32 — giảm Tensor Arena xuống 359,7 KB trên PSRAM; toàn chu trình đạt 301,7 ms (3,3 FPS), chưa đạt mục tiêu dưới 150 ms. Soak test 30 phút ghi nhận 0 lỗi, 0 reset, nhiệt độ ổn định 42,8 đến 45,8 °C (SSD là 38,8 đến 39,8 °C); riêng dòng điện mA chưa đo trực tiếp do thiếu USB tester. Mời Sơn nêu hai tối ưu bổ sung.

## Slide 12 — Tối ưu bổ sung đo trên bo (5:55–6:25 · Hoàng Cao Sơn · 30 giây)

Nhóm thử thêm hai hướng tối ưu trực tiếp trên bo: nâng cấp ESP-NN từ 1.5.0 lên 1.6.0 giữ đầu ra khớp từng bit và giảm độ trễ xuống 172,2 ms (5,6 FPS); chưng cất tri thức sang mô hình học sinh (Student KD) 64×64 đạt 40,2 ms (19,9 FPS), gọn trong 182 KB SRAM nội và đạt 88,5% trên test sạch. Tuy nhiên trên playlist demo 3 vòng bản học sinh chỉ đạt 24/27 nên bản demo chính vẫn giữ ROI INT8 (128×128) ổn định 27/27. Sau đây mời thầy và các bạn xem video demo thực tế trên bo ESP32-S3.

## Slide 13 — Demo thực tế trên ESP32-S3-CAM (6:25–8:43 · Hôn bấm Play ngay trên slide, Duy thuyết minh ngắn · 2 phút 18 giây)

- **Thao tác mượt (không cần `Alt+Tab`):** Hôn chuyển sang **Slide 13** và bấm trực tiếp vào khung video `Demo_CE340_Nhom007.mp4` đã nhúng sẵn (nhớ bật **`Include computer sound / Share audio`** khi chia sẻ màn hình; vẫn mở sẵn file rời trên Media Player làm dự phòng).
- **Duy thuyết minh ngắn kèm hình ảnh trong video (không nói dài gây át tiếng Buzzer):**
  - *0:00–0:25:* Giới thiệu bộ mạch thật trên bàn test gồm ESP32-S3-CAM, OLED SH1106, LED đỏ, còi Buzzer và nút Mute.
  - *0:25–1:40:* Nhấn mạnh khi đưa từng biển báo vào khung ROI, màn hình OLED đổi icon đúng loại biển (`P.102`, `P.124a`, `P.104`, `P.127`), đèn LED sáng và còi Buzzer phát cảnh báo sau khi xác nhận đủ 3 khung liên tiếp (`3,2 FPS`, `296 ms`); thao tác nút Mute tắt tiếng còi nhưng giữ OLED/LED.
  - *1:40–2:18:* Chỉ nhanh ca nhầm biển tốc độ (`80→60`, `50→40`) để minh bạch giới hạn và kiểm thử che ống kính báo `CAMERA BI CHE`.
- **Kết thúc video:** Hôn bấm `Next` chuyển ngay sang **Slide 14** (Kết luận).

## Slide 14 — Kết luận và hướng phát triển (8:43–9:28 · Trần Hoàng Hôn · 45 giây)

Tổng kết lại, nhóm đã hoàn thiện chuỗi xử lý đầu cuối từ dữ liệu, tăng cường thời tiết, huấn luyện AI, nén TinyML đến vận hành ổn định 30 phút và đạt 27/27 trên bo thật ESP32-S3-CAM; các tối ưu bổ sung chứng minh tiềm năng đạt 5,6 FPS (ESP-NN 1.6.0) và 19,9 FPS trong 182 KB SRAM (Student KD).

Nhóm thẳng thắn nhìn nhận các giới hạn hiện tại: rò rỉ cảnh làm tập đầy đủ lạc quan hơn 7–14 điểm % Macro-F1, bản hiện tại mới phân loại vùng ROI kiểm soát (clip đường phố 1× đạt 0/13) và chưa đo trực tiếp dòng điện mA. Hướng phát triển tiếp theo là xây dựng Dataset v4 gom cụm cảnh toàn cục, bổ sung hai lớp còn thiếu, kết hợp bộ đề xuất vùng với QAT và đóng vỏ chống nước IP65.

## Slide 15 — Kết thúc / Hỏi & Đáp (9:28–9:38 · Trần Hoàng Hôn · 10 giây)

Phần trình bày và demo của Nhóm 007 đến đây kết thúc — xin cảm ơn thầy Phan Đình Duy và các bạn đã lắng nghe. Tài liệu tham khảo đầy đủ (10 nguồn chuẩn IEEE) được trình bày trong quyển báo cáo; nhóm đã chuẩn bị sẵn các Slide Phụ lục 16–20 cùng bo mạch thật để trả lời câu hỏi của thầy.

---

## Slide 16–20 — Phụ lục Q&A (chỉ mở khi Hội đồng hỏi, không trình bày trong 10 phút)

- **Slide 16 (`16` + `Enter`):** Danh sách 10 lớp QCVN 41:2019/BGTVT và bảng phân công Nhóm 007 (tỷ lệ đóng góp chia đều `20%`/thành viên, khớp Bảng 1.2 Mục 1.5 Báo cáo).
- **Slide 17 (`17` + `Enter`):** Kết quả kiểm tra mô hình ROI INT8 chính trên tập dữ liệu kiểm tra độc lập bên ngoài Roboflow (`278` ảnh gốc / `352` crop, `3/10` lớp: đúng `82,3%` trên biển, báo nhầm `10,5%` nền chủ yếu do biển `P.124b` ngoài danh mục `22/29` lần).
- **Slide 18 (`18` + `Enter`):** Confusion matrix FP32 vs Full INT8 trên `602` crop test (`roi_int8_evidence.py`) giải thích phần suy giảm tập trung ở `W.245` (`44/51 → 26/51`) và lỗi `50 → 40` có sẵn từ FP32 (`31/43`).
- **Slide 19 (`19` + `Enter`):** Phân rã kích thước file INT8 `1.038.768 B` (`0,99 MB`): trọng số int8 + bias int32 nhỏ `3,85×` so với FP32, phần tăng thêm chủ yếu là tham số lượng tử per-channel (`218 KB` cho `18.632` kênh); file `.h` `6,49 MB` chỉ là mảng C dạng chữ.
- **Slide 20 (`20` + `Enter`):** So sánh 3 họ mô hình baseline Đợt 1 (`MobileNetV2-SSD 160` vs `YOLOv8n 160` vs `YOLOv5u-nano 160 & 320ft` — Hình 4.2) và độ bền `YOLOv8n VR-TSD 640` qua 4 kịch bản thời tiết tổng hợp (Chuẩn `73,7%` → Ban đêm `57,1%` → Mưa `45,7%` → Che khuất `43,5%` → Mờ chuyển động `36,5%` — Hình 4.4).

## Tài liệu liên kết cho buổi diễn tập & bảo vệ

- [Bộ slide bản chốt (20 trang)](./Slide%20B%C3%A1o%20c%C3%A1o%20%C4%90%E1%BB%93%20%C3%A1n%20CE340%20Nh%C3%B3m%20007.pptx) và [Báo cáo Đồ án CE340 Nhóm 007](./B%C3%A1o%20c%C3%A1o%20%C4%90%E1%BB%93%20%C3%A1n%20CE340%20Nh%C3%B3m%20007.docx).
- [Video Demo chính thức (`Demo_CE340_Nhom007.mp4`, 2 phút 18 giây)](../N%E1%BB%99p%20%C4%91%E1%BB%93%20%C3%A1n%20cu%E1%BB%91i%20k%E1%BB%B3/03%20S%E1%BA%A3n%20ph%E1%BA%A9m/03%20Video%20demo/Demo_CE340_Nhom007.mp4).
- [Hướng dẫn diễn tập bấm giờ tổng 10 phút, checklist 5 giây & Q&A 5 vai trò (Bước 7)](./huong_dan_dien_tap_va_van_dap_buoc7.md).
- [Hướng dẫn đo dòng điện mA & vấn đáp năng lượng (Bước 6)](../05_firmware_esp32s3/huong_dan_do_dong_va_van_dap_buoc6.md).
- [Kịch bản demo và câu hỏi bảo vệ tổng hợp](./kich_ban_demo_va_thuyet_trinh.md).
