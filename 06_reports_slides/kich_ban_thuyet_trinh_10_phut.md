# Kịch bản thuyết trình & Demo đồ án CE340 — Tổng 10 phút (Bản 1 người trình bày xuyên suốt)

**Nhóm 007 — cập nhật 23/12/2026 (đã rà soát logic, đồng bộ PR #47–#48 và bảng truy vết số liệu `[H11]`).**

- **Lịch bảo vệ:** **18:45, Thứ Tư 23/12/2026** (11 nhóm; **Nhóm 007 xếp thứ 8/11**, sau Nhóm 12-2 và trước Nhóm B-Side).
- **Hình thức trình bày:** **1 đại diện (Trần Hoàng Hôn) thuyết trình xuyên suốt Slide 1–15 và điều khiển + thuyết minh Video Demo** nhằm loại bỏ độ trễ chuyển mic giữa 5 người và kiểm soát chắc nhịp thời gian trong **10 phút**. **Cả 5/5 thành viên có mặt đầy đủ để trả lời phần Hỏi & Đáp (Q&A)** theo đúng mảng phụ trách (bo mạch thật của Duy cắm sẵn để kiểm chứng). **Khi thầy yêu cầu người phụ trách phần nào trình bày hoặc giải thích trực tiếp, thành viên đó sẽ tiếp quản ngay theo bảng dự phòng ở cuối kịch bản.**
- **Quy định thời lượng CỨNG:** **Tổng cộng tối đa 10 phút (`600 giây`) BAO GỒM CẢ TRÌNH BÀY SLIDE VÀ VIDEO DEMO** (mục tiêu về đích **≤ `9:30`**).
- **Phân bổ mục tiêu (Solo):** Thuyết trình **Slide 1–12 & 14–15** trong **`6:15` (`375 giây` — `1.137` từ viết, tương đương `~1.315` âm tiết khi đọc bung toàn bộ con số, tốc độ thực tế `~210` âm tiết/phút; tốc độ bấm giờ diễn tập thật: `______` âm tiết/phút)** + phát **Video Demo nhúng sẵn trên Slide 13** (`Demo_CE340_Nhom007.mp4`, dài **`2:18` = `138 giây`**, không cần `Alt+Tab`) = **Tổng `8:33` (`513 giây`)**, dư **`57 giây`** so với mốc an toàn `9:30` và **`1 phút 27 giây`** so với trần cứng `10:00`.
- **Slide 16–20** là 5 slide phụ lục Q&A (10 lớp QCVN & phân công `20%`/TV, dữ liệu ngoài Roboflow, confusion matrix FP32/INT8, phân rã kích thước `0,99 MB`, so sánh 3 baseline & 4 thời tiết) — chỉ mở khi Hội đồng hỏi, không trình bày trong 10 phút.

> **3 mốc canh đồng hồ sống còn (đặt điện thoại bấm giờ trước mặt):**
>
> 1. **Hết Slide 6 (`~2:00`):** Nếu đã quá `2:20` → rút lời Slide 7–8 trước.
> 2. **Bắt đầu Slide 13 Video Demo (`~5:25`, trần cứng `6:35`):** Vì sau đó còn `2:18` video + `0:50` Slide 14–15 = `3:08`, bắt buộc bấm Play **trước mốc `6:35`**. **Tuyệt đối không phát video `1,2×`** (để không lệch mốc thuyết minh và không át tiếng còi); nếu thấy trễ từ Slide 9–11 thì lược gọn đoạn *"Hai:"* của Slide 12 (chỉ nêu con số `19,9 FPS`, `24/27` và lý do giữ bản `30 phút`) trước khi bấm video.
> 3. **Hết Video Demo (`~7:43`, trần cứng `8:55`):** Bấm `Next` ngay sang Slide 14, chốt gọn Slide 14–15 trong `50 giây` để về đích trước `9:30` (tuyệt đối `< 9:50`).
>
> *(Lưu ý ở Slide 13 Video Demo `2:18`: chỉ nói 3 câu thuyết minh ngắn đúng mốc, **tuyệt đối không nói đè lên tiếng còi Buzzer**.)*

| Phần / Slide | Nội dung chính                           | Phụ trách nội dung / Q&A                                                 |        Thời gian        | Mốc kết thúc | Ghi chú thao tác (Hôn nói chính)                                                                           |
| :-----------: | :----------------------------------------- | :-------------------------------------------------------------------------- | :-----------------------: | :-------------: | :-------------------------------------------------------------------------------------------------------------- |
|       1       | Giới thiệu                               | **Hôn**                                                              |         15 giây         |      0:15      | Mở bài tự tin, giới thiệu đại diện Nhóm 007                                                            |
|       2       | Mục lục *(lướt nhanh)*               | **Hôn**                                                              |         10 giây         |      0:25      | Nêu đủ 5 phần (gồm nghiên cứu liên quan & dữ liệu)                                                    |
|       3       | Bài toán và mục tiêu                  | **Hôn** *(Duy: BOM, Khang: 12→10 lớp)*                           |         25 giây         |      0:50      | `< 500 nghìn`, `10 biển + 1 nền`, `MobileNetV2 128×128`, 4 KPI                                        |
|       4       | Nghiên cứu liên quan                    | **Hôn** *(Duy: chi phí)*                                          |         20 giây         |      1:10      | Nhấn khoảng cách chi phí (`~450 nghìn` vs vài triệu)                                                   |
|       5       | Lượng tử hóa INT8 và cắt tỉa        | **Sơn**                                                              |         30 giây         |      1:40      | Giải thích `~4×` trọng số vs `64%` cả tệp (tham số theo kênh); cắt tỉa SSD                       |
|       6       | Kiến trúc tổng thể (2 nhánh)          | **Hôn** *(Trung: YOLO/recall, Duy: bo)*                            |         20 giây         |      2:00      | **Mốc kiểm tra 1** — nói thẳng bộ tự tìm biển chưa dùng ngoài đường                        |
|       7       | Phần cứng & sơ đồ nối dây           | **Hôn** *(Duy: lắp mạch, tụ 470 µF)*                           |         15 giây         |      2:15      | Chỉ điểm danh linh kiện chính và chỉ sơ đồ bên phải                                                 |
|       8       | Phần mềm 2 lõi và thời tiết          | **Duy** *(Hôn: 2 task/lọc 3→2, Khang & Trung: thời tiết)*      |         30 giây         |      2:45      | 2 lõi, thực tế dùng `2 khung` (`< 4 FPS`), mAP thời tiết `73,7% → 36–57%`                         |
|       9       | Dữ liệu v3 và rò rỉ cảnh             | **Khang**                                                             |         25 giây         |      3:10      | `3.275` ảnh, `10 biển + 1 nền`, phát hiện rò rỉ cảnh & tách tập sạch                             |
|      10      | Kết quả mô hình AI                     | **Trung** *(Khang: tập sạch 7 lớp)*                              |         35 giây         |      3:45      | `77,74%` (11 lớp) vs `68,09%` (7 lớp, khác bộ lớp); YOLO `73,69%`                                    |
|      11      | Nén TinyML & đo trên bo                 | **Sơn** *(nén)* · **Duy** *(đo bo)*                     |         50 giây         |      4:35      | `0,99 MB` (`−64%`), `283,7 ms` (`16,7×`), `3,3 FPS`, bền `30p`, 4 KPI chưa đạt                |
|      12      | Tối ưu bổ sung trên bo                 | **Duy** *(ESP-NN 1.6.0, đo bo)* · **Sơn** *(Student KD)* |         50 giây         |      5:25      | **Mốc kiểm tra 2** (`5,6 FPS` `172 ms` `15p`; `19,9 FPS` `24/27` `10p`; lý do giữ `S8`) |
| **13** | **Video Demo ESP32-S3-CAM**          | **Duy** *(bo thật, video)* · **Hôn** *(thuyết minh)*    | **2:18 (`138s`)** | **7:43** | **Mốc kiểm tra 3** — Bấm Play trực tiếp; nói 3 câu ngắn, tránh đè tiếng còi                 |
|      14      | Kết luận & hướng phát triển          | **Hôn** *(Khang, Trung, Duy xác nhận hạn chế)*                 |         40 giây         |      8:23      | Chốt kết quả, 3 hạn chế (`recall 6,69%`, `0/13` clip thật, `mA`) & hướng tới                     |
|      15      | Kết thúc (Hỏi & Đáp)                  | **Hôn** + Cả 5 thành viên                                         |         10 giây         | **8:33** | Cảm ơn gọn, mời Hội đồng đặt câu hỏi                                                                 |
|    16–20    | Phụ lục Q&A (`16`..`20` + `Enter`) | Theo từng mảng chuyên môn                                               |          0 giây          | Khi thầy hỏi | Chỉ mở khi Hội đồng đặt câu hỏi                                                                        |

---

> **Quy ước cách đọc:** Chỉ giữ phiên âm `(/.../)` ở lần xuất hiện đầu của vài từ viết tắt dễ vấp; phần lớn số liệu chi tiết đã có trên bảng của slide nên lời thoại chỉ đọc các con số chính cho rõ và khớp logic.

## Slide 1 — Giới thiệu (0:00–0:15 · 15 giây)

Dạ em chào thầy Phan Đình Duy và các bạn. Em là Trần Hoàng Hôn, đại diện Nhóm 007. Hôm nay em xin trình bày đồ án: "Hệ thống nhận diện biển báo giao thông đường bộ Việt Nam cho xe máy trong điều kiện thời tiết phức tạp dựa trên Edge AI (/ét-giơ ây-ai/) và TinyML (/tai-ni em-eo/)".

## Slide 2 — Mục lục (0:15–0:25 · 10 giây)

Bài trình bày gồm 5 phần: bài toán và nghiên cứu liên quan, kỹ thuật nén mô hình, thiết kế hệ thống, dữ liệu và kết quả kèm video thực tế, cuối cùng là kết luận.

## Slide 3 — Bài toán và mục tiêu (0:25–0:50 · 25 giây)

Ở Việt Nam xe máy chiếm đa số lưu lượng, nhưng mưa, thiếu sáng hay che khuất dễ làm sót biển báo. Bộ cho ô tô tốn vài triệu nên nhóm làm bộ độc lập dưới 500 nghìn: chốt 10 loại biển và 1 lớp nền, trên bo chạy MobileNetV2 (/mô-bai-nét vê hai/) phân loại vùng cắt 128×128. Bốn mục tiêu là giảm dung lượng từ 70%, dưới 150 mili-giây, từ 5 khung hình mỗi giây và giảm tối đa 3 điểm chính xác.

## Slide 4 — Nghiên cứu liên quan (0:50–1:10 · 20 giây)

Các nghiên cứu trước đạt kết quả rất cao nhưng chạy trên phần cứng đắt tiền như FPGA (/ép-pi-gi-ây/), GPU (/gi-pi-iu/) hay Jetson (/giét-sơn/), tốn vài triệu đồng. Bộ của nhóm trên ESP32-S3 (/i-ét-pi ba hai ét ba/) chỉ dưới 500 nghìn. Do khác dữ liệu, bài toán và phần cứng nên bảng này chỉ so sánh về chi phí ạ.

## Slide 5 — Lượng tử hóa INT8 và cắt tỉa (1:10–1:40 · 30 giây)

Để chạy trên vi điều khiển, nhóm dùng lượng tử hóa INT8 (/in tám/), đổi cả trọng số lẫn giá trị kích hoạt sang số nguyên 8-bit, hiệu chuẩn bằng 150 ảnh huấn luyện. Trọng số nhẹ gần 4 lần, nhưng cả tệp mô hình chỉ giảm khoảng 64% vì phải lưu thêm tham số lượng tử theo từng kênh — nên chưa chạm mức 70%. Nhờ ESP-NN (/i-ét-pi en-en/), phép tính 8-bit cũng chạy nhanh hơn.

Cắt tỉa thì nhóm mới thử trên mô hình phát hiện SSD (/ét-ét-đi/) ở giai đoạn đầu, chưa huấn luyện lại nên không dùng.

## Slide 6 — Kiến trúc tổng thể (1:40–2:00 · 20 giây)

Về kiến trúc, nhóm tách rõ 2 nhánh: nhánh đối chứng chạy YOLO (/iô-lô/) trên máy tính để tự tìm biển trên toàn khung hình, còn nhánh chính trên ESP32-S3 chỉ phân loại một vùng cắt sẵn cố định. Hai bài toán khác nhau nên không so trực tiếp. Nhóm cũng nói thẳng: hiện mới chạy trên bàn có kiểm soát, bộ tự tìm biển chưa dùng được ngoài đường.

## Slide 7 — Thiết kế phần cứng & sơ đồ nối dây (2:00–2:15 · 15 giây)

Về phần cứng, mạch gồm bo ESP32-S3 gắn camera, màn hình OLED hiện biểu tượng biển, đèn đỏ, còi qua transistor đệm, nút tắt tiếng và tụ lọc 470 micro-Fara chống sụt áp; sơ đồ nối dây nằm bên phải slide.

## Slide 8 — Phần mềm 2 lõi và thời tiết (2:15–2:45 · 30 giây)

Về phần mềm, nhóm chia 2 lõi chạy song song: một lõi chụp ảnh và nhận diện, lõi kia lo màn hình, đèn, còi và nút bấm. Để tránh báo nhầm, hệ thống lọc nhiều khung liên tiếp — mặc định 3 khung, nhưng bo chạy dưới 4 khung hình mỗi giây nên thực tế đang dùng 2 khung — kèm kiểm tra camera bị che hoặc quá tối. Nhóm cũng tạo 4 kịch bản thời tiết giả lập là mưa, mờ rung, che khuất và ban đêm để thử nhánh YOLO: mAP (/em-ây-pi/) giảm từ 73,7% xuống khoảng 36–57%. Nhánh trên bo chưa thử thời tiết thật.

## Slide 9 — Dữ liệu v3 và phát hiện rò rỉ cảnh (2:45–3:10 · 25 giây)

Bộ dữ liệu của nhóm gồm 3.275 ảnh cho 10 loại biển Việt Nam, cộng lớp nền là 11 lớp khi phân loại vùng. Khi đối sánh đặc trưng và rà bằng mắt, nhóm thấy không trùng ảnh y hệt nhưng vẫn có ảnh cùng đoạn đường nằm ở cả tập huấn luyện và kiểm tra, gây rò rỉ cảnh. Nhóm đã tách riêng tập con sạch không trùng cảnh để ước lượng mức lạc quan này.

## Slide 10 — Kết quả mô hình AI (3:10–3:45 · 35 giây)

Trên bảng là kết quả đánh giá trên máy tính. Với mô hình phân loại cho bo, bản INT8 đạt Top-1 77,74% trên tập kiểm tra đủ 11 lớp. Trên tập sạch 7 lớp không trùng cảnh còn 68,09%; hai tập khác bộ lớp nên đây chỉ là chỉ báo rằng rò rỉ cảnh làm số liệu lạc quan, không phải mức giảm chính xác.

Ở nhánh đối chứng trên máy tính, YOLO đạt mAP@0.5 (/em-ây-pi tại không phẩy năm/) là 73,69% trên tập kiểm tra; kết quả này chỉ dùng tham khảo khả năng phát hiện toàn khung, không chạy trên vi điều khiển ạ.

*(Ghi chú Q&A — chỉ đọc khi thầy hỏi: Nếu đối chiếu trên **cùng 7 lớp có mặt ở tập sạch**, Macro-F1 giảm từ `78,03% → 70,55%` ở FP32 (`−7,48 pp`) và từ `73,51% → 66,32%` ở INT8 (`−7,19 pp`). Macro-Precision / Macro-Recall ROI: Val 11 lớp FP32 `88,14% / 87,26%` → INT8 `85,37% / 83,74%`; Test 11 lớp FP32 `84,44% / 77,05%` → INT8 `81,56% / 72,47%`; Test sạch 7 lớp FP32 `92,41% / 64,01%` → INT8 `77,08% / 61,10%` — lưu ý 7 lớp sạch và 11 lớp đầy đủ khác bộ lớp nên không trừ trực tiếp Macro-Recall 7 lớp cho 11 lớp.)*

## Slide 11 — Nén TinyML & đo trên bo ESP32-S3 (3:45–4:35 · 50 giây)

So với bản gốc, INT8 giảm dung lượng gần 64%, từ 2,75 xuống 0,99 MB. Top-1 tập thẩm định giảm 1,96 điểm — đạt; tập kiểm tra đủ giảm 4,15 điểm — chưa đạt, chủ yếu do biển "đi chậm" bị đoán thành nền.

Trên ESP32-S3, suy luận mất 283,7 mili-giây, nhanh gấp 16,7 lần bản FP32 (/ép-pi ba hai/) nhờ ESP-NN, cả chu trình khoảng 3,3 khung hình mỗi giây, chạy bền 30 phút. Vì vậy 4 chỉ tiêu — nén 70%, sụt tối đa 3 điểm, dưới 150 mili-giây, từ 5 khung hình mỗi giây — đều chưa đạt; dòng điện chưa đo vì thiếu đồng hồ.

## Slide 12 — Tối ưu bổ sung trên bo (4:35–5:25 · 50 giây)

Nhóm thử thêm 2 cách tăng tốc trên bo. Một: nâng ESP-NN lên bản 1.6.0, đầu ra khớp từng bit, firmware đầy đủ tăng từ 3,2 lên 5,6 khung hình mỗi giây; độ trễ còn 172 mili-giây, vẫn chưa dưới 150, và mới chạy bền 15 phút. Hai: mô hình nhỏ 64×64 chưng cất tri thức đạt 19,9 khung hình mỗi giây, gọn trong SRAM (/ét-ram/) và chính xác offline cao hơn, nhưng trên playlist 3 vòng ở bàn thử chỉ 24 trên 27 — sót biển "đi chậm", báo nhầm biển 80 — và mới bền 10 phút.

Vì chưa đủ kiểm chứng 30 phút, bản trình diễn giữ cấu hình đã khóa đạt 27 trên 27, cùng mô hình đã chạy liên tục 30 phút trên firmware đo. Hai hướng này là kết quả tối ưu bổ sung. Mời thầy và các bạn xem video.

## Slide 13 — Demo thực tế trên ESP32-S3-CAM (5:25–7:43 · 2 phút 18 giây)

- **Thao tác mượt (không cần `Alt+Tab`):** Chuyển sang **Slide 13** và bấm trực tiếp vào khung video `Demo_CE340_Nhom007.mp4` đã nhúng sẵn (nhớ bật **`Include computer sound / Share audio`** khi chia sẻ màn hình; vẫn mở sẵn file rời trên Media Player làm dự phòng).
- **Thuyết minh chỉ 3 câu ngắn đúng mốc (tuyệt đối không nói đè lên tiếng còi):**
  - *0:00–0:25:* *"Đây là bộ mạch thật nhóm lắp trên bàn thử ạ, gồm bo ESP32-S3 gắn camera, màn hình nhỏ, đèn đỏ, còi báo và nút tắt tiếng."*
  - *0:25–1:40:* *"Khi đưa từng biển vào khung ROI, màn hình đổi đúng biểu tượng biển báo, đèn sáng và còi kêu theo luật lọc khung liên tiếp ở tầm 3,2 đến 3,3 khung hình mỗi giây; bấm nút tắt tiếng thì còi im nhưng màn hình và đèn vẫn cảnh báo bình thường."*
  - *1:40–2:18:* *"Cuối video nhóm quay rõ cả mấy trường hợp máy nhầm biển tốc độ để minh bạch hạn chế, và thử lấy tay che ống kính thì sau khoảng 2 giây màn hình báo camera bị che ạ."*
- **Kết thúc video:** Bấm `Next` chuyển ngay sang **Slide 14** (Kết luận).

## Slide 14 — Kết luận và hướng phát triển (7:43–8:23 · 40 giây)

Qua đồ án này, nhóm đã hoàn thiện từ dữ liệu, nén mô hình đến chạy ổn định 30 phút trên bo ESP32-S3 giá rẻ; hai tối ưu bổ sung cho thấy chip này có thể lên 5,6 và gần 20 khung hình mỗi giây, nhưng chưa đưa vào bản chính.

Nhóm nhìn nhận thẳng 3 hạn chế: dữ liệu còn rò rỉ cảnh; hệ thống mới phân loại vùng cắt sẵn, bộ tự tìm biển mới đạt recall (/ri-côn/) 6,69% và chưa nhận được biển nào (0 trên 13) trên clip đường phố tốc độ thật; và chưa đo dòng điện. Hướng tới nhóm sẽ dựng bộ dữ liệu sạch theo cụm cảnh, thêm 2 lớp thiếu, ghép bước tự tìm biển kèm huấn luyện mô phỏng lượng tử và làm vỏ chống nước.

## Slide 15 — Kết thúc / Hỏi & Đáp (8:23–8:33 · 10 giây)

Phần trình bày của Nhóm 007 đến đây là hết. Em cảm ơn thầy Phan Đình Duy và các bạn đã lắng nghe; cả 5 thành viên sẵn sàng nhận câu hỏi ạ.

---

## Slide 16–20 — Phụ lục Q&A (chỉ mở khi Hội đồng hỏi, không trình bày trong 10 phút)

- **Slide 16 (`16` + `Enter` — Phụ trách: Hôn, Khang phối hợp 10 lớp):** Danh sách 10 lớp QCVN 41:2019/BGTVT và bảng phân công Nhóm 007 (tỷ lệ đóng góp chia đều `20%`/thành viên, khớp Bảng 1.2 Mục 1.5 Báo cáo).
- **Slide 17 (`17` + `Enter` — Phụ trách: Khang, Trung phối hợp chấm):** Kết quả kiểm tra mô hình ROI INT8 chính trên tập dữ liệu kiểm tra độc lập bên ngoài Roboflow (`278` ảnh gốc / `352` crop, `3/10` lớp: đúng `82,3%` trên biển, báo nhầm `10,5%` nền chủ yếu do biển `P.124b` ngoài danh mục `22/29` lần).
- **Slide 18 (`18` + `Enter` — Phụ trách: Sơn, Khang phối hợp phân tích chuỗi, Trung phối hợp CSV):** Confusion matrix FP32 vs Full INT8 trên `602` crop test (`roi_int8_evidence.py`): mất nhiều nhất ở `W.245` (`44/51 → 26/51`; `16/18` ảnh mất thêm có độ tin cậy FP32 `≥ 0,80` và cả `18` ảnh thuộc 2 đoạn quay liên tiếp `0531–0534`, `0961–0988`); lỗi `50 → 40` có sẵn từ FP32 (`31/43`) và INT8 làm nặng thêm (`37/43`, số đúng giảm từ `10` xuống `4`).
- **Slide 19 (`19` + `Enter` — Phụ trách: Sơn):** Phân rã kích thước file INT8 `1.038.768 B` (`0,99 MB` hệ nhị phân `1024²`): trọng số int8 (`683.216 B`) + bias int32 (`37.140 B`) = `720.356 B` (`0,69 MB`), nhỏ **`3,85×`** tính theo byte so với FP32 tương đương `2.770.004 B` (`2,64 MB` hệ nhị phân; Báo cáo ghi hệ thập phân `10⁶` là `0,72 MB` vs `2,77 MB`). Phần tăng thêm chủ yếu là tham số lượng tử per-channel (`223.584 B` = `218 KB` cho `18.632` kênh); file `.h` `6,19 MB` hệ nhị phân (`6.493.105 B` = `6,49 MB` hệ 10) chỉ là mảng C dạng chữ, nạp vào Flash vẫn đúng `1.038.768 B`.
- **Slide 20 (`20` + `Enter` — Phụ trách: Trung, Khang phối hợp tập weather):** So sánh 3 họ mô hình baseline Đợt 1 (`MobileNetV2-SSD 160` vs `YOLOv8n 160` vs `YOLOv5u-nano 160 & 320ft` — Hình 4.2) và độ bền `YOLOv8n VR-TSD 640` qua 4 kịch bản thời tiết tổng hợp (Chuẩn `73,7%` → Ban đêm `57,1%` → Mưa `45,7%` → Che khuất `43,5%` → Mờ chuyển động `36,5%` — Hình 4.4).

## Lưu ý phối hợp người thay thế dự phòng & câu trả lời Q&A trọng tâm

- **Nếu giảng viên hỏi vì sao chỉ 1 người trình bày:** *"Do tổng thời lượng thuyết trình và trình diễn chỉ có 10 phút nên nhóm thống nhất cử 1 đại diện nói xuyên suốt để giữ đúng nhịp, tránh trễ chuyển mic; cả 5 thành viên đều có mặt đầy đủ để trả lời câu hỏi, và khi thầy yêu cầu người phụ trách phần nào trình bày thì bạn đó sẽ tiếp quản ngay ạ."*
- **Quy tắc tiếp quản dự phòng khi thầy yêu cầu đổi người trên sân khấu:**
  - **Chỉ kích hoạt khi thầy yêu cầu rõ** người phụ trách trình bày/giải thích (Hôn vẫn giữ chuột/bàn phím; không đổi người giữa lúc phát video, chỉ Duy bổ sung ngắn không đè tiếng còi).
  - **Câu chuyển ≤ 4 giây:** Hôn: *"Dạ, xin mời bạn [Sơn/Duy/Khang/Trung] trình bày phần này ạ."* → Thành viên nói gọn trong thời lượng của slide đó → *"Em xin trả lại bạn Hôn."* (Dự phòng `57 giây` trước mốc `9:30` đủ cho `~8` lần chuyển; nếu chuyển nhiều hơn thì rút lời Slide 7–8.)
  - **Bảng tiếp quản theo slide:** Slide 4 (*Duy bổ sung chi phí `380–480k`*); Slide 5 (*Sơn*); Slide 6 (*Trung bổ sung YOLO & recall `6,69%`*); Slide 7 (*Duy bổ sung lắp mạch, tụ `470 µF`, né `GPIO33–37`*); Slide 8 (*Duy 2 lõi/lọc khung; Khang & Trung thời tiết*); Slide 9 (*Khang*); Slide 10 (*Trung; Khang bổ sung rò rỉ cảnh*); Slide 11 (*Sơn đoạn nén, Duy đoạn đo bo*); Slide 12 (*Duy ESP-NN/đo bo, Sơn bổ sung Student KD*); Slide 13 (*Duy bo thật/video*); Slide 14 (*Khang, Trung, Duy xác nhận từng hạn chế*).
- **Các câu Q&A dễ bị xoáy sâu cần thống nhất sẵn số liệu:**
  - **Vì sao `3,3 FPS` (Slide 11) khác `3,2 FPS` (Slide 12 & Video)?** *(Duy/Hôn)*: Cùng một mô hình `S8` INT8 và `ESP-NN 1.5.0`, nhưng `3,3 FPS` (`301,7 ms`) là đo benchmark `mock_inference_test` (Pipeline B), còn `3,2 FPS` (`295,4 ms` xử lý + chu trình camera/HMI) là đo trên firmware cảnh báo đầy đủ `traffic_sign_alert` (`-O2`).
  - **Vì sao không dùng `ESP-NN 1.6.0` cho bản demo chính?** *(Hôn/Duy)*: Tuy đầu ra khớp từng bit `13/13` khung và tăng lên `5,59 FPS`, nhưng thời gian xử lý `172,2 ms` vẫn chưa dưới ngưỡng `150 ms`, mới kiểm chứng chạy bền `15 phút` trên firmware cảnh báo và kéo theo nâng `esp-tflite-micro` / `esp32-camera`, trong khi repo đã khóa `dependencies.lock` ở `ESP-NN 1.5.0` (đạt `27/27` playlist bàn thử, cùng mô hình `S8` đã chạy liên tục `30 phút` trên firmware đo `mock_inference_test`).
  - **Vì sao không chọn `Student KD 64×64` (`19,9 FPS`) cho bản demo chính?** *(Sơn/Duy)*: Offline và kiểm thử tĩnh rất tốt (test sạch `88,5%`, dừng hình ngoài phố `10/13`, bàn test 63 mẫu ở `20 cm` đạt `43/63` so với `39,5/63` của bản `S8`), nhưng trên playlist trình diễn lặp 3 vòng ở `20 cm` chỉ đạt `24/27` (sót biển đi chậm `W.245` cả `3/3` vòng, báo nhầm biển `80` ở nền `3/3` vòng) và mới soak `10 phút`, nên bản trình diễn giữ cấu hình `S8` đã khóa (`27/27` playlist, cùng mô hình đã chạy liên tục `30 phút` trên firmware đo `mock_inference_test`). Nhóm cũng nói minh bạch: `27/27` của bản `S8` là playlist 9 biển × 3 vòng bàn thử của nhóm để kiểm tra độ lặp lại khi demo, không phải độ chính xác tổng quát.
  - **Vì sao đề cương 12 lớp chốt còn 10 lớp?** *(Khang)*: Trong 2 nguồn dữ liệu Việt Nam thu thập được, `R.301a` (hướng đi thẳng) có `0` mẫu phù hợp và `W.209` (giao nhau có đèn tín hiệu) chỉ có `18` khung bao từ đúng 1 cảnh duy nhất nên không tạo được tập val/test độc lập; nhóm loại trung thực sang mẫu âm của lớp nền và đưa vào hướng phát triển.
- **Phân công trả lời Q&A theo 5 thành viên:**
  - **Trần Hoàng Hôn:** Kiến trúc tổng thể 2 nhánh (Issue #11), sơ đồ nối dây & driver HMI (`Slide 6, 7`), khung 2 task & luật chống báo nhầm (`alert_policy.h`: mặc định `3 khung`, tự hạ còn `2` khi dưới `4 FPS` + `cooldown`), tiến độ & phân công (`Slide 16`), lý do giữ cấu hình demo.
  - **Nguyễn Duy Khang:** Dataset v3 (`3.275` ảnh), lý do `12 → 10` lớp, rò rỉ cảnh (`SIFT/FLANN`) & tập sạch 7 lớp (`Slide 9`), tập ngoài Roboflow (`Slide 17`), phân tích lỗi theo chuỗi (`Slide 18`), kịch bản 4 thời tiết `Albumentations` (`Slide 8, 20`).
  - **Phạm Thành Trung:** 5 công thức AI (`Precision`, `Recall`, `F1`, `IoU`, `mAP`), kết quả ROI vs YOLO & lưu ý khác bộ lớp `11` vs `7` (`Slide 10`), recall bộ đề xuất vùng `6,69%` & `0/13` clip thật (`Slide 6, 14`), 3 baseline Đợt 1 & mAP 4 thời tiết (`Slide 8, 20`).
  - **Hoàng Cao Sơn:** PTQ Full INT8, `150` ảnh hiệu chuẩn, giải thích `~4×` trọng số vs `−63,9%` cả tệp (`218 KB` tham số per-channel, `Slide 5, 11, 19`), lỗi `W.245` (`16/18` ảnh conf FP32 `≥ 0,80`) & `50 → 40` (`Slide 18`), cắt tỉa SSD & chưng cất `Student KD 64×64` (`Slide 12`).
  - **Vũ Văn Duy:** Phần cứng ESP32-S3, BOM `380–480k`, tụ `470 µF`, né `GPIO33–37` (`Slide 3, 4, 7`), firmware 2 lõi (`Slide 8`), đo `283,7 ms` (`16,7×`), `3,2–3,3 FPS`, soak `30 phút` trên firmware đo `mock_inference_test` & ước tính dòng `mA` (`Slide 11`), đo `ESP-NN 1.6.0` (`172,2 ms`, `5,6 FPS`, soak `15p`) & `Student KD` trên bo (`Slide 12`), vận hành bo thật & video (`Slide 13`).

## Tài liệu liên kết cho buổi diễn tập & bảo vệ

- [Bộ slide bản chốt (20 trang)](<./Slide%20B%C3%A1o%20c%C3%A1o%20%C4%90%E1%BB%93%20%C3%A1n%20CE340%20Nh%C3%B3m%20007.pptx>) và [Báo cáo Đồ án CE340 Nhóm 007](<./B%C3%A1o%20c%C3%A1o%20%C4%90%E1%BB%93%20%C3%A1n%20CE340%20Nh%C3%B3m%20007.docx>).
- [Video Demo chính thức (`Demo_CE340_Nhom007.mp4`, 2 phút 18 giây)](<../N%E1%BB%99p%20%C4%91%E1%BB%93%20%C3%A1n%20cu%E1%BB%91i%20k%E1%BB%B3/03%20S%E1%BA%A3n%20ph%E1%BA%A9m/03%20Video%20demo/Demo_CE340_Nhom007.mp4>).
- [Hướng dẫn diễn tập bấm giờ tổng 10 phút, checklist 5 giây &amp; Q&amp;A 5 vai trò (Bước 7)](./huong_dan_dien_tap_va_van_dap_buoc7.md).
- [Hướng dẫn đo dòng điện mA &amp; vấn đáp năng lượng (Bước 6)](../05_firmware_esp32s3/huong_dan_do_dong_va_van_dap_buoc6.md).
- [Kịch bản demo và câu hỏi bảo vệ tổng hợp](./kich_ban_demo_va_thuyet_trinh.md).
