# Kế hoạch điều chỉnh từng bước trước bảo vệ CE340 (Nhóm 007)

- **Ngày lập:** `20/12/2026` — **Hạn hoàn tất:** trước buổi bảo vệ `23/12/2026`
- **Cơ sở đối chiếu:** [`checklist_tieu_chi_danh_gia_do_an.md`](./checklist_tieu_chi_danh_gia_do_an.md) và hiện trạng gói [`Nộp đồ án cuối kỳ/`](../N%E1%BB%99p%20%C4%91%E1%BB%93%20%C3%A1n%20cu%E1%BB%91i%20k%E1%BB%B3/)
- **Mục tiêu:** Khắc phục toàn bộ lỗi hình thức, mâu thuẫn số liệu, thiếu chỉ số/bảng và lệch đồng bộ có thể làm ngay trên máy, nâng chất lượng gói nộp từ mức hiện trạng (`~7,4/10`) lên mức hoàn thiện (`9,1–9,6/10`).
- **Quy tắc đồng bộ:** Sửa trên bản gốc trong `06_reports_slides/` trước, sau đó sao chép sang `Nộp đồ án cuối kỳ/` và xuất lại `.pdf` bằng Microsoft Word / PowerPoint để giữ nguyên trường tự động (`TOC`, `SEQ`, `CITATION`).

---

## 0. Hai điểm đã chốt cùng nhóm (20/12/2026)

1. **Tên Khoa trên 2 trang bìa báo cáo:** **ĐÃ CHỐT — Đổi thành `KHOA KHOA HỌC MÁY TÍNH`** (và cập nhật dòng lớp học phần cho nhất quán: `LỚP HỌC PHẦN: CE340.G12.LT.TTNT — TRÍ TUỆ NHÂN TẠO`).
2. **Tỷ lệ đóng góp (`%`) của 5 thành viên cho Mục 1.5 và Slide 16:** **ĐÃ CHỐT — Chia đều `20%` mỗi thành viên** (tổng `100%`).

---

## Tổng quan lộ trình các việc làm ngay (6 bước tuần tự)

| Bước | Hạng mục | Ưu tiên | Ước tính | Trạng thái |
| :-: | :--- | :-: | :-: | :-: |
| **1** | Trích xuất bổ sung chỉ số còn thiếu (`Macro-P`, `Macro-R`, `mAP@0.5:0.95`) & cập nhật `bang_truy_vet_so_lieu.md` | P1 | 15 phút | [x] |
| **2** | Chỉnh ảnh sơ đồ `fig_system_architecture.png` (gỡ `USB Tester`) & chuẩn bị ảnh mới cho Slide 15 (bỏ watermark) | P0–P1 | 15 phút | [x] |
| **3** | Cập nhật quyển báo cáo Word (`Báo cáo Đồ án CE340 Nhóm 007.docx`): Mục 1.5, Bảng so sánh NCKH, chỉ số, bìa, 4.1, Tóm tắt & Ch. 5 | P0 | 45 phút | [x] |
| **4** | Cập nhật bộ Slide (`Slide Báo cáo Đồ án CE340 Nhóm 007.pptx`) & đồng bộ kịch bản thuyết trình 10 phút (19 slide) | P0 | 35 phút | [x] |
| **5** | Đồng bộ bản cuối + xuất lại 2 tệp PDF (`Báo cáo .pdf` và `Slide .pdf` đủ 19 trang) | P0 | 15 phút | [x] |
| **6** | Đồng bộ mã nguồn & 143 tệp log ngày `16–19/12` sang `Nộp đồ án cuối kỳ/03 Sản phẩm/02 Mã nguồn/` + chạy kiểm chứng cuối | P0 | 15 phút | [x] |

---

## PHẦN A — Các bước điều chỉnh có thể làm ngay trên máy

### Bước 1: Bổ sung chỉ số còn thiếu từ file gốc & cập nhật Bảng truy vết số liệu

**Tiêu chí checklist:** Mục `2.2` (đủ `Precision`, `Recall`, `F1`, `Macro-F1` cho phân lớp và `mAP@0.5:0.95` cho YOLO) và Mục `6.2`, `7` (truy vết số liệu `18–19/12`).

**Thao tác cụ thể:**
1. **Lấy `mAP@0.5:0.95` của YOLO đối chứng** từ tệp đã có sẵn [`03_models_benchmark/comparison/week8_vr_tsd/before_after_benchmark.csv`](../03_models_benchmark/comparison/week8_vr_tsd/before_after_benchmark.csv):
   - `YOLOv8n VR-TSD (640)`: Val `mAP@0.5:0.95 = 54,50%` (`0,54504`), Test `mAP@0.5:0.95 = 52,03%` (`0,52033`).
   - `vr_tsd_original (640)`: Val `42,90%`, Test `35,83%`.
   - Kiểm tra thêm `mAP@0.5:0.95` (nếu có trong CSV Đợt 1) cho các dòng `MobileNetV2-SSD`, `YOLOv8n 160`, `YOLOv5u-nano 160/320ft`; nếu Đợt 1 không lưu thì ghi rõ `— (không lưu ở Đợt 1)`.
2. **Đã tính `Macro-Precision` và `Macro-Recall` cho ROI Classifier 11 lớp (FP32 & INT8)** từ đúng bộ CSV dự đoán đóng băng (`03_models_benchmark/roi_classifier/roi_classifier_predictions_{val,test}.csv` và `04_tinyml_optimization/roi_classifier_int8_predictions_{val,test}.csv`, khớp `0,00 pp` với `Top-1` và `Macro-F1` hiện hành):
   - **Val đầy đủ (`1.221` crop, 11 lớp):** FP32 `Macro-P = 88,14%`, `Macro-R = 87,26%` → INT8 `Macro-P = 85,37%` (`−2,77 điểm %`), `Macro-R = 83,74%` (`−3,52 điểm %`).
   - **Test đầy đủ (`602` crop, 11 lớp):** FP32 `Macro-P = 84,44%`, `Macro-R = 77,05%` → INT8 `Macro-P = 81,56%` (`−2,88 điểm %`), `Macro-R = 72,47%` (`−4,58 điểm %`).
   - **Test sạch (`235` crop, 7 lớp):** FP32 `Macro-P = 92,41%`, `Macro-R = 64,01%` → INT8 `Macro-P = 77,08%`, `Macro-R = 61,10%`.
3. **Cập nhật [`bang_truy_vet_so_lieu.md`](./bang_truy_vet_so_lieu.md)** (hiện mới đến `18/12`):
   - Bổ sung các dòng truy vết cho `Macro-Precision`, `Macro-Recall` (ROI) và `mAP@0.5:0.95` (YOLOv8n VR-TSD).
   - Bổ sung các mốc đo `18–19/12`:
     - Đo cùng lượt FP32 vs INT8 trên bo ESP32-S3 (`4.745,5 ms` vs `283,7 ms`, `16,7×`; Arena `1.106,3 KB` vs `359,7 KB`) → nguồn `05_firmware_esp32s3/mock_inference_test/results/fp32_vs_int8_2026-12-18/`.
     - Đo nâng cấp `esp-nn 1.5.0 → 1.6.0` (`295,4 ms / 3,2 FPS` → `172,2 ms / 5,6 FPS`, khớp từng bit `13/13` khung, soak `15 phút 0 lỗi`) → nguồn `05_firmware_esp32s3/traffic_sign_alert/results/espnn160_check_2026-12-18/`.
     - Đo mô hình trò chưng cất tri thức `mnv2_a035_kd_int8_64` (`637.376 B / 0,61 MB`, `40,2 ms / 19,9 FPS`, `182 KB SRAM`, test sạch `88,5%`, `10/13` biển dừng hình, soak `10 phút 0 lỗi`) → nguồn `05_firmware_esp32s3/traffic_sign_alert/results/mnv2_a035_kd_int8_64_board_2026-12-19/`.
   - Cập nhật bảng "Các mục còn mở" cuối tệp: chuyển các mục đã xong (`18–19/12`) sang trạng thái hoàn tất; chỉ giữ lại `mA (Chưa đo)`, `CAMERA BI CHE` (nếu chưa có log) và `Video demo`.

**Tiêu chí xong:** Mọi số mới định đưa vào Word/Slide đều có dòng nguồn + đường dẫn file thật trong `bang_truy_vet_so_lieu.md`.

---

### Bước 2: Sửa 2 hình ảnh bị lỗi mâu thuẫn / watermark

**Tiêu chí checklist:** Mục `2.2` (trung thực với `mA: Chưa đo`, không tự mâu thuẫn) và Mục `4.1` (hình thức slide chuyên nghiệp).

**Thao tác cụ thể:**
1. **Chỉnh ảnh [`figures/fig_system_architecture.png`](./figures/fig_system_architecture.png)** (`Hình 3.1` trong Báo cáo và hình trên `Slide 6`):
   - Trong hộp màu tím **"NGUỒN CẤP & BẢO VỆ MẠCH"**, sửa dòng:
     - Cũ: `Pin dự phòng 5V/2A → USB Tester (đo dòng mA) → ESP32-S3`
     - Mới: `Pin dự phòng 5V/2A (nguồn USB Type-C) → ESP32-S3`
   - Giữ nguyên kích thước ảnh, font chữ, bố cục và độ phân giải 300 DPI.
2. **Thay ảnh minh họa cho Slide 15 ("HỎI VÀ ĐÁP"):**
   - Gỡ ảnh clipart hiện tại đang dính watermark `sinhvienit.net` ở góc phải dưới.
   - Thay bằng thiết kế tối giản theo cùng bảng màu xanh UIT của bộ slide (`figures/fig_slide15_qa.png`, 300 DPI: biểu tượng hỏi-đáp vector, thông tin `Nhóm 007 • CE340.G12.LT.TTNT • KHOA KHOA HỌC MÁY TÍNH`, GVHD và link GitHub sạch không watermark).

**Tiêu chí xong:** Ảnh `fig_system_architecture.png` không còn chữ `USB Tester`; ảnh Slide 15 sạch hoàn toàn, không còn watermark.

---

### Bước 3: Điều chỉnh quyển báo cáo Word (`06_reports_slides/Báo cáo Đồ án CE340 Nhóm 007.docx`)

**Tiêu chí checklist:** Mục `2.2`, `2.3`, `3.1`, `3.2`, `3.3`, `7`.

**Thao tác cụ thể theo thứ tự từ đầu đến cuối quyển:**
1. **Hai trang bìa (`P000–P035`):**
   - Đổi tên Khoa thành **`KHOA KHOA HỌC MÁY TÍNH`** và dòng lớp học phần thành `LỚP HỌC PHẦN: CE340.G12.LT.TTNT — TRÍ TUỆ NHÂN TẠO` ở cả 2 trang bìa.
   - Giữ đúng quy chuẩn: Bìa ngoài chỉ ghi họ tên sinh viên (không MSSV, không GVHD); Bìa trong có đủ MSSV + GVHD `ThS. PHAN ĐÌNH DUY`.
2. **Tóm tắt đồ án (`P108–P127`):**
   - Bổ sung 1–2 câu ngắn ở cuối ý `(5)` tóm tắt kết quả tối ưu bổ sung ngày `18–19/12` (so sánh FP32 vs INT8 trên bo nhanh hơn `16,7×`, cập nhật `ESP-NN 1.6.0` đạt `5,6 FPS`, mô hình chưng cất `64×64` đạt `19,9 FPS` và vừa `182 KB SRAM`).
3. **Chương 1 — Bổ sung Mục `1.5. Phân công công việc và tỷ lệ đóng góp` (`Heading 2`, bắt buộc):**
   - Đặt ngay sau Mục `1.4. Cấu trúc báo cáo` (và cập nhật câu giới thiệu Chương 1 trong Mục `1.4` nhắc đến phân công thành viên).
   - Thêm **Bảng 1.2** (`Caption` dùng `SEQ Bảng` tự động để tự nhảy vào Danh mục bảng) gồm các cột: `STT | Họ và tên | MSSV | Vai trò & Nội dung công việc cụ thể | Tỷ lệ đóng góp (%)` (**chia đều `20%` mỗi thành viên**):
     - Trần Hoàng Hôn (`26410046`) — Trưởng nhóm (**`20%`**): quản trị tiến độ, tích hợp hệ thống, mạch ngoại vi HMI (OLED SH1106, LED, Buzzer + S8050, nút Mute), tổng hợp báo cáo/slide và truy vết số liệu.
     - Nguyễn Duy Khang (`26410055`, **`20%`**): xây dựng Dataset v3 (10 lớp QCVN 41:2019), lọc rò rỉ cảnh Issue #25, tập kiểm tra ngoài `jbfbz`, tăng cường 4 kịch bản thời tiết và cắt bộ ROI Crop 11 lớp.
     - Phạm Thành Trung (`26410141`, **`20%`**): huấn luyện và đối chứng đa mô hình (YOLOv8n VR-TSD 640, YOLOv5u-nano, MobileNetV2-SSD, ROI Classifier 11 lớp trên tập đầy đủ/sạch/thời tiết).
     - Hoàng Cao Sơn (`25730061`, **`20%`**): cắt tỉa cấu trúc/Pareto, lượng tử hóa PTQ Full INT8 TFLite (`S8`), đối chiếu sai lệch FP32 vs INT8, checksum SHA-256 và tối ưu bổ sung (`esp-nn 1.6.0`, chưng cất tri thức).
     - Vũ Văn Duy (`26410031`, **`20%`**): lắp ráp bo thật ESP32-S3-CAM + OV3660, lập trình firmware `traffic_sign_alert`, đo bo thật (Arena, Invoke, FPS, soak test 30 phút, bàn test 63 mẫu, playlist 27/27, clip đường phố) *(lưu ý không ghi `đo mA` hay `đóng hộp` vì chưa hoàn thành)*.
     - Hàng cuối: **Tổng cộng: `100%`**.
4. **Chương 2 — Củng cố lý thuyết & Bảng tổng hợp nghiên cứu liên quan:**
   - Thêm 1 đoạn ngắn (~8–10 dòng) trong Mục `2.3.2` (hoặc tạo Mục `2.3.3`) giới thiệu cơ sở lý thuyết **Chưng cất tri thức (Knowledge Distillation)** với công thức hàm mất mát `L = α·L_CE + (1 − α)·L_KL(T)` để làm nền cho thực nghiệm ở Mục `4.3.4`.
   - Thêm **Bảng so sánh với các nghiên cứu liên quan** (đặt ở cuối Mục `2.1` hoặc cuối Chương 4 — khuyến nghị đặt ở **Mục `4.3.5` hoặc cuối `4.3.4`** để đối chiếu trực tiếp sau khi đã có đủ số đo của Nhóm 007): so sánh `[1] Smaali et al. (2025)`, `[2] Song & Suandi (2023)`, `[3] Trần Phương Nam et al. (2024)`, `[4] Phạm Xuân Tùng et al. (2024)` với **Nhóm 007 (S8 & Student KD)** theo các cột: `Công trình | Bộ dữ liệu / Bài toán | Mô hình & Tối ưu | Phần cứng & Chi phí | Kết quả chính & Khác biệt điều kiện đo`. Ghi chú rõ không so trực tiếp trị số độ chính xác do khác phần cứng, tập dữ liệu và phạm vi bài toán (detector toàn khung vs phân loại ROI).
5. **Chương 3 (`Hình 3.1`):**
   - Thay thế ảnh cũ trong `Hình 3.1` bằng bản `figures/fig_system_architecture.png` đã gỡ `USB Tester` ở Bước 2.
6. **Chương 4 (`Mục 4.1`, `Bảng 4.1`, `Bảng 4.4`, `Bảng 4.5`):**
   - **Mục `4.1` (`P191`):** Xóa cụm *"và đồng hồ USB tester đo dòng điện (mA)"* → ghi rõ *"dòng tiêu thụ (mA) chưa đo do chưa trang bị đồng hồ USB tester"*.
   - **Bảng 4.1:** Bổ sung `mAP@0.5:0.95` cho `YOLOv8n VR-TSD` (`Val 54,50% / Test 52,03%`) vào cột hoặc cột Ghi chú rõ ràng; điền `Val Macro-P` và `Val Macro-R` đã tính ở Bước 1 cho dòng `MobileNetV2 ROI v2` thay cho hai dấu `—`.
   - **Bảng 4.4:** Bổ sung 2 hàng `Macro-Precision (val / test)` và `Macro-Recall (val / test)` của FP32 vs Full INT8 (tính từ Bước 1) để đáp ứng đủ 5 độ đo phân lớp theo Checklist Mục `2.2`.
   - **Caption `Bảng 4.5`:** Rút gọn nhẹ 1–2 từ (ví dụ: `Bảng 4.5: Phân rã kích thước file .tflite Full INT8 (ROI 11 lớp)`) để không bị dính số trang `lớp21` trong `Danh mục bảng`.
7. **Chương 5 (`Mục 5.1 Kết luận`):**
   - Cập nhật gạch đầu dòng thứ 4 (*Nhìn nhận giới hạn thực tế*): bổ sung 1 câu nêu rõ các kết quả tối ưu bổ sung ở `4.3.4` (`ESP-NN 1.6.0` nâng `S8` lên `5,6 FPS / 172,2 ms`; mô hình chưng cất `64×64` đạt `19,9 FPS / 40,2 ms` và vừa `182 KB SRAM`), đồng thời giữ trung thực rằng bản demo chính vẫn khóa ở `S8` và các hạn chế còn lại (clip đường phố `0/13`, chưa tự định vị biển toàn khung, chưa đo `mA`, rò rỉ cảnh Dataset v3).

**Tiêu chí xong:** Mở bằng Word không lỗi style, đủ Mục `1.5`, có bảng so sánh NCKH, không còn chữ `USB tester` mâu thuẫn, đủ chỉ số `P/R/F1/Macro-F1/mAP@0.5:0.95`.

---

### Bước 4: Điều chỉnh bộ Slide (`06_reports_slides/Slide Báo cáo Đồ án CE340 Nhóm 007.pptx`) & đồng bộ kịch bản 10 phút

**Tiêu chí checklist:** Mục `4.1`, `4.2`, `7`.

**Thao tác cụ thể:**
1. **Chỉnh trực tiếp trong `.pptx` (19 slide):**
   - **Slide 6:** Thay ảnh `fig_system_architecture.png` đã gỡ `USB Tester` (Bước 2).
   - **Slide 10:** Bổ sung ngắn `mAP@0.5:0.95 = 52,03%` cho `YOLOv8n VR-TSD` (và ghi chú ngắn `Macro-P / Macro-R` nếu đủ chỗ, hoặc bổ sung ở Speaker Notes để trả lời ngay khi thầy hỏi).
   - **Slide 12 (Speaker Notes):** Xóa dòng `[TODO: Chưa có lời thoại cho slide 12...]` và điền lời thoại chính thức (~40 giây, phân công Hoàng Cao Sơn hoặc Vũ Văn Duy trình bày) giải thích ngắn gọn `esp-nn 1.6.0` (`295 → 172 ms`), KD student (`40,2 ms / 19,9 FPS / 182 KB SRAM`) và lý do vẫn chốt `S8` cho demo.
   - **Slide 13 (Kết luận & Hướng phát triển):**
     - Bên *Kết luận*: thêm 1 ý ngắn về tối ưu bổ sung (`ESP-NN 1.6.0: 5,6 FPS`; `Student KD 64×64: 19,9 FPS, 182 KB SRAM`).
     - Bên *Hạn chế & Hướng phát triển*: sửa cụm *"input 96×96 để tensor arena vừa SRAM và giảm thời gian suy luận"* → *"kiểm thử đầy đủ mô hình trò `64×64` (đã vừa `182 KB SRAM`) trên kịch bản demo và nâng cấp bộ đề xuất vùng biển HSV/MSER + QAT"*.
   - **Slide 15 ("HỎI VÀ ĐÁP"):** Thay ảnh có watermark `sinhvienit.net` bằng hình sạch ở Bước 2.
   - **Slide 16 (Phụ lục — Phân công Nhóm 007):**
     - Thêm cột `Đóng góp` (**chia đều `20%` mỗi thành viên**, tổng `100%`) khớp 100% với **Bảng 1.2 (Mục 1.5)** của Báo cáo.
     - Sửa ô Vũ Văn Duy: bỏ chữ `/mA` và `& đóng hộp` → đổi thành *"Lắp mạch ESP32-S3-CAM, firmware cảnh báo, đo FPS/Arena, soak test 30 phút & kiểm thử bàn test"*.
2. **Đồng bộ kịch bản thuyết trình 10 phút:**
   - Cập nhật [`kich_ban_thuyet_trinh_10_phut.md`](./kich_ban_thuyet_trinh_10_phut.md) và [`Kịch bản thuyết trình 10 phút CE340 Nhóm 007.docx`](./K%E1%BB%8Bch%20b%E1%BA%A3n%20thuy%E1%BA%BFt%20tr%C3%ACnh%2010%20ph%C3%BAt%20CE340%20Nh%C3%B3m%20007.docx):
     - Chèn **Slide 12 — Tối ưu bổ sung trên bo (40 giây)** và đánh lại số `Slide 13 (Kết luận)`, `Slide 14 (TLTK)`, `Slide 15 (Hỏi & Đáp)`, `Slide 16–19 (Phụ lục Q&A)`.
     - Cân lại thời lượng các slide để tổng 15 slide chính **đúng `600 giây` (`10:00`, tuyệt đối không vượt 10 phút)**: ví dụ rút bớt ở `Slide 3` (`50s → 45s`), `Slide 6` (`45s → 40s`), `Slide 8` (`50s → 45s`), `Slide 9` (`65s → 55s`), `Slide 10` (`65s → 60s`), `Slide 13` (`70s → 60s`) → dư ra `40 giây` cho `Slide 12`.
     - Đồng bộ lại thời lượng trong Speaker Notes của `.pptx` cho khớp 100% với file kịch bản.

**Tiêu chí xong:** Không còn bất kỳ `[TODO]` hay watermark nào trong `.pptx`; kịch bản `.md`, `.docx` và Speaker Notes khớp nhau từng số slide (`1–19`) và tổng thời lượng `≤ 600 giây`.

---

### Bước 5: Sao chép sang `Nộp đồ án cuối kỳ/` & xuất lại cả 2 tệp PDF bằng Office COM

**Tiêu chí checklist:** Mục `3.1`, `3.2`, `4.1`, `7`.

**Thao tác cụ thể:**
1. Sao chép bản đã chốt từ `06_reports_slides/` đè sang gói nộp:
   - `06_reports_slides/Báo cáo Đồ án CE340 Nhóm 007.docx` → `Nộp đồ án cuối kỳ/01 Quyển/Word/Báo cáo Đồ án CE340 Nhóm 007.docx`
   - `06_reports_slides/Slide Báo cáo Đồ án CE340 Nhóm 007.pptx` → `Nộp đồ án cuối kỳ/02 Trình bày/Slide/Slide Báo cáo Đồ án CE340 Nhóm 007.pptx`
2. **Mở bằng Microsoft Word (`Word.Application`):**
   - Cập nhật toàn bộ trường tự động (`Update` cho `TablesOfContents`, `TablesOfFigures` và `Fields`).
   - Lưu lại `.docx` (cả bản gốc lẫn bản trong `Nộp đồ án cuối kỳ/`).
   - Xuất mới `Nộp đồ án cuối kỳ/01 Quyển/PDF/Báo cáo Đồ án CE340 Nhóm 007.pdf`.
3. **Mở bằng Microsoft PowerPoint (`PowerPoint.Application`):**
   - Xuất mới `Nộp đồ án cuối kỳ/02 Trình bày/Slide/Slide Báo cáo Đồ án CE340 Nhóm 007.pdf`.
4. **Kiểm tra thị giác sau khi xuất PDF:**
   - Báo cáo `.pdf`: kiểm tra tổng số trang (`30–70 trang`), 2 trang bìa, Mục lục có `1.5` và `4.3.4`, Danh mục bảng có `Bảng 1.2`, `Bảng 4.6`, bảng so sánh NCKH và không bị dính số trang `11 lớp21`, không lỗi nhảy trang/vỡ bảng.
   - Slide `.pdf`: xác nhận **đúng 19 trang**, Slide 11 hiện đủ `4.745,5 ms` vs `283,7 ms` (không còn `"chờ đo"`), có Slide 12, Slide 15 không watermark, Slide 16 có cột `%`.

**Tiêu chí xong:** Timestamp `.pdf` mới hơn hoặc bằng `.docx`/`.pptx`; đối chiếu mắt thường 100% khớp nội dung và số trang.

---

### Bước 6: Đồng bộ mã nguồn & log ngày `16–19/12` vào `Nộp đồ án cuối kỳ/03 Sản phẩm/02 Mã nguồn/`

**Tiêu chí checklist:** Mục `5` và `6.2` (đầy đủ mã nguồn + log/CSV/JSON đối chiếu cho mọi con số).

**Thao tác cụ thể:**
1. **Đồng bộ `05_firmware_esp32s3/` → `Nộp đồ án cuối kỳ/03 Sản phẩm/02 Mã nguồn/Firmware_ESP32S3/`** (loại trừ `.pio/`, `build/`, `managed_components/`, `__pycache__/`):
   - Bổ sung toàn bộ 9 thư mục kết quả đo ngày `16–19/12` đang thiếu:
     - `mock_inference_test/results/fp32_vs_int8_2026-12-18/`
     - `mock_inference_test/results/fp32_vs_int8_2026-12-18_espnn160/`
     - `mock_inference_test/results/roi_sweep_espnn160_2026-12-19/`
     - `traffic_sign_alert/results/demo_run_2026-12-16/`
     - `traffic_sign_alert/results/dumpin_2026-12-17/`
     - `traffic_sign_alert/results/espnn160_check_2026-12-18/`
     - `traffic_sign_alert/results/mnv2_a035_kd_int8_64_board_2026-12-19/`
     - `traffic_sign_alert/results/pvd_clip_2026-12-16/`
     - `traffic_sign_alert/results/smoke_2026-12-16_pr32/`
   - Cập nhật 7 tệp firmware & host test bản mới nhất (`traffic_sign_alert/platformio.ini`, `README.md`, `src/main.cpp`, `src/model_output.h`, `src/CMakeLists.txt`, `host_tests/test_logic.cpp`, `host_tests/test_model_output.cpp`, `test_demo_hud.py`, `test_dump_logs.py`, `tools/roi_dump_view.py`).
2. **Đồng bộ `03_models_benchmark/` → `Nộp đồ án cuối kỳ/03 Sản phẩm/02 Mã nguồn/AI_TinyML/03_models_benchmark/`:**
   - Cập nhật `roi/train_roi_classifier.py` và bổ sung `roi_experiments/s11_yt17_scale/` (giữ các script + CSV/JSON kết quả, không copy file trọng số nặng `.pt`/`.keras`).
3. **Cập nhật [`06_reports_slides/README.md`](./README.md)** cho phản ánh đúng trạng thái `19 slide`, `PR #40` và ngày chốt `20/12/2026`.
4. **Chạy kiểm chứng toàn vẹn:**
   - Chạy bộ test nhanh ghi trong `03 Sản phẩm/02 Mã nguồn/README.md` (trên workspace gốc để không sinh `__pycache__` trong gói nộp, hoặc dọn sạch `__pycache__` sau khi kiểm tra).
   - Chạy lại script so sánh diff giữa workspace và `Nộp đồ án cuối kỳ/` để chắc chắn không còn tệp log/code quan trọng nào bị thiếu hoặc cũ hơn.

**Tiêu chí xong:** Mọi đường dẫn tệp log/CSV/JSON được nhắc trong Báo cáo, Slide và `bang_truy_vet_so_lieu.md` đều tồn tại thực tế bên trong `Nộp đồ án cuối kỳ/03 Sản phẩm/02 Mã nguồn/`.

---

## PHẦN B — Các việc bắt buộc còn lại (phụ thuộc phần cứng / cả nhóm)

Những hạng mục dưới đây **không thể tạo tự động hoàn toàn trên máy**, nhóm cần phối hợp hoàn tất ngay sau Phần A và trước ngày `23/12/2026`:

1. **Quay Video demo thực tế (`2–5 phút`, Ưu tiên P0 — Vũ Văn Duy phụ trách):**
   - Lưu vào `Nộp đồ án cuối kỳ/03 Sản phẩm/03 Video demo/`.
   - Nội dung quay đồng thời: bo `ESP32-S3-CAM` + `OLED/LED/Buzzer/nút Mute`, màn hình chiếu biển mẫu, và log `Serial/HUD`.
   - Thể hiện đủ: nhận diện đúng các lớp biển, trạng thái nền im lặng không báo nhầm, bấm nút `Mute`, tình huống che tay ống kính `CAMERA BI CHE` (nếu xác nhận đạt), và nêu thẳng 1–2 giới hạn/ca nhầm tiêu biểu.
2. **Quay Video trình bày dự phòng (Vũ Văn Duy phụ trách — nếu nộp theo khung `02 Trình bày/Video trình bày/`):**
   - Nếu không nộp video trình bày riêng thì xóa thư mục trống hoặc ghi rõ `README.txt` để tránh cảm giác thiếu tệp.
3. **Diễn tập đủ 5 thành viên (`≥ 2 lượt bấm giờ`):**
   - Chạy đúng `≤ 10 phút` thuyết trình + `2–3 phút` demo; phong thái tự nhiên không đọc script; test chia sẻ màn hình Fullscreen trên Teams; mỗi thành viên tự ôn kỹ phần hỏi-đáp theo Mục `6.3` của checklist.
4. **Upload trọn bộ lên Google Drive của nhóm trước `23/12/2026`:**
   - Gói `Nộp đồ án cuối kỳ/` đã chốt (`01 Quyển`, `02 Trình bày`, `03 Sản phẩm`).
   - Đảm bảo trên Drive nhóm có đủ **Đề cương chi tiết**, **Kế hoạch thực hiện (`Excel`)** và **Báo cáo tiến độ Tuần 4–8** để lấy trọn `1 điểm` quản lý dự án.
