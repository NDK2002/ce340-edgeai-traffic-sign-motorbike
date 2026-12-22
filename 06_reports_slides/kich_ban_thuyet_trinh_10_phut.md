# Kịch bản thuyết trình & Demo đồ án CE340 — Tổng 10 phút (Bản 1 người trình bày xuyên suốt)

**Nhóm 007 — cập nhật tối 22/12/2026 theo thông báo mới của GVHD ThS. Phan Đình Duy (19:42 ngày 22/12).**
- **Lịch bảo vệ:** **18:45, Thứ Tư 23/12/2026** (11 nhóm; **Nhóm 007 xếp thứ 8/11**, sau Nhóm 12-2 và trước Nhóm B-Side).
- **Hình thức trình bày:** **1 đại diện (Trần Hoàng Hôn) tự thuyết trình xuyên suốt Slide 1–15 và điều khiển + thuyết minh Video Demo** nhằm loại bỏ hoàn toàn độ trễ chuyển mic giữa 5 người, chủ động kiểm soát nhịp thời gian và chắc chắn hoàn thành trong **10 phút**. **Cả 5/5 thành viên đều có mặt đầy đủ để trực tiếp trả lời phần Hỏi & Đáp (Q&A)** theo đúng mảng phụ trách (bo mạch thật của Duy vẫn cắm sẵn để kiểm chứng nếu thầy yêu cầu).
- **Quy định thời lượng CỨNG:** **Tổng cộng tối đa 10 phút (`600 giây`) BAO GỒM CẢ TRÌNH BÀY SLIDE VÀ VIDEO DEMO.**
- **Phân bổ mục tiêu (Solo):** Thuyết trình **Slide 1–12 & 14–15** trong **`6:55` (`415 giây`, ~`1.105` từ — đọc chậm rãi, rõ số vẫn dư thời gian)** + bấm phát **Video Demo nhúng trực tiếp trên Slide 13** (`Demo_CE340_Nhom007.mp4`, dài chính xác **`2:18` = `138 giây`**, không cần `Alt+Tab`) = **Tổng `9:13` (`553 giây`)**, dư **`47 giây`** biên an toàn để tuyệt đối không lố `10:00`. *(Tài liệu tham khảo đầy đủ gồm 10 nguồn chuẩn IEEE nằm ở trang 29–30 Báo cáo để giữ đúng 20 slide kèm Slide 13 Demo.)*
- **Slide 16–20** là các slide phụ lục Q&A (10 lớp QCVN & phân công `20%`/TV, dữ liệu ngoài, confusion matrix FP32/INT8, phân rã kích thước `0,99 MB`, so sánh 3 baseline & 4 thời tiết) — chỉ mở khi Hội đồng hỏi, không trình bày trong 10 phút.

> **3 mốc canh đồng hồ sống còn (đặt điện thoại bấm giờ trước mặt):**
> 1. **Hết Slide 6 (`~2:15`):** Nếu đã quá `2:30` → nói rút gọn Slide 7–8 (chỉ đọc thông số chính).
> 2. **Bắt đầu Slide 13 Video Demo (`~5:55`, trần cứng `6:35`):** Vì sau đó còn `2:18` video + `~1:00` Slide 14–15 = `3:18`, bắt buộc bấm Play **trước mốc `6:35`**. Nếu lỡ chạm `6:45`, phát `Demo_CE340_Nhom007.mp4` ở tốc độ `1,2×` (`1:55`) để vẫn kết thúc trước `9:45`.
> 3. **Hết Video Demo (`~8:13`, trần cứng `8:55`):** Bấm `Next` ngay sang Slide 14, chốt gọn Slide 14–15 trong `50–60 giây` để về đích an toàn trước `9:55`.
>
> *(Mẹo giữ hơi khi nói 1 mình: 2 phút 18 giây Video Demo ở Slide 13 là khoảng nghỉ giọng — chỉ đệm 3 câu thuyết minh ngắn ở các mốc chính và để tiếng còi Buzzer phát rõ.)*

| Phần / Slide | Nội dung chính | Thời gian | Mốc kết thúc | Ghi chú thao tác (Solo) |
| :---: | :--- | :---: | :---: | :--- |
| 1 | Giới thiệu | 15 giây | 0:15 | Mở bài tự tin, giới thiệu đại diện Nhóm 007 |
| 2 | Nội dung trình bày *(lướt nhanh)* | 10 giây | 0:25 | Nêu gọn 5 phần, bấm qua ngay |
| 3 | Bài toán và mục tiêu | 30 giây | 0:55 | Nhấn `<500k ₫`, `10 lớp + 1 nền`, KPI mục tiêu |
| 4 | Nghiên cứu liên quan | 25 giây | 1:20 | Chỉ dòng cuối ESP32-S3, lưu ý khác detector/classifier |
| 5 | TinyML, PTQ INT8 và Pruning | 30 giây | 1:50 | Công thức INT8, `150` ảnh train, lý do Pruning |
| 6 | Kiến trúc tổng thể | 25 giây | 2:15 | **Mốc kiểm tra 1** — phân tách 2 nhánh rõ ràng |
| 7 | Thiết kế phần cứng & sơ đồ nối dây | 25 giây | 2:40 | Né `GPIO33–37`, tụ `470 µF`, transistor `S8050` |
| 8 | Phần mềm 2 lõi và mô phỏng thời tiết | 30 giây | 3:10 | FreeRTOS 2 lõi, lọc `3 khung`, 4 thời tiết |
| 9 | Dữ liệu v3 và phát hiện rò rỉ cảnh | 35 giây | 3:45 | `3.275` ảnh, `SIFT/FLANN`, tập sạch `32% / 46%` |
| 10 | Kết quả mô hình AI (ROI & YOLO) | 40 giây | 4:25 | So FP32/INT8 (đầy đủ & sạch) + YOLO đối chứng |
| 11 | Tối ưu TinyML & đo trên bo ESP32-S3 | 55 giây | 5:20 | Bảng trái (nén `0,99 MB`, `W.245`) → Phải (`283,7 ms`, soak) |
| 12 | Tối ưu bổ sung đo trên bo | 35 giây | 5:55 | **Mốc kiểm tra 2** (`5,6 FPS`, `19,9 FPS`, giữ `27/27`) |
| **13** | **Demo thực tế trên ESP32-S3-CAM (Video nhúng sẵn)** | **2:18 (`138s`)** | **8:13** | **Bấm Play trực tiếp · thuyết minh 3 mốc ngắn + lấy hơi** |
| 14 | Kết luận và hướng phát triển | 45 giây | 8:58 | Chốt kết quả, 3 giới hạn minh bạch & hướng mở |
| 15 | Kết thúc (Hỏi & Đáp) | 15 giây | **9:13** | Mời cả 5 thành viên cùng sẵn sàng Q&A |
| 16–20 | Phụ lục Q&A (`16`..`20` + `Enter`) | 0 giây | Khi thầy hỏi | Chỉ mở khi Hội đồng đặt câu hỏi |

---

## Slide 1 — Giới thiệu (0:00–0:15 · 15 giây)

Dạ em chào thầy Phan Đình Duy và các bạn. Em là Trần Hoàng Hôn, đại diện Nhóm 007. Hôm nay em xin trình bày và demo đồ án nhận diện biển báo giao thông Việt Nam cho xe máy bằng Edge AI và TinyML trên ESP32-S3.

## Slide 2 — Nội dung (0:15–0:25 · 10 giây)

Bài nói gồm 5 phần ngắn gọn: bài toán và mục tiêu, kỹ thuật TinyML, thiết kế hệ thống, kết quả kèm video demo, và cuối cùng là kết luận.

## Slide 3 — Bài toán và mục tiêu (0:25–0:55 · 30 giây)

Ở Việt Nam, xe máy chiếm hơn 80% lượng xe ngoài đường, nhưng đi trời mưa, tối hay bị che khuất rất dễ sót biển báo. Các bộ ADAS cho ô tô giá tới 3–8 triệu, dùng điện 12V nên không hợp xe máy; vì vậy nhóm làm một bộ chạy offline với chi phí dưới 500 nghìn đồng.

Do 2 lớp thiếu ảnh độc lập, bản hiện tại chốt 10 loại biển theo quy chuẩn 41:2019 và 1 lớp nền. Mục tiêu nhóm đặt ra là xử lý dưới 150 ms, đạt 5 đến 10 FPS, và nén INT8 giảm tối đa 3 điểm %.

## Slide 4 — Nghiên cứu liên quan (0:55–1:20 · 25 giây)

Các nghiên cứu trước đạt độ chính xác rất cao, nhưng đều chạy trên FPGA, GPU hay Jetson tốn vài triệu đồng. Bộ demo của nhóm trên ESP32-S3 chỉ tầm 450 nghìn: mô hình 0,99 MB, đạt 3,3 FPS và Top-1 77,74%. Lưu ý nhỏ là nhóm đang phân loại vùng cắt sẵn còn họ tìm biển trên cả ảnh, nên bảng này chủ yếu so về phần cứng và giá tiền ạ.

## Slide 5 — TinyML, PTQ INT8 và Pruning (1:20–1:50 · 30 giây)

Để nhét vừa mô hình lên vi điều khiển, nhóm dùng nén PTQ Full INT8 — đổi số thực FP32 sang số nguyên INT8 theo công thức $r = S \times (q - Z)$. Nhóm nén riêng từng kênh trọng số và dùng 150 ảnh tập train để hiệu chuẩn cho khỏi lộ dữ liệu test. Nhờ vậy trọng số nhẹ gần 4 lần và chạy nhanh hơn vì ESP-NN hỗ trợ sẵn phép tính int8.

Còn cắt tỉa (Pruning), cắt lẻ từng trọng số không làm nhanh hơn trên ESP-NN; phải cắt nguyên kênh rồi huấn luyện lại mới có tác dụng.

## Slide 6 — Kiến trúc tổng thể (1:50–2:15 · 25 giây)

Về thiết kế, nhóm tách rõ 2 nhánh: nhánh đối chứng chạy YOLO trên máy tính để tìm biển trên toàn khung hình, còn nhánh chính trên bo ESP32-S3 chỉ phân loại vùng cắt sẵn ROI. Hai chỉ số này không so trực tiếp với nhau. Nhóm cũng nói thẳng là hiện tại mới test vùng biển có kiểm soát trên bàn, chứ chưa chứng minh thiết bị tự tìm biển ổn định ngoài đường phố.

## Slide 7 — Thiết kế phần cứng & sơ đồ nối dây (2:15–2:40 · 25 giây)

Phần cứng gồm bo ESP32-S3-CAM N16R8, camera OV3660, màn hình OLED 1,3 inch I2C, đèn LED đỏ, còi Buzzer và nút tắt tiếng. Lúc nối dây, nhóm né hẳn dải chân GPIO33 đến 37 để không đụng bộ nhớ Octal PSRAM. Nhóm gắn thêm tụ 470 µF tránh sụt áp gây reset lúc vừa chụp ảnh vừa hú còi, và dùng transistor S8050 để còi không kéo dòng trực tiếp từ chân chip.

## Slide 8 — Phần mềm 2 lõi và mô phỏng thời tiết (2:40–3:10 · 30 giây)

Về phần mềm, nhóm chia 2 lõi bằng FreeRTOS: Core 1 lo chụp ảnh và chạy AI, Core 0 lo hiển thị OLED, LED, còi và đọc nút tắt tiếng. Để đỡ báo nhầm, máy phải nhận đúng cùng một biển 3 khung hình liên tiếp mới kêu, kèm thời gian nghỉ, đồng thời tự kiểm tra nếu camera bị che hoặc quá tối. Song song đó, nhóm dùng Albumentations giả lập 4 kiểu thời tiết mưa, mờ rung, che khuất và ban đêm để test độ nhạy — tất nhiên không thay được chạy thử ngoài trời.

## Slide 9 — Dữ liệu v3 và phát hiện rò rỉ cảnh (3:10–3:45 · 35 giây)

Sang phần kết quả, bộ Dataset v3 có 3.275 ảnh và 4.177 biển báo gom từ hai nguồn Việt Nam cho 10 loại biển; riêng bộ ROI thêm lớp nền thành 11 lớp.

Khi kiểm tra 107 nhóm cảnh bằng SIFT/FLANN kết hợp rà bằng mắt, nhóm phát hiện tuy không trùng pixel nhưng vẫn bị trùng bối cảnh giữa train và test, gọi là rò rỉ cảnh. Nhóm liền tách riêng tập kiểm tra sạch độc lập — giữ 32% ảnh validation và 46% ảnh test — để báo cáo minh bạch xem tập đầy đủ đang bị "ảo" bao nhiêu.

## Slide 10 — Kết quả mô hình AI (3:45–4:25 · 40 giây)

Ở nhánh chạy biên, ROI MobileNetV2 test trên đủ 602 mẫu đạt Top-1 81,89% và Macro-F1 77,37% với bản FP32; nén xuống INT8 còn Top-1 77,74% và Macro-F1 72,56%. Còn trên tập test sạch 235 mẫu gồm 7 lớp, bản FP32 đạt Top-1 71,06% và INT8 đạt 68,09%.

Ở nhánh đối chứng trên máy tính, YOLOv8n 640×640 đạt mAP@0.5 là 73,69% và mAP@0.5:0.95 là 52,03% trên 327 ảnh test; mô hình này chỉ chạy trên PC và không so trực tiếp với Top-1 ạ.

*(Ghi chú Q&A — Macro-Precision / Macro-Recall ROI 11 lớp: Val FP32 `88,14% / 87,26%` → INT8 `85,37% / 83,74%`; Test FP32 `84,44% / 77,05%` → INT8 `81,56% / 72,47%`; Test sạch 7 lớp FP32 `92,41% / 64,01%` → INT8 `77,08% / 61,10%`.)*

## Slide 11 — Tối ưu TinyML & đo trên bo ESP32-S3 (4:25–5:20 · 55 giây)

Bảng bên trái là kết quả nén ROI INT8 128×128: dung lượng giảm 63,9%, từ 2,75 xuống 0,99 MB; tính riêng trọng số nhỏ đi 3,85 lần, phần còn dư là do lưu tham số lượng tử từng kênh. Trên tập val Top-1 chỉ tụt 1,96 điểm %, còn trên test tụt 4,15 điểm % chủ yếu ở biển "đi chậm" W.245 — hướng sửa là dùng QAT. Nhóm cũng thử cắt tỉa 20–40% kênh trên SSD mà không train lại thì mAP rớt gần về 0 nên bỏ luôn.

Bảng bên phải là đo trên bo ESP32-S3 thật: bản INT8 chạy AI mất 283,7 ms — nhanh gấp 16,7 lần FP32 — bộ nhớ Tensor Arena tốn 359,7 KB trên PSRAM. Tính cả chu trình là 301,7 ms tức 3,3 FPS, vẫn chưa đạt dưới 150 ms. Cho chạy liên tục 30 phút thì 0 lỗi, 0 reset, mạch ấm tầm 42,8 đến 45,8 °C (bản SSD 38,8 đến 39,8 °C); riêng dòng mA nhóm chưa đo được do thiếu đồng hồ đo USB.

## Slide 12 — Tối ưu bổ sung đo trên bo (5:20–5:55 · 35 giây)

Để cải thiện tốc độ, nhóm thử thêm 2 cách ngay trên bo. Thứ nhất là nâng ESP-NN từ 1.5.0 lên 1.6.0: kết quả khớp từng bit mà thời gian giảm còn 172,2 ms, đạt 5,6 FPS. Thứ hai là chưng cất tri thức sang bản học sinh Student KD 64×64: chạy chỉ 40,2 ms (~19,9 FPS), gọn trong 182 KB SRAM nội và đạt 88,5% trên tập test sạch. Nhưng khi test quay vòng 3 lượt trên bàn, bản học sinh chỉ đúng 24/27 lần nên bản demo chính nhóm vẫn giữ ROI INT8 128×128 vì nó ổn định đủ 27/27.

Sau đây em xin phát video demo thực tế trên mạch ạ.

## Slide 13 — Demo thực tế trên ESP32-S3-CAM (5:55–8:13 · 2 phút 18 giây)

- **Thao tác mượt (không cần `Alt+Tab`):** Chuyển sang **Slide 13** và bấm trực tiếp vào khung video `Demo_CE340_Nhom007.mp4` đã nhúng sẵn (nhớ bật **`Include computer sound / Share audio`** khi chia sẻ màn hình; vẫn mở sẵn file rời trên Media Player làm dự phòng).
- **Thuyết minh ngắn 3 mốc (tránh nói dài gây át tiếng Buzzer, đồng thời lấy hơi nhẹ trước phần kết):**
  - *0:00–0:25:* *"Đây là bộ mạch thật nhóm lắp trên bàn thử ạ, gồm ESP32-S3-CAM, màn hình OLED SH1106, đèn LED đỏ, còi Buzzer và nút tắt tiếng."*
  - *0:25–1:40:* *"Khi đưa từng biển vào khung ROI, màn hình OLED đổi đúng biểu tượng biển (`P.102`, `P.124a`, `P.104`, `P.127`), đèn sáng và còi kêu sau đúng 3 khung liên tiếp ở tầm `3,2 FPS` (`296 ms`); bấm nút Mute sẽ tắt tiếng còi nhưng màn hình với đèn vẫn báo bình thường."*
  - *1:40–2:18:* *"Cuối video nhóm quay rõ luôn mấy ca máy nhận nhầm biển tốc độ (`80→60`, `50→40`) để minh bạch hạn chế, cộng thêm test lấy tay che ống kính thì màn hình báo `CAMERA BI CHE`."*
- **Kết thúc video:** Bấm `Next` chuyển ngay sang **Slide 14** (Kết luận).

## Slide 14 — Kết luận và hướng phát triển (8:13–8:58 · 45 giây)

Tóm lại, nhóm đã làm trọn vẹn từ dữ liệu, giả lập thời tiết, train AI, nén TinyML đến chạy ổn định 30 phút và đạt 27/27 trên ESP32-S3-CAM; hai tối ưu bổ sung cũng mở ra tiềm năng 5,6 FPS với ESP-NN 1.6.0 và 19,9 FPS trong 182 KB SRAM với Student KD.

Nhóm cũng thẳng thắn nhìn nhận 3 hạn chế: rò rỉ cảnh làm tập đầy đủ cao hơn thực tế 7 đến 14 điểm % Macro-F1; hiện mới phân loại vùng ROI cố định (thử clip đường phố 1× mới được 0/13); và chưa đo trực tiếp dòng mA. Sắp tới nhóm sẽ dựng Dataset v4 gom cụm cảnh sạch từ đầu, thêm 2 lớp thiếu, ghép bước tự tìm vùng biển với QAT và làm vỏ chống nước IP65.

## Slide 15 — Kết thúc / Hỏi & Đáp (8:58–9:13 · 15 giây)

Phần trình bày và demo của Nhóm 007 đến đây là hết. Em cảm ơn thầy Phan Đình Duy và các bạn đã lắng nghe. Danh sách 10 tài liệu tham khảo chuẩn IEEE nhóm để trong báo cáo; cả 5 thành viên cùng Slide phụ lục 16–20 và bo mạch thật đều đã sẵn sàng, mong nhận được câu hỏi từ thầy ạ.

---

## Slide 16–20 — Phụ lục Q&A (chỉ mở khi Hội đồng hỏi, không trình bày trong 10 phút)

- **Slide 16 (`16` + `Enter`):** Danh sách 10 lớp QCVN 41:2019/BGTVT và bảng phân công Nhóm 007 (tỷ lệ đóng góp chia đều `20%`/thành viên, khớp Bảng 1.2 Mục 1.5 Báo cáo).
- **Slide 17 (`17` + `Enter`):** Kết quả kiểm tra mô hình ROI INT8 chính trên tập dữ liệu kiểm tra độc lập bên ngoài Roboflow (`278` ảnh gốc / `352` crop, `3/10` lớp: đúng `82,3%` trên biển, báo nhầm `10,5%` nền chủ yếu do biển `P.124b` ngoài danh mục `22/29` lần).
- **Slide 18 (`18` + `Enter`):** Confusion matrix FP32 vs Full INT8 trên `602` crop test (`roi_int8_evidence.py`) giải thích phần suy giảm tập trung ở `W.245` (`44/51 → 26/51`) và lỗi `50 → 40` có sẵn từ FP32 (`31/43`).
- **Slide 19 (`19` + `Enter`):** Phân rã kích thước file INT8 `1.038.768 B` (`0,99 MB`): trọng số int8 + bias int32 nhỏ `3,85×` so với FP32, phần tăng thêm chủ yếu là tham số lượng tử per-channel (`218 KB` cho `18.632` kênh); file `.h` `6,49 MB` chỉ là mảng C dạng chữ.
- **Slide 20 (`20` + `Enter`):** So sánh 3 họ mô hình baseline Đợt 1 (`MobileNetV2-SSD 160` vs `YOLOv8n 160` vs `YOLOv5u-nano 160 & 320ft` — Hình 4.2) và độ bền `YOLOv8n VR-TSD 640` qua 4 kịch bản thời tiết tổng hợp (Chuẩn `73,7%` → Ban đêm `57,1%` → Mưa `45,7%` → Che khuất `43,5%` → Mờ chuyển động `36,5%` — Hình 4.4).

## Lưu ý phối hợp Q&A khi 1 người thuyết trình chính

- **Nếu giảng viên hỏi vì sao chỉ 1 người trình bày:** Trả lời ngắn gọn, lịch sự: *"Do tổng thời lượng thuyết trình và demo chỉ có 10 phút nên nhóm thống nhất cử 1 đại diện nói xuyên suốt để giữ đúng nhịp, tránh trễ chuyển mic; cả 5 thành viên đều có mặt đầy đủ để trả lời Q&A theo đúng mảng phụ trách ạ."*
- **Phân công trả lời Q&A theo mảng:**
  - **Trần Hoàng Hôn:** Kiến trúc tổng thể, sơ đồ nối dây/HMI, luật chống báo nhầm (`3 khung` + `cooldown`), tiến độ & phân công (`Slide 16`).
  - **Nguyễn Duy Khang:** Dataset v3, 10 lớp QCVN, rò rỉ cảnh (`SIFT/FLANN`), tập ngoài Roboflow (`Slide 17`), tăng cường 4 thời tiết `Albumentations`.
  - **Phạm Thành Trung:** 5 công thức AI (`Precision`, `Recall`, `F1`, `IoU`, `mAP`), kết quả ROI vs YOLO, 3 baseline Đợt 1 & 4 thời tiết (`Slide 20`).
  - **Hoàng Cao Sơn:** PTQ Full INT8, `150` ảnh calibration, `W.245` / QAT (`Slide 18`), phân rã `0,99 MB` (`Slide 19`), Pruning & Student KD.
  - **Vũ Văn Duy:** Phần cứng ESP32-S3, firmware PlatformIO/ESP-IDF 2 lõi, đo Latency/PSRAM/soak test 30 phút, ước tính dòng `mA` & demo kiểm chứng bo thật.

## Tài liệu liên kết cho buổi diễn tập & bảo vệ

- [Bộ slide bản chốt (20 trang)](./Slide%20B%C3%A1o%20c%C3%A1o%20%C4%90%E1%BB%93%20%C3%A1n%20CE340%20Nh%C3%B3m%20007.pptx) và [Báo cáo Đồ án CE340 Nhóm 007](./B%C3%A1o%20c%C3%A1o%20%C4%90%E1%BB%93%20%C3%A1n%20CE340%20Nh%C3%B3m%20007.docx).
- [Video Demo chính thức (`Demo_CE340_Nhom007.mp4`, 2 phút 18 giây)](../N%E1%BB%99p%20%C4%91%E1%BB%93%20%C3%A1n%20cu%E1%BB%91i%20k%E1%BB%B3/03%20S%E1%BA%A3n%20ph%E1%BA%A9m/03%20Video%20demo/Demo_CE340_Nhom007.mp4).
- [Hướng dẫn diễn tập bấm giờ tổng 10 phút, checklist 5 giây & Q&A 5 vai trò (Bước 7)](./huong_dan_dien_tap_va_van_dap_buoc7.md).
- [Hướng dẫn đo dòng điện mA & vấn đáp năng lượng (Bước 6)](../05_firmware_esp32s3/huong_dan_do_dong_va_van_dap_buoc6.md).
- [Kịch bản demo và câu hỏi bảo vệ tổng hợp](./kich_ban_demo_va_thuyet_trinh.md).
