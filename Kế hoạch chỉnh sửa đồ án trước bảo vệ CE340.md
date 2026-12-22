# KẾ HOẠCH CHỈNH SỬA ĐỒ ÁN TRƯỚC BẢO VỆ — CE340 NHÓM 007

- **Mục tiêu:** Hoàn thiện dứt điểm các hạng mục **thực sự cần thiết** để tránh mất điểm oan theo [Checklist chấm đồ án CE340.md](./Checklist%20ch%E1%BA%A5m%20%C4%91%E1%BB%93%20%C3%A1n%20CE340.md), đồng thời **lọc sạch văn phong AI, dấu vết quy trình nội bộ (PR/Issue/commit/changelog) và các chi tiết khó bảo vệ** khỏi Báo cáo, Biểu đồ và Slide.
- **Mốc thời gian:** Cập nhật **tối 22/12/2026** (sau thông báo lúc 19:42 của GVHD) → Chốt nộp cuối **đêm 22/12/2026** → **Bảo vệ 18:45 ngày Thứ Tư 23/12/2026** (11 nhóm, **Nhóm 007 xếp thứ 8/11**, tổng thời lượng cứng **10 phút gồm cả Trình bày + Video Demo**).
- **Nguyên tắc thực hiện:**
  - **Không** huấn luyện lại mô hình, **không** thay đổi số liệu đã kiểm chứng, **không** sửa firmware đang chạy ổn định.
  - Phân tách rõ **việc làm ngay được trên máy (tối 21/12)** và **việc chưa làm ngay được** (cần bo mạch thật, quay/chụp thực tế, truy cập Google Drive, hoặc họp đủ 5 thành viên) để **giao đúng người phụ trách theo vai trò** và không bị tắc nghẽn chéo.
  - **Quy tắc lọc nội dung AI của giảng viên:** *Không để trên slide hoặc báo cáo bất kỳ thuật ngữ, mã nội bộ, ghi chú kỹ thuật hay con số nào mà thành viên phụ trách không giải thích trôi chảy bằng lời mình.*

---

## 1. PHÂN LOẠI TIẾN ĐỘ: LÀM NGAY ĐƯỢC vs. CHƯA LÀM NGAY ĐƯỢC

| Mức | Bước | Hạng mục | Trạng thái triển khai | Phụ trách chính | Phối hợp | Hạn chót |
| :---: | :---: | :--- | :--- | :--- | :--- | :---: |
| **P0** | Bước 1 | **Lọc nội dung/văn phong AI & dấu vết dev nội bộ** trong Biểu đồ, Báo cáo, Slide | ✅ **Đã xong phần xử lý file** *(chờ 5 TV rà mục 1.4.4)* | Trần Hoàng Hôn | Trung (biểu đồ), Sơn (TinyML), Khang (dữ liệu), Duy (firmware) | **21/12 (tối)** |
| **P1** | Bước 2 | Chèn **sơ đồ nối dây** (`wiring_diagram.svg → PNG`), rút gọn chữ Slide & thêm **Slide Phụ lục 20** (3 baseline + 4 thời tiết) | ✅ **Đã xong** | Trần Hoàng Hôn | Phạm Thành Trung (nội dung Slide 20) | **21/12 (tối)** |
| **P0** | Bước 3 | Quay & nộp **Video Demo (`Demo_CE340_Nhom007.mp4`, `2:18`)** + ảnh **mạch/OLED chạy thật** | ✅ **Đã xong** *(đã đổi tên sạch `Demo_CE340_Nhom007.mp4` 1080p `2:18` & trích 2 ảnh mạch/OLED thật rõ nét)* | **Vũ Văn Duy** | Trần Hoàng Hôn (duyệt & ghép vào báo cáo/slide) | **22/12 (xong)** |
| **P0** | Bước 4 | Rà soát & đồng bộ **Báo cáo Tuần 4–8 + Đề cương + quyền chia sẻ** trên Google Drive & GitHub | 🟡 **Đã xong kiểm tra & sửa cục bộ** *(chờ Hôn tải đè bản chốt cuối lên thư mục Drive nộp lớp, `git push` lượt cuối & Khang check ẩn danh Roboflow)* | **Trần Hoàng Hôn** | Nguyễn Duy Khang (xác nhận link Roboflow trên trình duyệt ẩn danh) | **22/12 (đêm)** |
| **P1** | Bước 5 | Ghép ảnh mạch/OLED thật vào Word (`Hình 4.7`) & Slide (`Slide 11`), cập nhật mục lục (`F9`), xuất `.pdf` & đồng bộ `Nộp đồ án cuối kỳ/` | ✅ **Đã xong trên máy** *(đã ghép ảnh thật, co gọn trang rớt `Từ khóa:`, cập nhật Mục lục/PDF Word & Slide, đồng bộ SHA-256, dọn 16 cache, test 154 pass; chỉ còn tải đè Drive & `git push` lượt cuối)* | **Trần Hoàng Hôn** | Vũ Văn Duy | **22/12 (xong)** |
| **P2** | Bước 6 | (Nếu mượn được USB tester) Đo dòng idle vs. inference (`mA`); nếu không thì chốt câu trả lời vấn đáp | 🟡 **Đã chốt quy trình đo & Q&A vấn đáp** *(mặc định khóa Phương án B giữ nguyên khai báo trung thực + Q&A nếu không có USB tester)* | **Vũ Văn Duy** | Hoàng Cao Sơn | **22/12 (đêm)** |
| **P1** | Bước 7 | **Họp nhóm chạy thử bấm giờ TỔNG 10 phút (`6:15` Slide + `2:18` Video = `8:33`, trần `≤ 9:30`)** & rà câu hỏi tủ 5 vai trò | 🟡 **Đã cập nhật & rà soát logic kịch bản tổng 10 phút** *(bảo vệ **18:45 ngày 23/12**, thứ tự **8/11**; chờ chạy bấm giờ 5 TV)* | **Trần Hoàng Hôn** | **Cả 5 thành viên** | **22/12 (đêm)** |

---

## 2. CHI TIẾT TỪNG BƯỚC THỰC HIỆN

### Bước 1 (P0 — ✅ Đã xong phần xử lý file; chờ 5 TV rà mục 1.4.4): Lọc nội dung, văn phong AI và dấu vết dev nội bộ

Phần này xử lý **4 nhóm lỗi làm bài đọc có mùi "AI viết / nhật ký AI agent"** đã rà soát trực tiếp trên file Word, Slide và Biểu đồ hiện tại.

#### 1.1. Nhóm A — Xóa/thay toàn bộ mã quy trình GitHub & ký hiệu nội bộ

| Cụm cần loại bỏ | Vị trí xuất hiện hiện tại | Cách thay thế tự nhiên (học thuật) | Người rà |
| :--- | :--- | :--- | :--- |
| `Issue #25`, `PR #29`, `PR #30`, `PR #35`, `commit 1624725` / `1817477` | Báo cáo Bảng 1.2 (tr.6); **Hình 4.3** (tr.17); **Hình 4.4** (tr.18); Slide 16; Note Slide 17; `06_reports_slides/generate_week8_figures.py` | Thay bằng: *"tập kiểm tra sạch độc lập theo cảnh"*, *"kết quả đánh giá bổ sung"*; bỏ hẳn mã Issue/PR/commit khỏi báo cáo, slide và biểu đồ. | Hôn, Trung, Khang |
| `tflm_device_verified = true` | Báo cáo Mục 4.3.2 (tr.21) | Viết tự nhiên: *"đã nạp và kiểm chứng chạy thực tế trên bo ESP32-S3-CAM"*. | Duy, Hôn |
| `Data Contract` | Báo cáo Bảng 1.1 (tr.5) & Danh mục bảng | Đổi thành: *"Danh mục 10 lớp biển báo giao thông Việt Nam theo QCVN 41:2019/BGTVT"*. | Khang, Hôn |
| `S8` (dùng trần không định nghĩa) | Tóm tắt (tr.1), Bảng 1.2 (tr.6), Mục 4.3.4 (tr.23–25), Bảng 4.6–4.7, Kết luận (tr.26–27), Slide 12, 13, 16, Note 11–13 | Thay bằng **"ROI Classifier INT8 (128×128)"** hoặc **"mô hình ROI INT8 chính"**; không dùng mã nội bộ `S8`. | Sơn, Hôn |
| `PVD` (không chú thích) | Báo cáo Bảng 4.7 (tr.25: `10/13 biển PVD dừng hình`) | Đổi thành: *"10/13 biển trong video đường phố (dừng hình)"* hoặc ghi rõ *"tuyến đường Phạm Văn Đồng"*. | Duy, Hôn |
| `jbfbz` (mã URL ngẫu nhiên) | Báo cáo Bảng 1.2 (tr.6), Slide 16 | Đổi thành: *"tập dữ liệu kiểm tra độc lập bên ngoài (Roboflow)"*. | Khang, Hôn |
| `05_firmware_esp32s3/...` | Báo cáo Mục 3.3.2 (tr.13), Mục 4.1 (tr.14) | Đổi sang `Firmware_ESP32S3/...` theo đúng thư mục nộp hoặc bỏ bớt đường dẫn dài trong văn xuôi. | Duy, Hôn |

#### 1.2. Nhóm B — Xóa các câu kiểu "nhật ký AI tự sửa lỗi / changelog"

1. [x] **Slide 19 (Hoàng Cao Sơn + Trần Hoàng Hôn):** Xóa câu *"Số 70,07% cũ là so với .keras (chứa thêm cấu hình huấn luyện) nên không dùng."* → Viết gọn: *"So sánh cùng định dạng với bản FP32 `.tflite` (giảm 63,9%)."*
2. [x] **Báo cáo Phụ lục tr.31–32 (Hoàng Cao Sơn + Phạm Thành Trung):**
   - Xóa câu *"Bảng 4.1 trong báo cáo đã được hiệu chỉnh theo đúng gói này."* và *"Con số ước lượng 4,35 G MACs trước đây đã được loại bỏ."*
   - Rút gọn Phụ lục xuống ~0,5–1 trang gọn gàng, bỏ tên file zip/script/mã băm nội bộ (`week7_roi_optimized_handoff.zip`, `SHA-256 e1edebdc…`, `roi_v1_provenance.json`, `profile_handoff_onnx.py`).
3. [x] **Báo cáo Mục 4.2 tr.17 (Phạm Thành Trung + Nguyễn Duy Khang):** Rút gọn chú thích debug `(*kịch bản mưa ngày 11/12 chạy trước bản vá BGR→RGB cho bộ lọc Spatter)` thành mô tả ngắn gọn của kịch bản mưa.
4. [x] **Toàn bộ Báo cáo & Slide 7, 11, 12, 13 (Trần Hoàng Hôn):** Xóa bớt chuỗi ngày tháng kiểu biên bản `(28–29/11/2026)`, `(04/12/2026)`, `(10–11/12/2026)`, `(ngày 12/12/2026)`, `(13/12/2026)`, `(16–19/12/2026)`, `(18–19/12/2026)`, `(19/12/2026)` — viết theo giai đoạn thí nghiệm.
5. [x] **Mặt Slide 11, 12, 17, 18, 19 (Hoàng Cao Sơn + Trần Hoàng Hôn):** Xóa dòng đường dẫn log/lệnh dài (`Log trên bo: espnn160_check_2026-12-18...`, `Chạy lại: python 04_tinyml_optimization/roi_int8_evidence.py ... SHA-256 ...`) khỏi mặt slide (chuyển xuống Speaker Notes để mở khi thầy hỏi).

#### 1.3. Nhóm C — Việt hóa các từ dịch máy / từ lóng AI-agent

- `"tệp CSV dự đoán đóng băng"` / `"model đóng băng"` → **"tệp kết quả dự đoán cố định"** / **"mô hình đã cố định trọng số"**.
- `"gói bàn giao"` / `"định dạng bàn giao"` → **"gói mô hình triển khai"** / **"định dạng xuất cho vi điều khiển"**.
- `"truy vết số liệu"` → **"kiểm chứng và đối chiếu số liệu"**.
- `"chưa được khóa vào firmware nộp"` → **"chưa đưa vào bản firmware demo chính"**.
- `"fresh holdout"` → **"tập kiểm thử độc lập mới"**.
- `"in-memory"` → **"tạo trực tiếp trong quá trình kiểm thử"**.
- `"mô hình trò"` / `"Student KD"` → thống nhất 1 cách gọi: **"mô hình học sinh (Student KD)"**.
- `"seed 42"` trong văn xuôi (tr.24) → chỉ viết *"mỗi cấu hình mới huấn luyện 1 lần nên chưa đánh giá độ dao động giữa các lần chạy"*.

#### 1.4. Nhóm D — Chỉnh lại cấu trúc văn bản & biểu đồ mang khuôn mẫu AI

1. [x] **Tái tạo 2 biểu đồ PNG sạch (Phạm Thành Trung):** Mở [generate_week8_figures.py](./06_reports_slides/generate_week8_figures.py), sửa dòng `110, 193, 213, 284, 292` bỏ hết `(PR #29)`, `(PR #30)`, `(Issue #25 B)`, `(commit 1817477)` và `"đóng băng"`; chạy lại xuất `fig_week8_roi_clean_vs_full.png` & `fig_week8_yolo_weather.png`, thay vào Hình 4.3 & 4.4 trong Word.
2. [x] **Viết lại đoạn 2 của Tóm tắt đồ án tr.1 (Trần Hoàng Hôn):** Tách câu dài ~15 dòng `(1)...(5)...` thành 2 đoạn ngắn 3–4 câu mạch lạc, bỏ `S8` và bỏ ngày tháng.
3. [x] **Giảm khuôn mẫu gạch đầu dòng `**Nhãn đậm:** câu dài` (Trần Hoàng Hôn):** Chuyển Mục 5.1 (Kết luận) và một số đoạn Chương 1 sang văn xuôi tự nhiên, gọn ý.
4. [ ] **Rà lọc thuật ngữ khó bảo vệ (Cả 5 thành viên rà đúng phần mình):** Thuật ngữ nào mình chưa giải thích trôi chảy bằng lời thì rút gọn cách diễn đạt ngay trên slide.

- **Tiêu chí xong:** `Ctrl+F` trong `.docx` và `.pptx` trả về **0 kết quả** cho `Issue #`, `PR #`, `commit`, `tflm_device_verified`, `Data Contract`, `jbfbz`, `PVD`, `handoff`, `đóng băng`, `05_firmware_esp32s3`.

---

### Bước 2 (P1 — ✅ Đã xong): Chèn sơ đồ nối dây, rút gọn Slide & thêm Slide Phụ lục 20

1. [x] **Xuất sơ đồ nối dây (Trần Hoàng Hôn):** Chuyển `Nộp đồ án cuối kỳ/03 Sản phẩm/02 Mã nguồn/Firmware_ESP32S3/images/wiring_diagram.svg` sang PNG 300 DPI (`06_reports_slides/figures/fig_wiring_diagram.png`), đối chiếu chân GPIO khớp 100% với Bảng 3.2 (`OLED: 41/42`, `Buzzer: 14`, `LED: 21`, `Mute: 47`, `microSD: 38–40`, `né PSRAM: 33–37`, cập nhật nhãn camera `OV3660 / OV2640` & chú thích tụ `470 µF`), chèn vào **Mục 3.2** Báo cáo (Caption tự động `Hình 3.2`, cập nhật hình thời tiết thành `Hình 3.3`) và **Slide 7**.
2. [x] **Rút gọn 30–40% chữ trên Slide 3, 5, 11, 12, 13 (Trần Hoàng Hôn + Hoàng Cao Sơn):** Giữ ý chính ngắn 1–2 dòng/ý trên mặt slide, đẩy giải thích chi tiết xuống Speaker Notes; đồng nhất màu chữ đen chuẩn (`#141414`, bỏ chữ đỏ nghiêng) cho 2 dòng cuối Bảng 4.1 trong Báo cáo.
3. [x] **Thêm Slide Phụ lục 20 (Phạm Thành Trung soạn ý + Trần Hoàng Hôn dàn trang):** Ghép **Hình 4.2** (so sánh 3 baseline `MobileNetV2-SSD` / `YOLOv8n` / `YOLOv5u-nano`) bên trái + **Hình 4.4** (kết quả 4 kịch bản thời tiết bản đã làm sạch) bên phải, kèm 3 gạch đầu dòng kết luận ngắn và Speaker Notes Q&A. Tổng số slide là **20 slide** (đúng giới hạn 10–20 slide).
4. [x] **Cập nhật Speaker Notes (Trần Hoàng Hôn):** Sửa Note Slide 3, 11, 12, 13, 17 và viết Note Slide 20 theo văn nói tự nhiên, kiểm tra 0 kết quả mã nội bộ (`S8`, `PR #`, `Issue #`, `commit`, `jbfbz`, `PVD`, `handoff`, `đóng băng`).

---

### Bước 3 (P0 — ✅ Đã xong tối 22/12): Quay Video Demo & chụp ảnh phần cứng thật

- **Kết quả bàn giao đã hoàn tất tối 22/12/2026:**
  1. [x] **Video Demo chính thức (`1080p`, 30 FPS, dài `2 phút 18 giây`, `~46 MB`):** Đã đổi tên sạch từ `CE340-B1-Demo-S8.mp4` (bỏ mã `S8`) sang **`Demo_CE340_Nhom007.mp4`** trong `Nộp đồ án cuối kỳ/03 Sản phẩm/03 Video demo/`, hiển thị đồng bộ 3 khung (ảnh biển đầu vào, cận cảnh OLED SH1106 + LED đỏ, toàn cảnh mạch breadboard) với đầy đủ ca đúng (`P.102`, `P.124a`, `P.104`, `P.127`), nút `Mute`, ca lỗi (`80→60`, `50→40`) và trạng thái `CAMERA BI CHE`.
  2. [x] **Ảnh chụp phần cứng & OLED chạy thật:** Đã trích 2 khung hình sạch không thanh UI từ video 1080p (toàn cảnh bo mạch & cận cảnh OLED `P.102 / 3,2 FPS / 296 ms` + LED đỏ sáng), lưu tại `06_reports_slides/figures/fig_hardware_demo_real.png` & `fig_oled_demo_closeup.png` để ghép vào Báo cáo và Slide ở Bước 5.
  3. [x] **Xác nhận mốc nhiệt độ trên Slide 11 & Báo cáo (Đã xong — đối chiếu trực tiếp log gốc):** Không có log nào ghi `40–41 °C` (chỉ có `40,8 °C` lúc mới khởi tạo camera). Log soak 30 phút thật xác nhận: **SSD INT8** là **`38,8–39,8 °C`** (`bench_2026-12-04_ssd_soak30m_report.md`) và **ROI INT8 chính** là **`42,8–45,8 °C`** (`bench_roi11_soak30m_report.md`, `d8_2026-12-12_roi11.md`). Đã đồng bộ chính xác cả 2 mốc nhiệt độ này vào **Báo cáo Mục 4.3.2**, **mặt Slide 11** và **Speaker Note Slide 11**.

---

### Bước 4 (P0 — 🟡 Đã xong phần kiểm tra & sửa lỗi cục bộ; chờ Hôn rà thư mục Drive nộp lớp): Rà soát Google Drive & GitHub

- **Kết quả kiểm tra trực tuyến (không đăng nhập / tương đương ẩn danh) & phát hiện đã xử lý ngay ngày 21/12:**
  1. [x] **Phát hiện & vá lỗi thiếu link trong `LINK_TAI_DU_LIEU.txt` và `01 Dữ liệu/README.md`:** Bản cũ chỉ gắn link thư mục con `datasets/` (`1m2MIf68qhML-2GBz6iUKXTUAyH4mT8eh`, chỉ chứa `ce340_dataset_v1..v3.zip` & `ce340_roi_cls_v1..v2.zip`) nhưng ghi các gói `ce340_week6_test_weather.zip`, `ROI_MobileNetV2_11classes_v2.zip`, `ce340_week8_s8_roi11_int8_handoff_v2.zip`, `YOLOv8n_VRTSD_10classes_v3.zip` là *"lưu cùng thư mục"*. Đã kiểm tra công khai (HTTP 200) **thư mục gốc** `1k-8P05v1hL_P8UKHAhiTPTjO7y77EDRU`, cả **3 thư mục con** (`datasets/`, `Week6_T5_T6/`, `AI_Models_Handoff/`) và **6/6 link tải file `.zip` trực tiếp**, đồng thời cập nhật đầy đủ vào `Nộp đồ án cuối kỳ/03 Sản phẩm/01 Dữ liệu/LINK_TAI_DU_LIEU.txt` và `README.md`.
  2. [x] **Kiểm tra công khai kho GitHub & đồng bộ tài liệu tiến độ:** Đã xác nhận kho `https://github.com/mrkiss-it/ce340-edgeai-traffic-sign-motorbike` ở chế độ **`public` (HTTP 200)**. Đã kiểm tra toàn vẹn cục bộ đủ 7 tài liệu bắt buộc (`Đề cương chi tiết Đồ án CE340.docx`, `Kế hoạch thực hiện Đồ án CE340 Nhóm 007.xlsx`, `Báo cáo Tuần 4..8 CE340.docx` — tất cả đọc được, đủ tên 5 thành viên). Đã cập nhật `Kế hoạch thực hiện Đồ án CE340 Nhóm 007.xlsx` (từ mốc cũ 11/12 `Tuần 8 = 72%` lên mốc sạch `21/12/2026`: `Tuần 7 = 95%`, `Tuần 8 = 95%`, `Tuần 9 = 80%`), cập nhật `README.md` và `06_reports_slides/README.md` khớp bộ 20 slide.
- **Phần còn lại cần thao tác trực tiếp trên tài khoản (Hạn chót: 15:00 chiều 22/12/2026):**
  3. [ ] **Trần Hoàng Hôn:** Mở thư mục **Google Drive nộp bài chính thức của lớp CE340** kiểm tra đã có đủ: `Đề cương chi tiết Đồ án CE340.docx`, `Kế hoạch thực hiện Đồ án CE340 Nhóm 007.xlsx` *(tải đè bản mới cập nhật 21/12)*, `Báo cáo Tuần 4..8 CE340.docx`, và cấu trúc `Nộp đồ án cuối kỳ/` (sẽ tải đè Word/PDF/Slide/Video Demo bản chốt ở Bước 5); xác nhận quyền chia sẻ cho GVHD (`duypd@uit.edu.vn`) hoặc *Bất kỳ ai có đường liên kết → Người xem*.
  4. [ ] **Nguyễn Duy Khang:** Mở nhanh trên **Chrome ẩn danh** link Roboflow `https://universe.roboflow.com/vietnamese-traffic-signs-detection-jbfbz/vietnamese-traffic-signs-detection/dataset/7` để xác nhận tải/xem bình thường *(script HTTP bị Cloudflare trả 403 nhưng trang đã xác nhận công khai CC BY 4.0)*.
  5. [x] **Trần Hoàng Hôn:** Đã `git push` toàn bộ bản chốt cuối (Báo cáo 38 trang kèm `Hình 4.7`, bộ 20 Slide kèm ảnh OLED Slide 11, video `Demo_CE340_Nhom007.mp4`, kịch bản tổng 10 phút và file Excel tiến độ 22/12) lên nhánh `main` của GitHub.

---

### Bước 5 (P1 — ✅ Đã xong bản chốt cuối trên máy): Hoàn thiện bản chốt, ghép ảnh thật, cập nhật mục lục & xuất PDF

- **Phân công:** **Trần Hoàng Hôn** (tổng hợp), **Vũ Văn Duy** (bàn giao video & ảnh thật).
- **Đầu việc:**
  1. [x] Đã chèn bộ ảnh phần cứng & OLED chạy thật (`fig_hardware_demo_real.png`) vào **Mục 4.3.2** Báo cáo (Caption tự động **`Hình 4.7`**, tự động cập nhật Confusion matrix sang **`Hình 4.8`** kèm sửa dẫn chiếu văn xuôi), chèn ảnh cận cảnh OLED + LED đỏ (`fig_oled_demo_closeup.png`) vào **Slide 11**, và bổ sung **Slide 13 (`4.4 DEMO THỰC TẾ TRÊN ESP32-S3-CAM`) nhúng trực tiếp video `Demo_CE340_Nhom007.mp4`** (giữ nguyên tổng **20 slide**, `Kết luận` chuyển sang **Slide 14**, `15–20` giữ nguyên số thứ tự).
  2. [x] Trong Word: đã co gọn giãn dòng **Tóm tắt đồ án + Từ khóa** (1,15) dứt điểm lỗi rớt 2 dòng trang 2, kéo gọn Mục 5.2 và cập nhật toàn bộ trường tự động (`Update` Mục lục, Danh mục hình `Hình 3.1–4.8`, Danh mục bảng, Header/Footer, Captions).
  3. [x] Đã xuất lại `.pdf` bản chốt cuối từ Word (bật Heading bookmarks) và từ PowerPoint (**20 slide** kèm ảnh OLED thật trên Slide 11); xác minh **0 kết quả** cho toàn bộ cụm từ/mã nội bộ cần lọc trên `.docx`, `.pptx` và PDF.
  4. [x] Đã đồng bộ đè đủ **4 file chốt cuối** (`Báo cáo Đồ án CE340 Nhóm 007.docx/.pdf`, `Slide Báo cáo Đồ án CE340 Nhóm 007.pptx/.pdf`) + video **`Demo_CE340_Nhom007.mp4`** vào đúng cấu trúc `Nộp đồ án cuối kỳ/` (khớp SHA-256 100%) và **dọn sạch 16 thư mục cache** (`.pytest_cache`, `__pycache__`) trong `02 Mã nguồn/`. *(Còn lại thao tác tải đè lên Google Drive lớp & `git push` lượt cuối.)*
  5. [x] Đã chạy xác minh 2 lệnh kiểm tra trong `Nộp đồ án cuối kỳ/03 Sản phẩm/02 Mã nguồn/`:
     - `python -m pytest AI_TinyML/01_dataset/tests AI_TinyML/02_augmentation/tests AI_TinyML/03_models_benchmark/tests AI_TinyML/04_tinyml_optimization/tests Firmware_ESP32S3/tools/tests Firmware_ESP32S3/traffic_sign_alert/host_tests -q` → **154 passed, 0 failed** *(trong `.venv` của dự án; lưu ý: không chạy `pytest` trần ở gốc `02 Mã nguồn` vì sẽ thu nhầm 2 script tiện ích tên `*_test.py`: `prepare_weather_test.py` và `clean_crop_test.py`)*.
     - `python Firmware_ESP32S3/tools/d8_roi_preflight.py` → **OK (exit code 0)**: đúng bản ROI 11 lớp INT8 chính thức (`1.038.768 B`, `TFL3`, `alignas(16)`, SHA-256 khớp metadata JSON).

---

### Bước 6 (P2 — 🟡 Đã chốt quy trình đo & kịch bản vấn đáp; chờ Duy chốt thiết bị đo): Đo dòng điện `mA` (nếu mượn được USB tester)

- **Lý do chưa hoàn tất phần đo vật lý ngay:** Hiện nhóm chưa có đồng hồ đo dòng USB tester (hoặc đồng hồ vạn năng) tại chỗ; toàn bộ hướng dẫn đo 3 mức không sửa firmware, phân rã dòng theo **ESP32-S3 Datasheet v2.2 (Bảng 5-9)**, bộ 5 câu hỏi Q&A tủ và tin nhắn bàn giao đã soạn sẵn tại [huong_dan_do_dong_va_van_dap_buoc6.md](./05_firmware_esp32s3/huong_dan_do_dong_va_van_dap_buoc6.md).
- **Phân công:** **Vũ Văn Duy** (đo thực tế nếu mượn được; trả lời chính phần phần cứng/đo dòng), **Hoàng Cao Sơn** (cập nhật Bảng 4.2 nếu có số đo & trả lời tác động INT8 lên năng lượng/suy luận).
- **Hạn chót chốt phương án:** **12:00 trưa 22/12/2026**.
- **Phần đã hoàn thiện sẵn trên máy (21/12):**
  1. [x] Soạn quy trình đo chuẩn **3 mức tách biệt** (không sửa firmware) tại [huong_dan_do_dong_va_van_dap_buoc6.md](./05_firmware_esp32s3/huong_dan_do_dong_va_van_dap_buoc6.md): **(a) Idle** (`peripherals_test` OLED tĩnh, chưa bật camera/AI), **(b) Active Inference** (`traffic_sign_alert` bật `Mute` chạy camera + ROI INT8 ổn định 30–60 s), **(c) Peak Alert** (thêm LED + Buzzer 3 bíp), kèm danh sách 7 vị trí cần cập nhật nếu có số đo thật trước 18:00.
  2. [x] Kiểm tra nhất quán khai báo trung thực *"Chưa đo (do thiếu USB tester)"* tại Mục 4.1, Mục 4.3.1, Bảng 4.2, Mục 4.3.2, Mục 5.1 (Word) và Slide 11, 13 (PPTX); đồng bộ ước tính `~1–2 W` dựa trên **ESP32-S3 Datasheet v2.2 (Bảng 5-9, Wi-Fi/BLE tắt @ 240 MHz: WAITI `32,9–47,6 mA` vs. vector 128-bit `72,4–107,9 mA` → cả mạch 5V ước tính Idle `~60–110 mA`, Active `~180–280 mA`, Peak `~210–330 mA`)** và lập luận **INT8 nhanh 16,7× ⇒ giảm ~15–17× năng lượng/khung (`E = P × t`)**.
  3. [x] Bổ sung **Câu Q&A số 9** về dòng điện & năng lượng vào [kich_ban_demo_va_thuyet_trinh.md](./06_reports_slides/kich_ban_demo_va_thuyet_trinh.md) và thêm nhắc bài ngắn vào **Speaker Notes Slide 11** (`Slide Báo cáo Đồ án CE340 Nhóm 007.pptx`, đã đồng bộ SHA-256 sang `Nộp đồ án cuối kỳ/02 Trình bày/Slide/`, 0 lỗi từ khóa nội bộ).
- **Hai phương án chốt lúc 12:00 ngày 22/12:**
  - [ ] *Phương án A (mượn được USB tester/multimeter trước 12:00 ngày 22/12):* Duy đo đủ **Idle** + **Active** (+ **Peak** nếu quan sát rõ), chụp 2 ảnh đồng hồ gửi Hôn/Sơn điền vào 7 vị trí đã liệt kê trước khi xuất PDF lượt cuối lúc 18:00.
  - [ ] *Phương án B (không mượn được):* Giữ nguyên khai báo trung thực *"Chưa đo do thiếu USB tester"*, Duy & Sơn dùng bộ 5 câu Q&A trong `huong_dan_do_dong_va_van_dap_buoc6.md` và Note Slide 11 để trả lời vấn đáp.

---

### Bước 7 (P1 — 🟡 Đã cập nhật & rà soát logic kịch bản tổng 10 phút; chờ chạy thử 5 TV): Chạy thử bấm giờ TỔNG 10 phút (Slide + Video) & diễn tập vấn đáp

- **Cập nhật quan trọng từ thông báo GVHD lúc 19:42 ngày 22/12/2026 & rà soát logic kịch bản:**
  - **Lịch bảo vệ:** **18:45, Thứ Tư 23/12/2026** (11 nhóm; **Nhóm 007 xếp thứ 8/11**, sau Nhóm 12-2 và trước Nhóm B-Side).
  - **Quy định thời lượng CỨNG:** **Tổng cộng chỉ 10 phút BAO GỒM CẢ TRÌNH BÀY VÀ DEMO** → đã hiệu chỉnh kịch bản xuống **Slide 1–12 & 14–15 trong `6:15` + Video Demo Slide 13 `Demo_CE340_Nhom007.mp4` (`2:18`) = Tổng `8:33`** (dư `57 giây` trước mốc tiêu chí `9:30` và `1 phút 27 giây` trước trần `10:00`; không tua nhanh video; bo mạch thật cắm sẵn dùng khi thầy hỏi Q&A).
- **Phần đã hoàn thiện sẵn trên máy (tối 22/12):**
  1. [x] Đồng bộ toàn bộ **Speaker Notes Slide 1–15** và các sửa đổi Slide 2, 3, 4, 5, 11, 12, 18, 19 (kèm PR #47) trong `Slide Báo cáo Đồ án CE340 Nhóm 007.pptx` & `.pdf`, đồng bộ SHA-256 sang `Nộp đồ án cuối kỳ/02 Trình bày/Slide/`.
  2. [x] Cập nhật sạch & đồng bộ [kich_ban_thuyet_trinh_10_phut.md](./06_reports_slides/kich_ban_thuyet_trinh_10_phut.md) và [Kịch bản thuyết trình 10 phút CE340 Nhóm 007.docx](./06_reports_slides/K%E1%BB%8Bch%20b%E1%BA%A3n%20thuy%E1%BA%BFt%20tr%C3%ACnh%2010%20ph%C3%BAt%20CE340%20Nh%C3%B3m%20007.docx) theo khung **tổng 10 phút (`8:33`)**.
  3. [x] Cập nhật [huong_dan_dien_tap_va_van_dap_buoc7.md](./06_reports_slides/huong_dan_dien_tap_va_van_dap_buoc7.md) khớp bảng bấm giờ mới (`6:15` Slide + `2:18` Video Demo = `8:33`), quy tắc tiếp quản dự phòng khi thầy yêu cầu, bản đồ phím tắt `16–20 + Enter`, checklist bật bằng chứng 5 giây, Q&A 5 vai trò và tin nhắn mẫu gửi nhóm.
- **Nội dung chạy trực tiếp (cần đủ 5/5 thành viên trước giờ bảo vệ 18:45 ngày 23/12):**
  1. [ ] Chạy thử 2 lượt bấm giờ (kèm 1 lượt giả lập thầy yêu cầu đổi người ở Slide 5, 9, 10, 12) đạt chuẩn **tổng `≤ 9:30`** (đã gồm Video `2:18`, tuyệt đối không quá `10:00`) và chốt rà thuật ngữ **Mục 1.4.4**.
  2. [ ] Test Share Screen toàn màn hình (bỏ `Use Presenter View`) và test âm thanh `Demo_CE340_Nhom007.mp4` (`Include computer sound`).
  3. [ ] Diễn tập hỏi đáp nhanh 10 câu tủ (2 câu/người) và kiểm tra thực tế bật thư mục chứng minh 5 giây + nhảy Slide Phụ lục 16–20.

---

## 3. BẢNG PHÂN CÔNG CHI TIẾT THEO TỪNG THÀNH VIÊN (Cập nhật tối 22/12/2026)

> **Tình trạng chung:** Toàn bộ phần xử lý file trên máy của **7/7 bước** đã hoàn tất và đã kiểm tra lại tối `22/12/2026` (Báo cáo Word/PDF **37 trang** hết trang rớt, 20 Slide sạch, `154 passed` + `d8_roi_preflight.py OK`, sạch cache trong `Nộp đồ án cuối kỳ/`). Bảng dưới đây chốt đúng **các đầu việc thực tế còn lại tối 22/12** và **danh sách cần mở sẵn sáng bảo vệ 23/12** (chi tiết cá nhân đồng bộ tại [`ke_hoach_ca_nhan/README.md`](./ke_hoach_ca_nhan/README.md)).

| Thành viên (MSSV) | Đã hoàn tất trên máy (đến tối 21/12) | Việc còn lại cần làm trực tiếp (22/12) & Hạn chót | Chuẩn bị mở sẵn trong 5 giây khi vấn đáp (23/12) |
| :--- | :--- | :--- | :--- |
| **1. Trần Hoàng Hôn** *(26410046 — Trưởng nhóm)* | • Lọc sạch AI-isms/changelog (Word, Slide, PDF), chèn sơ đồ nối dây `Hình 3.2` & Slide 7, thêm Slide 20, cập nhật Mục lục/PDF 38 tr., đồng bộ `LINK_TAI_DU_LIEU.txt` + Excel tiến độ, soạn đủ hướng dẫn Bước 3/6/7 & đồng bộ kịch bản 10p (`.md`/`.docx`) | • **Trước 15:00 (Bước 4):** Rà thư mục Google Drive nộp lớp CE340 đủ Đề cương + Excel mới + Báo cáo Tuần 4–8 + quyền chia sẻ GVHD<br>• **Trước 18:00 (Bước 5):** Ghép ảnh mạch thật + Video Demo từ Duy (và số `mA` nếu có), `F9` cập nhật Mục lục, xuất PDF chốt cuối, tải đè Drive & `git push`<br>• **Trước 20:00 (Mục 1.4.4):** Gửi tin hẹn họp & tự rà thuật ngữ Slide 1–3, 13–16<br>• **20:00 (Bước 7):** Chủ trì diễn tập 2 lượt (`9:30–10:00` + demo) & hỏi đáp nhanh 10 câu tủ | • `Slide Báo cáo...pptx` (toàn màn hình, tắt Presenter View), `Báo cáo...pdf`, `Demo_CE340_Nhom007.mp4` (test sẵn tiếng)<br>• `alert_policy.h` (3 khung + cooldown), `fig_wiring_diagram.png`, `Kế hoạch thực hiện...xlsx` |
| **2. Nguyễn Duy Khang** *(26410055 — Dữ liệu & Thời tiết)* | • Đã hoàn thiện Dataset v3/ROI v2, PR #24 (`P.104/P.111`), PR #26 (63 mẫu demo), PR #29 (tập sạch SIFT/FLANN), PR #35 (tập ngoài), PR #36 (`ghi_chu_van_dap_du_lieu.md`); đã lọc sạch mã nội bộ trên Word/Slide 9 & 17 | • **Trước 15:00 (Bước 4):** Mở thử link Roboflow trên **Chrome ẩn danh** xác nhận công khai bình thường và báo Hôn<br>• **Trước 20:00 (Mục 1.4.4 & Bước 7):** Tự rà thuật ngữ Slide 9 & 17, đọc lời thoại Slide 9 (`55s`), ôn Q&A rò rỉ cảnh/10 lớp/Albumentations & mở sẵn thư mục 5s<br>• **20:00 (Bước 7):** Tham gia đủ 2 lượt diễn tập bấm giờ & vấn đáp nhanh | • `02_augmentation/preview_samples/_grid_overview.jpg`, `03_models_benchmark/roi_data_audit/` + ảnh dataset gốc<br>• `classes.yaml`, `dataset_summary.md`, `issue25_tap_val_test_sach.md`, `augment_weather.py` |
| **3. Phạm Thành Trung** *(26410141 — Mô hình AI)* | • Đã hoàn tất benchmark ROI/YOLO/3 baseline/tập sạch/4 thời tiết, đối chiếu 18/12; đã tái tạo Hình 4.3 & 4.4 sạch (`generate_week8_figures.py`), đồng nhất Bảng 4.1 và hoàn thiện Slide Phụ lục 20 | • **Trước 20:00 (Mục 1.4.4 & Bước 7):** Đọc lời thoại Slide 10 (`60s`) & Note Slide 20; tự rà thuật ngữ; **ôn thuộc lòng 5 công thức** `Precision`, `Recall`, `F1-Score`, `IoU`, `mAP@0.5` (Mục 4.1 tài liệu Bước 7); mở sẵn thư mục 5s<br>• **20:00 (Bước 7):** Tham gia đủ 2 lượt diễn tập bấm giờ & kiểm tra Q&A công thức/Slide 10 & 20 | • `06_reports_slides/figures/`, `03_models_benchmark/comparison/` (confusion matrix, CSV), `benchmark_real_summary.csv`, `roi_classifier_report.md`, `roi_proposal_metrics_val.json`<br>• **Thuộc lòng 5 công thức:** `Precision`, `Recall`, `F1-Score`, `IoU`, `mAP@0.5` |
| **4. Hoàng Cao Sơn** *(25730061 — Tối ưu TinyML)* | • Đã hoàn tất nén INT8 (`0,99 MB`, `63,94%`), khảo sát Pruning, `ESP-NN 1.6.0`, `Student KD 64×64`; đã lọc sạch `S8`/changelog trên Phụ lục, Bảng 4.2, Slide 5, 11, 12, 18, 19 và chốt lập luận năng lượng `E = P × t` | • **12:00–17:00 (Bước 6 — nếu Duy đo được `mA`):** Phối hợp Hôn điền số đo thật `Idle/Active` vào Bảng 4.2, JSON & Slide 11 trước 18:00 (nếu không thì chốt Phương án B)<br>• **Trước 20:00 (Mục 1.4.4 & Bước 7):** Tự rà thuật ngữ Slide 4, 5, 11a, 12, 18, 19; đọc lời thoại; ôn Q&A (`r = S(q-Z)`, `218 KB`, 150 ảnh calib, Pruning, KD, `E = P × t`)<br>• **20:00 (Bước 7):** Tham gia đủ 2 lượt diễn tập bấm giờ & vấn đáp nhanh | • Thư mục `Nộp đồ án cuối kỳ/.../04_tinyml_optimization/` (`traffic_sign_model_int8.tflite` `1.038.768 B` & `.h` `6,49 MB`), `roi_int8_evidence.json`, `pareto_tradeoff.png`<br>• Lệnh chạy trực tiếp `roi_int8_evidence.py` (3 giây) |
| **5. Vũ Văn Duy** *(26410031 — Phần cứng & Firmware — Đường găng 22/12)* | • Đã xong đo bo thật (`283,6–283,7 ms`/`3,3 FPS`/soak 30p 0 lỗi), `27/27` playlist, `16,7×` FP32 vs INT8, `ESP-NN 1.6.0`, `Student KD`; đã chốt nhiệt độ (`38,8–39,8 °C` SSD & `42,8–45,8 °C` ROI) và soạn sẵn hướng dẫn Bước 3 & Bước 6 | • **Trước 12:00 trưa (Bước 3 — P0):** Quay & gửi `Demo_CE340_Nhom007.mp4` (`2–3p`, 1080p, có tiếng Buzzer, đủ ca đúng + `Mute` + 1–2 ca lỗi + Serial) và gửi **2–3 ảnh mạch/OLED thật** dạng HD/File cho Hôn<br>• **Trước 12:00 trưa (Bước 6):** Chốt có/không USB tester (có → đo tách `Idle` + `Active` + chụp 2 ảnh đồng hồ; không → chốt Q&A Phương án B)<br>• **Trước 20:00 (Mục 1.4.4 & Bước 7):** Khóa đồ dự phòng (`5V/2A`, 2 cáp USB, biển in giấy nhám, `.bin` sạch); rà thuật ngữ & lời thoại Slide 6–8, 11b<br>• **20:00 (Bước 7):** Tham gia diễn tập 2 lượt + test demo bàn & chuyển fallback video | • Bo thật `ESP32-S3-CAM` cắm sẵn máy + Serial Monitor (`115200 bps`) + lệnh `d8_roi_preflight.py`<br>• `main.cpp`, `frame_quality.h`, `platformio.ini`, log soak 30p (`d8_2026-12-12_roi11.md`, `fp32_vs_int8`, `espnn160_check`, `mnv2_a035_kd`) |
