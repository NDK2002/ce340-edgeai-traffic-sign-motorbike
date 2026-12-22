# Kế hoạch điều chỉnh kịch bản thuyết trình 10 phút — Nhóm 007 (CE340)

> Cơ sở: rà soát logic file [`kich_ban_thuyet_trinh_10_phut.md`](./kich_ban_thuyet_trinh_10_phut.md) ngày 22/12/2026, đối chiếu với `bang_truy_vet_so_lieu.md`, `huong_dan_dien_tap_va_van_dap_buoc7.md`, PR #47 và `README.md`.
> Trạng thái: **Đã triển khai đồng bộ (tối 22/12/2026)** vào `kich_ban_thuyet_trinh_10_phut.md`, `Kịch bản thuyết trình 10 phút CE340 Nhóm 007.docx`, `slides_spec.json` + bộ 20 slide `.pptx`/`.pdf` (cả bản nộp `Nộp đồ án cuối kỳ/`), `huong_dan_dien_tap_va_van_dap_buoc7.md`, `kich_ban_demo_va_thuyet_trinh.md` và `README.md`.

## 1. Tóm tắt vấn đề

| # | Mức độ | Vấn đề | Slide |
|---|:---:|---|:---:|
| 1 | Cao | "Trọng số nhẹ gần 4 lần" mâu thuẫn với "giảm gần 64%" (không giải thích phần tham số lượng tử theo kênh) | 5, 11 |
| 2 | Cao | So sánh 77,74% (11 lớp) với 68,09% (7 lớp) khác bộ lớp nhưng kết luận "rò rỉ cảnh" quá chắc | 10 |
| 3 | Cao | Không giải thích vì sao không dùng ESP-NN 1.6.0 / Student KD cho bản demo; không nói 172 ms vẫn chưa dưới 150 ms; ESP-NN 1.6.0 mới soak 15 phút | 12, 14 |
| 4 | Cao | Slide 6 nói "chưa ổn định" nhưng Slide 14 nói 0/13 (recall bộ đề xuất vùng chỉ 6,69%) | 6, 14 |
| 5 | Cao | Tên đề tài hứa "thời tiết phức tạp" nhưng bài chính không có kết quả thời tiết (mAP 73,7% → 36,5–57,1% chỉ nằm ở phụ lục Slide 20) | 8, 10 |
| 6 | Cao | Phân bổ thời gian dựa trên đếm từ chưa tính phần đọc số (~87 token số) → thực tế ~235 tiếng/phút; Slide 3, 11, 12 quá dày | 3, 11, 12 |
| 7 | Trung bình | Fallback phát video 1,2× làm lệch mốc thuyết minh và át tiếng còi | 13 |
| 8 | Trung bình | Mẹo "video là khoảng nghỉ giọng, đệm 3 câu ngắn" mâu thuẫn với đoạn thuyết minh 0:25–1:40 | 13 |
| 9 | Nhỏ | FPS 3,3 (Slide 11) so với 3,2 (Slide 12 và lời thuyết minh video) | 11, 12, 13 |
| 10 | Nhỏ | "SSD ban đầu" nhắc ở Slide 5 khi SSD chưa được giới thiệu; chưa nêu kiến trúc mô hình trên bo | 3–5 |
| 11 | Nhỏ | Mục lục Slide 2 bỏ sót "Nghiên cứu liên quan" và "Dữ liệu" | 2 |
| 12 | Nhỏ | "Mặc định 3 khung" gần như không dùng (bo luôn < 4 FPS nên thực tế là 2 khung) | 8 |
| 13 | Nhỏ | Slide 4: câu "chỉ cho thấy khoảng cách chi phí" nhưng lại nêu 0,99 MB và 3,3 FPS | 4 |
| 14 | Nhỏ | Con số "xe máy hơn 80% lưu lượng" chưa có nguồn đối chiếu | 3 |
| 15 | Phụ lục | Slide 19 trộn hệ nhị phân và thập phân (3,85×); Slide 18 có chú thích in sai ("không do lượng tử") | 18, 19 |
| 16 | Tài liệu | `huong_dan_dien_tap_va_van_dap_buoc7.md` còn ghi 7:20 + 2:18 = 9:38 và phân công nhiều người cũ | — |

## 2. Bước 0 — Chốt thời gian trước khi sửa chữ

1. Đọc to toàn bộ lời thoại Slide 1–12 và 14–15 một lần, bấm giờ, ghi **tốc độ thật** vào header (thay cho "190–200 tiếng/phút").
2. Phân bổ thời gian đề xuất (dùng một phần biên an toàn 72 giây để nới Slide 11–12):

| Slide | Cũ | Mới | Cách làm |
|:---:|:---:|:---:|---|
| 1 | 15s | 15s | Giữ |
| 2 | 10s | 10s | Giữ, sửa mục lục |
| 3 | 30s | **25s** | Bỏ chuyện 12→10 lớp (chuyển sang Q&A), bỏ "3 đến 8 triệu" |
| 4 | 25s | **20s** | Bỏ vế cuối "chủ yếu cho thấy khoảng cách chi phí" |
| 5 | 30s | 30s | Thêm câu giải thích 64%, rút phần cắt tỉa |
| 6 | 20s | 20s | Sửa câu cuối |
| 7 | 20s | **15s** | Chỉ điểm danh linh kiện |
| 8 | 30s | 30s | Thêm kết quả thời tiết, sửa "3 khung" |
| 9 | 30s | **25s** | Gộp bớt số |
| 10 | 35s | 35s | Sửa câu so sánh 77,74% / 68,09% |
| 11 | 50s | 50s | Cắt chữ, giữ đủ 4 KPI |
| 12 | 40s | **50s** | Thêm lý do giữ bản cũ |
| 13 | 2:18 | 2:18 | Video |
| 14 | 40s | 40s | Sửa câu 1 và hạn chế 2 |
| 15 | 15s | **10s** | Rút lời cảm ơn |

   Tổng slide (không tính video) chính xác là **`6:15` (`375 giây`)**, cộng video `2:18` (`138 giây`) là **`8:33` (`513 giây`)**, dư **`57 giây`** trước mốc tiêu chí `9:30` và **`1 phút 27 giây`** trước trần cứng `10:00` (khớp mục 2c). Sau khi bấm giờ diễn tập thật, điền tốc độ đọc thật vào header kịch bản.
3. Sửa fallback ở mốc 2: **bỏ** "phát video 1,2×". Thay bằng: nếu trễ thì bỏ đoạn "Hai:" của Slide 12 và rút lời Slide 7–8.
4. Sửa mẹo Slide 13: "chỉ nói 3 câu ngắn, **không nói đè lên tiếng còi**" (không gọi là "khoảng nghỉ giọng").

### 2b. Phân công phụ trách theo từng slide (đã đối chiếu Kế hoạch Tuần 4–9)

Nguồn đối chiếu: [Kế hoạch Tuần 4](../Kế%20hoạch%20thực%20hiện%20Tuần%204.md), [5](../Kế%20hoạch%20thực%20hiện%20Tuần%205.md), [6](../Kế%20hoạch%20thực%20hiện%20Tuần%206.md), [7](../Kế%20hoạch%20thực%20hiện%20Tuần%207.md), [8](../Kế%20hoạch%20thực%20hiện%20Tuần%208.md), [9](../Kế%20hoạch%20thực%20hiện%20Tuần%209.md), [`bang_truy_vet_so_lieu.md`](./bang_truy_vet_so_lieu.md) (cột người thực hiện) và bảng thuật ngữ trong [`huong_dan_dien_tap_va_van_dap_buoc7.md`](./huong_dan_dien_tap_va_van_dap_buoc7.md) (dòng 214–218). Khi hai nguồn lệch nhau, **ưu tiên kế hoạch tuần và bảng truy vết** vì ghi người làm thật. Trên sân khấu **Hôn thuyết trình chính xuyên suốt**, người thay thế khi thầy yêu cầu xem mục 2c; cột "Phụ trách" nghĩa là **người chịu trách nhiệm nội dung/số liệu của slide, duyệt lời thoại sau khi sửa và trả lời Q&A**.

| Slide | Nội dung | Phụ trách chính | Phối hợp / trả lời Q&A | Căn cứ trong kế hoạch tuần |
|:---:|---|---|---|---|
| 1 | Giới thiệu | **Hôn** | — | Tuần 9: Hôn điều phối báo cáo và thuyết trình (`[H13]`) |
| 2 | Mục lục | **Hôn** | — | `[H12]`, `[H13]` |
| 3 | Bài toán và mục tiêu | **Hôn** | **Duy** (chi phí 380–480 nghìn), **Khang** (12 → 10 lớp) | Hôn chốt phạm vi `[H11]` (Tuần 8); BOM và chi phí do Duy `[D1]` (Tuần 4, `bom_and_hardware_specs.md`); chốt bỏ R.301a/W.209 do Khang `[K5]`/`[K4]` (Tuần 7) |
| 4 | Nghiên cứu liên quan | **Hôn** *(chưa có người nhận trong kế hoạch tuần)* | Duy (chi phí linh kiện) | Không kế hoạch tuần nào giao việc khảo sát tài liệu; chỉ có khung báo cáo do Hôn `[H12]`. Bảng thuật ngữ ghi Sơn nhưng không có căn cứ kế hoạch. **Cần nhóm xác nhận** |
| 5 | Lượng tử hóa INT8 và cắt tỉa | **Sơn** | — | `[S3]`, `[S4]`, `[S6]`, `[S7]`, `[S8]` |
| 6 | Kiến trúc tổng thể (2 nhánh) | **Hôn** | **Trung** (nhánh YOLO, recall 6,69%), **Duy** (nhánh bo) | Hôn chốt phương án 2 nhánh trên Issue #11 `[H7]` (Tuần 6), tổng kết kiến trúc P1 `[H3]` (Tuần 4); Trung `[T9]` đo recall |
| 7 | Phần cứng và sơ đồ nối dây | **Hôn** (sơ đồ nối dây, driver OLED/còi/LED) | **Duy** (lắp mạch, tụ 470 µF, né GPIO 33–37, BOM) | Hôn `[H2]` (sơ đồ SVG, `peripherals_test`), `[H4]`; Duy `[D1]`, `[D3]`, `[D5]` |
| 8 | Phần mềm 2 lõi và thời tiết | **Duy** (firmware, đo bo) | **Hôn** (khung 2 task FreeRTOS, luật lọc 3→2 khung), **Khang** (4 kịch bản thời tiết), **Trung** (mAP thời tiết) | Hôn `[H4]` (khung 2 task), Duy `[D4]`, `[D8]`; Khang `[K2]`, `[K3]`; Trung `[T6]`, `[T9]-2` |
| 9 | Dữ liệu v3 và rò rỉ cảnh | **Khang** | — | `[K1-v2]`, `[K5]`, Issue #25 phần A và B |
| 10 | Kết quả mô hình AI | **Trung** (Top-1, mAP) | **Khang** (tập sạch 7 lớp, rò rỉ cảnh) | `[T9]-1`, `[T9]-2`; tập sạch: Khang PR #29, Trung PR #30 |
| 11a | Nén INT8: dung lượng, Top-1, KPI | **Sơn** | **Trung** (Top-1 FP32/INT8 trên tập đủ và sạch) | `[S8]`; Trung `[T9]` |
| 11b | Đo trên bo: 283,7 ms, 3,3 FPS, soak 30 phút | **Duy** | **Sơn** (đối chiếu runtime, `tflm_device_verified`) | `[D8]`, `[D6]`; Sơn `[S8]` |
| 12 | Tối ưu bổ sung (ESP-NN 1.6.0, Student KD) | **Duy** (ESP-NN 1.6.0, đo bo, soak 15 và 10 phút, playlist) | **Sơn** (Student KD, chưng cất, INT8 64×64) | Bảng truy vết: "Vũ Văn Duy" cho ESP-NN 1.6.0; "Vũ Văn Duy / Hoàng Cao Sơn (PR #40)" cho Student KD |
| 13 | Video demo | **Duy** (bo thật, quay và vận hành video) | **Hôn** (điều khiển slide, thuyết minh) | Duy `[D8]` (quay demo), `[D9]`; Hôn `[H12]` (slide, lời trình bày) |
| 14 | Kết luận | **Hôn** | Khang (rò rỉ cảnh), Trung (recall 6,69%, 0/13), Duy (dòng điện chưa đo) | `[H12]`, `[H13]` |
| 15 | Kết thúc / Hỏi và đáp | **Hôn** | Cả 5 thành viên | `[H13]` |
| 16 | Phụ lục: 10 lớp QCVN và phân công | **Hôn** | Khang (10 lớp) | `[H11]`; `[K5]` |
| 17 | Phụ lục: tập ngoài Roboflow | **Khang** | Trung (chấm lại FP32/INT8) | Issue #25: Khang → Trung (PR #29, PR #30) |
| 18 | Phụ lục: confusion matrix FP32 và INT8 | **Sơn** | **Khang** (phân tích lỗi theo chuỗi, W.245, 50 → 40), **Trung** (chấm lại từng crop) | `[S8]`; Khang `[K5]-3`; Trung PR #30 |
| 19 | Phụ lục: phân rã 0,99 MB | **Sơn** | — | `[S8]` |
| 20 | Phụ lục: 3 baseline và 4 thời tiết | **Trung** | **Khang** (tập weather test) | Trung `[T1]`, `[T3]`, `[T6]`, `[T9]-2`; Khang `[K3]` |

### Kết quả đối chiếu: chỗ phân công đã đổi và chỗ cần nhóm xác nhận

| # | Nội dung | Phiên bản trước | Sau đối chiếu | Lý do |
|:---:|---|---|---|---|
| 1 | Slide 4 | Sơn | **Hôn (cần xác nhận)** | Không kế hoạch tuần nào giao khảo sát tài liệu cho Sơn; bảng thuật ngữ không đủ căn cứ |
| 2 | Slide 6 | Duy | **Hôn** | Kiến trúc hai nhánh do Hôn chốt (Issue #11, Tuần 4 và 6) |
| 3 | Slide 7 | Duy | **Hôn** (Duy phối hợp) | Hôn vẽ sơ đồ nối dây và viết driver ngoại vi `[H2]`; Duy lắp mạch và chốt BOM |
| 4 | Slide 12 | Sơn | **Duy** (Sơn phối hợp) | Bảng truy vết ghi Duy cho ESP-NN 1.6.0 và Duy/Sơn cho Student KD |
| 5 | Slide 13 | Hôn | **Duy** (Hôn thuyết minh) | Duy quay demo và vận hành bo (`[D8]`, `[D9]`); Hôn điều khiển slide |
| 6 | Slide 18 | Sơn, Trung | Thêm **Khang** | Khang làm phân tích lỗi theo chuỗi `[K5]-3` (nguồn của "2 đoạn quay liên tiếp") |
| 7 | Slide 3 | Hôn, Khang | Thêm **Duy** | Chi phí 380–480 nghìn lấy từ BOM của Duy |

> **Việc nhóm cần xác nhận:**
> - **Slide 4:** ai thực sự soạn phần nghiên cứu liên quan. Nếu là Sơn hoặc Khang thì sửa cột này, vì không có kế hoạch tuần nào ghi.
> - **Slide 8:** hai kế hoạch giao việc chồng nhau. `[H4]` (Hôn) dựng khung 2 task, còn firmware cảnh báo và đo bo là Duy. Bảng trên để Duy là người chính, Hôn trả lời phần khung 2 task và luật lọc khung.
> - **Slide 11 và 12:** Sơn có `tflm_device_verified` và Student KD nhưng số đo trên bo là của Duy. Ai trả lời câu "vì sao giữ bản `S8`" cần thống nhất trước (đề xuất: Duy trả lời phần đo, Sơn trả lời phần chưng cất).
>
> **Việc cần làm theo từng người sau khi sửa lời thoại:** mỗi người đọc lại phần của mình và xác nhận số liệu, trước khi chốt bản cuối (mục 6, bước 3).

### 2c. Người thuyết trình chính và người thay thế dự phòng

**Quyết định (theo yêu cầu của Hôn):** **Hôn thuyết trình chính xuyên suốt Slide 1–15** như kịch bản hiện tại. Các thành viên khác **chỉ thay thế khi thầy yêu cầu** người phụ trách phần đó trình bày hoặc giải thích. Vì vậy không đổi thời gian chính (khoảng 8:33 theo bảng mục 2) và không thêm lần chuyển mic nào vào luồng thường.

| Slide | Thuyết trình chính | Người thay thế khi thầy yêu cầu | Phạm vi tiếp quản |
|:---:|---|---|---|
| 1–3 | **Hôn** | Hôn (không cần thay) | — |
| 4 | **Hôn** | Duy (chi phí) | Câu về chi phí 380–480 nghìn và so sánh phần cứng |
| 5 | **Hôn** | **Sơn** | Toàn bộ Slide 5: INT8, 150 ảnh hiệu chuẩn, 218 KB tham số theo kênh, cắt tỉa |
| 6 | **Hôn** | Hôn; Trung bổ sung | Trung nói thêm về nhánh YOLO và recall 6,69% |
| 7 | **Hôn** | Hôn; Duy bổ sung | Duy nói thêm về lắp mạch, tụ 470 µF, né GPIO 33–37 |
| 8 | **Hôn** | **Duy** | 2 lõi, bộ lọc khung; Khang và Trung nói thêm phần thời tiết (kịch bản và mAP) |
| 9 | **Hôn** | **Khang** | Toàn bộ Slide 9: dữ liệu v3, rò rỉ cảnh, tập sạch |
| 10 | **Hôn** | **Trung** | Toàn bộ Slide 10: Top-1, mAP, tập sạch; Khang bổ sung phần rò rỉ cảnh |
| 11 | **Hôn** | **Sơn** (đoạn nén) và **Duy** (đoạn đo bo) | Hai đoạn của lời thoại Slide 11 |
| 12 | **Hôn** | **Duy** (ESP-NN, đo bo); Sơn bổ sung | Sơn nói thêm về Student KD và chưng cất |
| 13 | **Hôn** (điều khiển, thuyết minh) | **Duy** | Thuyết minh video và vận hành bo thật |
| 14–15 | **Hôn** | Hôn | Mỗi người xác nhận phần hạn chế của mình (Khang, Trung, Duy) |

**Quy tắc kích hoạt và chuyển người (ngắn gọn để không mất thời gian):**

1. **Khi nào thay:** chỉ khi thầy nói rõ muốn người phụ trách trình bày/giải thích, hoặc hỏi sâu một slide mà Hôn đã đọc xong lời thoại. Hôn không tự nhượng slide để tiết kiệm sức.
2. **Cách chuyển:** Hôn nói một câu ≤ 4 giây ("Dạ, xin mời bạn Sơn trình bày phần này ạ"), người được mời nói phần của slide đó rồi trả lại bằng "Em xin trả lại bạn Hôn". Hôn vẫn giữ chuột và bàn phím.
3. **Giới hạn thời gian:** mỗi lần thay không vượt thời lượng slide trong bảng mục 2 (đã tính sẵn trong kế hoạch 8:33). Nếu thầy muốn nghe dài hơn thì chuyển sang phần Hỏi và đáp, không cắt vào video.
4. **Không thay trong lúc video:** chỉ Duy được thuyết minh thêm khi thầy yêu cầu, bằng một câu ngắn và không át tiếng còi.
5. **Dự phòng thời gian:** mỗi lần thay tốn khoảng 4–7 giây. So với mốc tiêu chí 9:30 còn dư khoảng 57 giây (so với trần 10:00 là khoảng 1:27), đủ cho khoảng 8 lần thay; nếu thay nhiều hơn, rút lời Slide 7–8 trước.

**Việc cần chuẩn bị để chia người dự phòng không tốn thời gian:**

| Người | Chuẩn bị | Mở sẵn / cầm sẵn |
|---|---|---|
| **Sơn** | Lời thoại Slide 5 và đoạn nén Slide 11 (đã sửa theo mục 3); số liệu 64%, 0,99 MB, 218 KB | Slide 5, 11, 19; `quantization_tradeoff_report.md` |
| **Duy** | Lời thoại Slide 8, đoạn đo bo Slide 11, Slide 12 và thuyết minh video; bo thật cắm sẵn | Serial Monitor, Slide 8, 11, 12, 13; bo thật |
| **Khang** | Lời thoại Slide 9; số 3.275 ảnh, tập sạch 7 lớp; câu 12 → 10 lớp | Slide 9, 16, 17; `dataset_summary.md` |
| **Trung** | Lời thoại Slide 10; Top-1 77,74% và 68,09%, mAP 73,69%; lưu ý hai tập khác bộ lớp | Slide 10, 20; `benchmark_real_summary.csv` |
| **Hôn** | Kịch bản chính, cầm đồng hồ bấm giờ, giữ chuột và bàn phím | Slide Show toàn màn hình; video dự phòng |

- Mỗi người in hoặc mở sẵn **một thẻ nhớ 1 trang** gồm lời thoại đã sửa của slide mình và 3–5 số liệu chính, để thay được ngay không cần đọc lại.
- **Ngồi gần nhau**, ngồi theo thứ tự Slide (Sơn, Duy, Khang, Trung) để giảm thời gian đứng dậy và đưa mic.
- Nếu phòng chỉ có một mic, Hôn cầm mic và chuyền cho người thay (thêm 3 giây mỗi lần). Nếu có mic thứ hai, đặt sẵn trên bàn để người thay dùng ngay.

**Việc phải sửa tài liệu:**

1. Giữ nguyên header kịch bản "1 đại diện thuyết trình xuyên suốt" và đoạn trả lời "vì sao chỉ 1 người trình bày". Chỉ thêm một câu: "Khi thầy yêu cầu, người phụ trách phần đó sẽ tiếp quản theo bảng mục 2c của kế hoạch điều chỉnh."
2. Trong `huong_dan_dien_tap_va_van_dap_buoc7.md`, thêm vào mục "Quy tắc giữ nhịp" (dòng 31) quy tắc kích hoạt và câu chuyển người ở trên.
3. Mục 6 bước 3: diễn tập thêm một lượt giả lập "thầy yêu cầu thay" ở Slide 5, 9, 10 và 12 (bấm giờ từng lần thay; mục tiêu mỗi lần ≤ 7 giây).


## 3. Lời thoại thay thế

### Slide 2 — Mục lục
**Phụ trách:** Hôn.

> Bài trình bày gồm 5 phần: bài toán và nghiên cứu liên quan, kỹ thuật nén mô hình, thiết kế hệ thống, dữ liệu và kết quả kèm video thực tế, cuối cùng là kết luận.

### Slide 3 — Bài toán và mục tiêu (25s)
**Phụ trách:** Hôn · **Q&A phối hợp:** Duy (chi phí 380–480 nghìn theo BOM), Khang (lý do 12 → 10 lớp).

> Ở Việt Nam xe máy chiếm đa số lưu lượng, nhưng mưa, thiếu sáng hay che khuất rất dễ làm sót biển báo. Bộ hỗ trợ lái ô tô giá vài triệu không hợp xe máy, nên nhóm làm bộ chạy độc lập dưới 500 nghìn đồng. Bản hiện tại chốt 10 loại biển và 1 lớp nền, trên bo chạy mô hình phân loại MobileNetV2 cho vùng cắt 128×128. Bốn mục tiêu: giảm dung lượng ít nhất 70%, dưới 150 mili-giây mỗi khung, từ 5 khung hình mỗi giây, và độ chính xác giảm không quá 3 điểm.

*(Lưu ý: chọn "đa số" thay cho "hơn 80%" trừ khi có nguồn; chuyển chuyện 12→10 lớp vào Q&A của Khang.)*

### Slide 4 — Nghiên cứu liên quan (20s)
**Phụ trách:** Hôn *(chưa có người nhận trong kế hoạch tuần; cần nhóm xác nhận)* · **Q&A phối hợp:** Duy (chi phí linh kiện).

> Các nghiên cứu trước đạt kết quả rất cao nhưng chạy trên phần cứng đắt tiền như FPGA, GPU hay Jetson, tốn vài triệu đồng. Bộ của nhóm trên ESP32-S3 chỉ tầm 450 nghìn. Do khác dữ liệu, bài toán và phần cứng nên bảng này chỉ so sánh về chi phí.

*(Bỏ 0,99 MB và 3,3 FPS khỏi câu này vì đã nói ở Slide 11.)*

### Slide 5 — Lượng tử hóa INT8 và cắt tỉa (30s)
**Phụ trách:** Sơn (PTQ INT8, 150 ảnh hiệu chuẩn, 218 KB tham số theo kênh, cắt tỉa).

> Để chạy trên vi điều khiển, nhóm dùng lượng tử hóa INT8, đổi cả trọng số lẫn giá trị kích hoạt sang số nguyên 8-bit, hiệu chuẩn bằng 150 ảnh huấn luyện. Trọng số nhẹ gần 4 lần, nhưng cả tệp mô hình chỉ giảm khoảng 64% vì phải lưu thêm tham số lượng tử theo từng kênh — nên chưa chạm mức 70%. Nhờ ESP-NN, phép tính 8-bit cũng chạy nhanh hơn.
>
> Cắt tỉa thì nhóm mới thử trên mô hình phát hiện SSD ở giai đoạn đầu, chưa huấn luyện lại nên không dùng.

### Slide 6 — Kiến trúc tổng thể (20s) — chỉ sửa câu cuối
**Phụ trách:** Hôn (kiến trúc 2 nhánh, Issue #11) · **Phối hợp:** Trung (nhánh YOLO, recall 6,69% của bộ đề xuất vùng), Duy (nhánh bo).

> …Hai bài toán khác nhau nên không so trực tiếp. Nhóm cũng nói thẳng: hiện mới chạy trên bàn có kiểm soát, bộ tự tìm biển chưa dùng được ngoài đường.

### Slide 8 — Phần mềm 2 lõi và thời tiết (30s)
**Phụ trách:** Duy (firmware, đo bo) · **Phối hợp:** Hôn (khung 2 task FreeRTOS, luật lọc 3→2 khung, `alert_policy.h`), Khang (4 kịch bản thời tiết), Trung (số mAP thời tiết 73,7% → 36–57%).

> Về phần mềm, nhóm chia 2 lõi chạy song song: một lõi chụp ảnh và nhận diện, lõi kia lo màn hình, đèn, còi và nút bấm. Để tránh báo nhầm, hệ thống lọc nhiều khung liên tiếp — mặc định 3 khung, nhưng bo chạy dưới 4 khung hình mỗi giây nên thực tế đang dùng 2 khung — kèm kiểm tra camera bị che hoặc quá tối. Nhóm cũng tạo 4 kịch bản thời tiết giả lập là mưa, mờ rung, che khuất và ban đêm để thử nhánh YOLO: mAP giảm từ 73,7% xuống khoảng 36–57%. Nhánh trên bo chưa thử thời tiết thật.

### Slide 10 — Kết quả mô hình AI (35s) — sửa đoạn đầu
**Phụ trách:** Trung (Top-1, mAP) · **Phối hợp:** Khang (tập sạch 7 lớp, rò rỉ cảnh).

> Trên bảng là kết quả đánh giá trên máy tính. Với mô hình phân loại cho bo, bản INT8 đạt Top-1 77,74% trên tập kiểm tra đủ 11 lớp. Trên tập sạch 7 lớp không trùng cảnh còn 68,09%; hai tập khác bộ lớp nên đây chỉ là chỉ báo rằng rò rỉ cảnh làm số liệu lạc quan, không phải mức giảm chính xác.

*(Giữ nguyên đoạn YOLO mAP@0.5 73,69%. Ghi chú Q&A: nếu bị hỏi, dùng macro-recall sạch 64,01% so với 77,05% ở tập đủ và nói rõ chưa so được trên cùng bộ lớp.)*

### Slide 11 — Nén TinyML và đo trên bo (50s)
**Phụ trách:** đoạn 1 (dung lượng, Top-1, nguyên nhân "đi chậm" thành nền) — Sơn, Trung phối hợp số Top-1; đoạn 2 (283,7 ms, 3,3 FPS, soak 30 phút, dòng điện chưa đo) — Duy, Sơn phối hợp xác nhận runtime.

> So với bản gốc, INT8 giảm dung lượng gần 64%, từ 2,75 xuống 0,99 MB. Top-1 tập thẩm định giảm 1,96 điểm — đạt; tập kiểm tra đủ giảm 4,15 điểm — chưa đạt, chủ yếu do biển "đi chậm" bị đoán thành nền.
>
> Trên ESP32-S3, suy luận mất 283,7 mili-giây, nhanh gấp 16,7 lần bản FP32 nhờ ESP-NN, cả chu trình khoảng 3,3 khung hình mỗi giây, chạy bền 30 phút. Vì vậy 4 chỉ tiêu — nén 70%, sụt tối đa 3 điểm, dưới 150 mili-giây, từ 5 khung hình mỗi giây — đều chưa đạt; dòng điện chưa đo vì thiếu đồng hồ.

### Slide 12 — Tối ưu bổ sung (50s)
**Phụ trách:** Duy (ESP-NN 1.6.0, đo bo: 172 ms, 19,9 FPS, soak 15 và 10 phút, playlist 24/27) · **Phối hợp:** Sơn (Student KD, chưng cất 64×64).

> Nhóm thử thêm 2 cách tăng tốc trên bo. Một: nâng ESP-NN lên bản 1.6.0, đầu ra khớp từng bit, firmware đầy đủ tăng từ 3,2 lên 5,6 khung hình mỗi giây; độ trễ còn 172 mili-giây, vẫn chưa dưới 150, và mới chạy bền 15 phút. Hai: mô hình nhỏ 64×64 chưng cất tri thức đạt 19,9 khung hình mỗi giây, gọn trong SRAM và chính xác offline cao hơn, nhưng trên playlist 3 vòng ở bàn thử chỉ 24 trên 27 — sót biển "đi chậm", báo nhầm biển 80 — và mới bền 10 phút.
>
> Vì chưa đủ kiểm chứng 30 phút, bản trình diễn giữ cấu hình đã chạy bền 30 phút với 27 trên 27. Hai hướng này là kết quả tối ưu bổ sung. Mời thầy và các bạn xem video.

### Slide 13 — Thuyết minh video
**Phụ trách:** Duy (bo thật, quay và vận hành video) · **Phối hợp:** Hôn (điều khiển slide và thuyết minh).

- Đoạn 0:25–1:40: đổi "ở tầm 3,2 khung hình mỗi giây" thành "ở tầm 3,2 đến 3,3 khung hình mỗi giây".
- Sửa mẹo và fallback như mục 2 (bước 3 và 4).

### Slide 14 — Kết luận (40s)
**Phụ trách:** Hôn · **Xác nhận số liệu hạn chế:** Khang (rò rỉ cảnh), Trung (recall 6,69%, 0/13), Duy (dòng điện chưa đo).

Câu 1:
> Qua đồ án này, nhóm đã hoàn thiện từ dữ liệu, nén mô hình đến chạy ổn định 30 phút trên bo ESP32-S3 giá rẻ; hai tối ưu bổ sung cho thấy chip này có thể lên 5,6 và gần 20 khung hình mỗi giây, nhưng chưa đưa vào bản chính.

Hạn chế thứ hai:
> …hệ thống mới phân loại vùng cắt sẵn; bộ tự tìm biển mới đạt recall 6,69% và chưa nhận được biển nào (0 trên 13) trên clip đường phố tốc độ thật…

### Slide 15 (10s)
**Phụ trách:** Hôn · cả 5 thành viên sẵn sàng Q&A.

> Phần trình bày của Nhóm 007 đến đây là hết. Em cảm ơn thầy Phan Đình Duy và các bạn đã lắng nghe; cả 5 thành viên sẵn sàng nhận câu hỏi ạ.

## 4. Chỉnh phụ lục và Q&A

| Việc | Chi tiết |
|---|---|
| Slide 18 (pptx) | Sửa chú thích in "mẫu biên độ tin cậy thấp / không do lượng tử" cho khớp CSV (16/18 ảnh mất thêm có độ tin cậy FP32 ≥ 0,80). Sửa trực tiếp trong file `.pptx`, bỏ ghi chú "lưu ý Q&A" trong kịch bản |
| Slide 19 (pptx) | Dùng một hệ đo: hoặc 0,69/2,64 MB (nhị phân, ~3,83×), hoặc 0,72/2,77 MB (hệ 10, 3,85×) |
| Q&A Hôn | Thêm câu trả lời có sẵn: "Vì sao không dùng ESP-NN 1.6.0 cho bản demo?" (khớp bit, nhưng soak mới 15 phút, repo khóa 1.5.0; 172 ms vẫn > 150 ms) |
| Q&A Sơn/Duy | Thêm câu: "Vì sao không chọn Student KD?" (24/27 trên playlist 3 vòng ở 20 cm, bền 10 phút; nhưng test sạch 88,5% và 10/13 PVD tĩnh tốt hơn S8; 27/27 là playlist bàn thử của nhóm) |
| Q&A Khang | Thêm: lý do 12 → 10 lớp (2 lớp thiếu mẫu hoặc thiếu dữ liệu độc lập) |
| Giải thích FPS | "3,3 FPS (mock pipeline) và 3,2 FPS (firmware đầy đủ) là hai cách đo cùng một cấu hình" |

## 5. Đồng bộ tài liệu khác

- [`huong_dan_dien_tap_va_van_dap_buoc7.md`](./huong_dan_dien_tap_va_van_dap_buoc7.md):
  - Dòng 7: thay "Slide 1–15 trong 7:20 + 2:18 = 9:38" bằng số theo phân bổ mới (dự kiến ~6:10 + 2:18 = ~8:28).
  - Dòng 214–218 (bảng thuật ngữ theo thành viên): **sửa lại cho khớp kế hoạch tuần** (mục 2b): Hôn thêm Slide 6, 7; Sơn bỏ Slide 4 (chưa có căn cứ); Duy thêm Slide 12 (ESP-NN), 13; Khang và Trung thêm phần thời tiết ở Slide 8; Khang thêm Slide 18 (phân tích lỗi theo chuỗi). Đổi tiêu đề cột thành "người phụ trách nội dung và Q&A" để không hiểu là mỗi người tự đứng thuyết trình.
  - Mốc canh giờ trong bảng diễn tập: cập nhật theo bảng thời gian mới.
- File Word in kịch bản (`Kịch bản thuyết trình 10 phút CE340 Nhóm 007.docx`): xuất lại sau khi sửa `.md`.
- [`kich_ban_demo_va_thuyet_trinh.md`](./kich_ban_demo_va_thuyet_trinh.md): rà các con số 3,2/3,3 FPS và lý do giữ bản `S8`.

## 6. Trình tự thực hiện và tiêu chí hoàn thành

1. Sửa lời thoại Slide 2–15 theo mục 3 trong `kich_ban_thuyet_trinh_10_phut.md`.
2. Cập nhật bảng thời gian, header, 3 mốc canh giờ và fallback video (mục 2).
3. Đọc thử toàn bộ, bấm giờ, đo tốc độ thật; chỉnh lại bảng tổng nếu lệch. Chạy thêm một lượt giả lập "thầy yêu cầu thay" ở Slide 5, 9, 10, 12 (mục 2c) và bấm giờ từng lần thay.
4. Sửa Slide 18, 19 trong pptx và bổ sung Q&A (mục 4).
5. Đồng bộ các tài liệu liên kết (mục 5); xuất lại bản Word.
6. Diễn tập một lần đủ cả video, đảm bảo tổng ≤ **9:30** (dư tối thiểu 30 giây).

**Tiêu chí xong:** không còn câu nào mâu thuẫn số liệu giữa các slide; mọi KPI chưa đạt đều được nói thẳng; tổng thời lượng diễn tập thật ≤ 9:30; các tài liệu liên kết cùng một mốc thời gian.
