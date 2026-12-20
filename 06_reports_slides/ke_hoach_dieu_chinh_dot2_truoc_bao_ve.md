# Kế hoạch điều chỉnh Đợt 2 (Chốt cuối trước bảo vệ CE340 — Nhóm 007)

- **Ngày lập:** `20/12/2026` — **Hạn hoàn tất:** trước buổi bảo vệ `23/12/2026`
- **Cơ sở đối chiếu:** Tiếp nối Đợt 1 (6/6 bước đã hoàn tất ở PR #44), đối chiếu toàn bộ gói [`Nộp đồ án cuối kỳ/`](<../N%E1%BB%99p%20%C4%91%E1%BB%93%20%C3%A1n%20cu%E1%BB%91i%20k%E1%BB%B3/>) với [`checklist_tieu_chi_danh_gia_do_an.md`](./checklist_tieu_chi_danh_gia_do_an.md).
- **Phạm vi loại trừ ở lượt này:** Hạng mục **Video demo thực tế (`2–5 phút`)** tại `Nộp đồ án cuối kỳ/03 Sản phẩm/03 Video demo/` và kiểm chứng thực tế nhánh che ống kính `CAMERA BI CHE` sẽ do **Vũ Văn Duy** quay và bổ sung sau.
- **Quy tắc đồng bộ:** Mọi chỉnh sửa Báo cáo và Slide đều thực hiện trên bản gốc trong `06_reports_slides/` trước, sau đó sao chép sang `Nộp đồ án cuối kỳ/` và xuất lại `.pdf` bằng Microsoft Word / PowerPoint để giữ nguyên trường tự động (`TOC`, `SEQ`, `CITATION`).

---

## Tổng quan lộ trình điều chỉnh Đợt 2 (5 bước làm ngay trên máy)

|   Bước   | Hạng mục                                                                                                                                       | Ưu tiên | Ước tính | Trạng thái |
| :---------: | :----------------------------------------------------------------------------------------------------------------------------------------------- | :-------: | :---------: | :----------: |
| **1** | Làm rõ số `1.316 ảnh` thời tiết (test v2) vs `327 ảnh test` (v3) trong Báo cáo & Slide 8, 13                                        |    P1    |  10 phút  |     [x]     |
| **2** | Tinh chỉnh khoảng cách chú thích dưới bảng trên Slide 11                                                                                |    P2    |   5 phút   |     [x]     |
| **3** | Đồng bộ bản gốc sang `Nộp đồ án cuối kỳ/` & xuất lại 2 tệp PDF (`Báo cáo .pdf` và `Slide .pdf`)                           |    P1    |  10 phút  |     [x]     |
| **4** | Sửa lệch số Slide/trạng thái trong `bang_truy_vet_so_lieu.md`, đồng bộ `01_dataset/dataset_summary.md` & cập nhật Mục 7 checklist |  P1–P2  |  10 phút  |     [x]     |
| **5** | Dọn thư mục rỗng `Video trình bày/`, rà đủ hồ sơ quản lý dự án (Tuần 4–8) cho Drive & kiểm tra khớp file cuối              |    P1    |   5 phút   |     [x]     |

---

## PHẦN A — Các bước điều chỉnh thực hiện ngay trên máy

### Bước 1: Chuẩn hóa diễn đạt con số `1.316 ảnh` thời tiết (Dataset v2) vs `327 ảnh test` (Dataset v3)

**Lý do cần sửa:**
Bộ ảnh thời tiết xuất tĩnh `ce340_week6_test_weather.zip` gồm `1.316` ảnh (`= 4 × 329` ảnh test của **Dataset v2**). Trong khi đó, **Dataset v3** có `327` ảnh test (`4 × 327 = 1.308` lượt đánh giá tổng hợp in-memory cho YOLOv8n VR-TSD). Một số câu tóm tắt hiện đang đặt `Dataset v3` cạnh `(1.316 ảnh)` mà không phân biệt v2/v3, dễ bị giảng viên hỏi vặn khi tính nhẩm `1.316 / 4 = 329 ≠ 327`.

**Thao tác cụ thể:**

1. **Trong [`06_reports_slides/Báo cáo Đồ án CE340 Nhóm 007.docx`](<./B%C3%A1o%20c%C3%A1o%20%C4%90%E1%BB%93%20%C3%A1n%20CE340%20Nh%C3%B3m%20007.docx>) — Chương 5, Mục `5.1 Kết luận` (gạch đầu dòng 1):**
   - Cũ: *"...cùng bộ 4 kịch bản thời tiết độc lập (1.316 ảnh) phục vụ đánh giá định lượng minh bạch."*
   - Mới: *"...cùng bộ 4 kịch bản thời tiết độc lập (1.316 ảnh tĩnh từ 329 ảnh test v2 và đánh giá tổng hợp in-memory trên 327 ảnh test v3) phục vụ đánh giá định lượng minh bạch."*
2. **Trong [`06_reports_slides/Slide Báo cáo Đồ án CE340 Nhóm 007.pptx`](<./Slide%20B%C3%A1o%20c%C3%A1o%20%C4%90%E1%BB%93%20%C3%A1n%20CE340%20Nh%C3%B3m%20007.pptx>) — `Slide 8` (gạch đầu dòng cuối bên trái):**
   - Cũ: `Bộ thời tiết (Albumentations): Tạo độc lập 4 kịch bản (1.316 ảnh test) bảo toàn bbox hợp lệ.`
   - Mới: `Bộ thời tiết (Albumentations): Tạo 4 kịch bản (1.316 ảnh từ 329 test v2; test v3 chạy in-memory trên 327 ảnh), bảo toàn bbox hợp lệ.`
3. **Trong [`06_reports_slides/Slide Báo cáo Đồ án CE340 Nhóm 007.pptx`](<./Slide%20B%C3%A1o%20c%C3%A1o%20%C4%90%E1%BB%93%20%C3%A1n%20CE340%20Nh%C3%B3m%20007.pptx>) — `Slide 13` (khung *Kết luận*, gạch đầu dòng 2):**
   - Cũ: `Dataset v3 (3.275 ảnh / 4.177 biển) + 4 bộ test thời tiết (1.316 ảnh) + công cụ truy vết & unit test tự động.`
   - Mới: `Dataset v3 (3.275 ảnh / 4.177 biển) + 4 kịch bản thời tiết (1.316 ảnh v2 / 327 test v3 in-memory) + công cụ truy vết & unit test.`

**Tiêu chí xong:** Không còn câu nào ghép `Dataset v3` trực tiếp với `1.316 ảnh` mà không giải thích rõ v2/v3; không làm tăng số dòng gây tràn khung trên Slide 8 và Slide 13.

---

### Bước 2: Tinh chỉnh khoảng cách bố cục trên Slide 11

**Lý do cần sửa:**
Trên bản PDF hiện tại của Slide 11, dòng chú thích xám ngay dưới bảng so sánh FP32/INT8 (`Số độ chính xác: roi_int8_evidence.py...`) nằm chạm sát viền trên của khung xanh `Kết luận`.

**Thao tác cụ thể:**

1. Mở [`06_reports_slides/Slide Báo cáo Đồ án CE340 Nhóm 007.pptx`](<./Slide%20B%C3%A1o%20c%C3%A1o%20%C4%90%E1%BB%93%20%C3%A1n%20CE340%20Nh%C3%B3m%20007.pptx>), chọn **Slide 11**.
2. Đẩy nhẹ bảng bên trái và hộp chú thích xám lên phía trên khoảng `3–5 mm` (hoặc giảm nhẹ chiều cao khung xanh `Kết luận` phía dưới khoảng `3–4 mm`) để tạo khoảng trắng rõ ràng giữa dòng chú thích và viền hộp `Kết luận`.

**Tiêu chí xong:** Dòng chú thích và khung xanh `Kết luận` trên Slide 11 tách biệt thoáng mắt, không dính viền.

---

### Bước 3: Đồng bộ bản gốc sang `Nộp đồ án cuối kỳ/` & xuất lại 2 tệp PDF

**Thao tác cụ thể:**

1. Sao chép bản đã chỉnh từ `06_reports_slides/` đè sang gói nộp:
   - `06_reports_slides/Báo cáo Đồ án CE340 Nhóm 007.docx` → `Nộp đồ án cuối kỳ/01 Quyển/Word/Báo cáo Đồ án CE340 Nhóm 007.docx`
   - `06_reports_slides/Slide Báo cáo Đồ án CE340 Nhóm 007.pptx` → `Nộp đồ án cuối kỳ/02 Trình bày/Slide/Slide Báo cáo Đồ án CE340 Nhóm 007.pptx`
2. Mở bản Word trong `Nộp đồ án cuối kỳ/01 Quyển/Word/` bằng Microsoft Word (`Update Entire Table` cho Mục lục, Danh mục hình vẽ, Danh mục bảng), lưu lại cả 2 bản `.docx` và xuất mới `Nộp đồ án cuối kỳ/01 Quyển/PDF/Báo cáo Đồ án CE340 Nhóm 007.pdf`.
3. Mở bản PowerPoint trong `Nộp đồ án cuối kỳ/02 Trình bày/Slide/` bằng Microsoft PowerPoint và xuất mới `Nộp đồ án cuối kỳ/02 Trình bày/Slide/Slide Báo cáo Đồ án CE340 Nhóm 007.pdf`.
4. Kiểm tra nhanh bằng mắt sau khi xuất:
   - Báo cáo `.pdf`: vẫn nằm trong khung `30–70 trang` (`~39 trang`), Mục lục khớp 100% số trang, Mục `5.1` hiển thị đúng câu mới không bị vỡ trang.
   - Slide `.pdf`: đủ đúng **`19 trang`**, kiểm tra trực quan Slide 8, Slide 11 và Slide 13 không bị tràn/dính chữ.

**Tiêu chí xong:** Kích thước `.docx`/`.pptx` ở `06_reports_slides/` khớp 100% với `Nộp đồ án cuối kỳ/`; timestamp hai file `.pdf` mới nhất sau lần sửa cuối.

---

### Bước 4: Cập nhật tài liệu truy vết & đồng bộ repo phục vụ Q&A

**Lý do cần sửa:**
Khi vấn đáp, giảng viên có thể yêu cầu share màn hình mở trực tiếp repo và `bang_truy_vet_so_lieu.md`; cần loại bỏ các tham chiếu slide cũ và bản `dataset_summary.md` chưa đồng bộ.

**Thao tác cụ thể:**

1. **Cập nhật [`06_reports_slides/bang_truy_vet_so_lieu.md`](./bang_truy_vet_so_lieu.md):**
   - Mục `1.1`, dòng `Tập kiểm tra ngoài jbfbz`, cột *Trạng thái*: sửa `Phụ lục Q&A Slide 16` → **`Phụ lục Q&A Slide 17`** (vì Slide 16 hiện là 10 lớp QCVN & phân công nhóm).
   - Mục `2`, dòng `Bổ sung Macro-P, Macro-R (ROI) & mAP@0.5:0.95`, cột *Vị trí liên quan*: sửa *"chuẩn bị đồng bộ sang Bảng 4.1, Bảng 4.4 Báo cáo & Slide 10"* → **`đã đồng bộ xong vào Bảng 4.1, Bảng 4.4 Báo cáo & Slide 10`**.
2. **Đồng bộ ngược [`01_dataset/dataset_summary.md`](../01_dataset/dataset_summary.md) từ gói nộp:**
   - Sao chép nội dung phần cảnh báo hạn chế (rò rỉ cảnh Issue #25, mất cân bằng lớp 4 `P.104`/`P.111`, giới hạn kích thước biển ở `imgsz = 160`) từ [`Nộp đồ án cuối kỳ/03 Sản phẩm/01 Dữ liệu/dataset_summary.md`](<../N%E1%BB%99p%20%C4%91%E1%BB%93%20%C3%A1n%20cu%E1%BB%91i%20k%E1%BB%B3/03%20S%E1%BA%A3n%20ph%E1%BA%A9m/01%20D%E1%BB%AF%20li%E1%BB%87u/dataset_summary.md>) về `01_dataset/dataset_summary.md` (thay cho dòng `* Không có.` cũ) và cập nhật luôn bản tương ứng trong `Nộp đồ án cuối kỳ/03 Sản phẩm/02 Mã nguồn/AI_TinyML/01_dataset/dataset_summary.md` nếu cần.
3. **Cập nhật Mục `7` của [`06_reports_slides/checklist_tieu_chi_danh_gia_do_an.md`](./checklist_tieu_chi_danh_gia_do_an.md):**
   - Đánh dấu `[x]` cho 4 đầu việc đã hoàn tất trong ngày `20/12/2026` (xuất lại 2 PDF khớp 19 slide / 39 trang, đồng bộ kịch bản 10 phút, chuẩn hóa 2 trang bìa + Mục 1.5, cập nhật `bang_truy_vet_so_lieu.md`).
   - Giữ `[ ]` cho đúng 3 đầu việc còn lại: Video demo (Duy), diễn tập 5 thành viên, và upload Drive cuối cùng.

**Tiêu chí xong:** Toàn bộ số Slide và đường dẫn trong `bang_truy_vet_so_lieu.md` khớp 100% với bản Slide 19 trang; `dataset_summary.md` thống nhất giữa repo gốc và gói nộp.

---

### Bước 5: Dọn thư mục rỗng & kiểm tra đủ hồ sơ quản lý dự án cho Drive

**Thao tác cụ thể:**

1. **Xử lý thư mục trống `Nộp đồ án cuối kỳ/02 Trình bày/Video trình bày/`:**
   - Nếu nhóm bảo vệ trực tiếp trên Teams và không nộp video thuyết trình quay sẵn, **xóa thư mục rỗng** `Video trình bày/` để gói nộp gọn gàng, tránh hiểu nhầm nộp thiếu file.
   - *(Nếu lớp có yêu cầu nộp video thuyết trình dự phòng thì giữ lại để nhóm quay bổ sung cùng đợt với Video demo).*
2. **Kiểm tra đủ hồ sơ quản lý dự án (`1,0 điểm` — Mục 1 & Mục 5 checklist):**
   - Đối chiếu thư mục Google Drive của nhóm đã có đủ:
     - Đề cương chi tiết.
     - Kế hoạch thực hiện (`Kế hoạch thực hiện Tuần 4–6`, bảng kế hoạch tổng).
     - Đầy đủ Báo cáo tiến độ các tuần (`06_reports_slides/Báo cáo Tuần 4–8 CE340.docx`).
3. **Chạy kiểm tra toàn vẹn lần cuối trên máy:**
   - Kiểm tra đồng bộ kích thước file giữa `06_reports_slides/` và `Nộp đồ án cuối kỳ/`.
   - Đảm bảo không phát sinh thư mục rác (`__pycache__`, `.pytest_cache`, file tạm Word `~$*.docx`) bên trong `Nộp đồ án cuối kỳ/`.

**Tiêu chí xong:** Gói `Nộp đồ án cuối kỳ/` sạch, đồng bộ 100%, chỉ còn chờ duy nhất file Video demo của Duy để đóng gói upload Drive.

---

## PHẦN B — Các bước bàn giao sau & chuẩn bị bảo vệ (`20–23/12/2026`)

|     STT     | Hạng mục                                                                                                                      |                            Phụ trách                            | Ghi chú triển khai                                                                                                                                                                                                                                                                                                                                                                     |
| :----------: | :------------------------------------------------------------------------------------------------------------------------------ | :----------------------------------------------------------------: | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **B1** | **Quay và bổ sung Video demo thực tế (`2–5 phút`)** vào `Nộp đồ án cuối kỳ/03 Sản phẩm/03 Video demo/` |                       **Vũ Văn Duy**                       | Quay đồng thời: bo `ESP32-S3-CAM` + `OLED/LED/còi/nút Mute` + màn hình chiếu biển mẫu + log Serial/HUD. Thể hiện đủ: nhận diện đúng các lớp biển, trạng thái nền im lặng, bấm nút `Mute`, **che tay kín ống kính `≥ 3 s` để kiểm chứng `CAMERA BI CHE`**, và nêu thẳng 1–2 giới hạn/ca nhầm (như clip đường phố `1×`). |
| **B2** | **Diễn tập đủ 5 thành viên (`≥ 2` lượt có bấm giờ)**                                                        |                     **Cả nhóm (5 TV)**                     | Khóa đúng `≤ 10 phút` thuyết trình (Slide 1–15) + `2–3 phút` demo. Lưu ý các slide nhiều nội dung (Slide 3, 4, 5, 11, 12, 13): **không đọc chữ đều đều**, nhìn slide giải thích bằng ý hiểu và di con trỏ chuột chỉ vào bảng/khối đang nói. Kiểm tra share màn hình Fullscreen trên Teams.                                           |
| **B3** | **Chuẩn bị mở sẵn tệp nguồn & ôn bộ Q&A Mục 6.3**                                                                |                     **Cả nhóm (5 TV)**                     | Mở sẵn `bang_truy_vet_so_lieu.md` và các thư mục log (Mục 6.2 checklist). Ôn kỹ công thức `Precision / Recall / F1 / Macro-F1 / mAP@0.5`, lý do giữ `S8` (`27/27`) thay vì Student KD (`24/27`), và trả lời thẳng `Chưa đo` nếu được hỏi về dòng điện (`mA`).                                                                                 |
| **B4** | **Upload trọn bộ gói chốt cuối lên Google Drive của nhóm**                                                        | **Trần Hoàng Hôn** *(sau khi nhận Video demo từ Duy)* | Upload đè gói `Nộp đồ án cuối kỳ/` hoàn chỉnh (đã có Video demo) và kiểm tra quyền chia sẻ + đủ báo cáo tuần trước giờ bảo vệ `23/12/2026`.                                                                                                                                                                                                              |
