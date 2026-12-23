# HƯỚNG DẪN THỰC HIỆN BƯỚC 7 — DIỄN TẬP BẤM GIỜ 10 PHÚT & VẤN ĐÁP BẢO VỆ

- **Chủ trì điều phối:** Trần Hoàng Hôn (`26410046` — Trưởng nhóm)
- **Thành phần bắt buộc:** **Đủ 5/5 thành viên** — Trần Hoàng Hôn (`26410046`), Nguyễn Duy Khang (`26410055`), Phạm Thành Trung (`26410141`), Hoàng Cao Sơn (`25730061`), Vũ Văn Duy (`26410031`)
- **Lịch diễn tập:** **Tối 22/12/2026** *(chạy thử trên bộ 20 Slide bản chốt + Video Demo `Demo_CE340_Nhom007.mp4` dài `2:18`)*
- **Lịch bảo vệ chính thức (theo thông báo GVHD lúc 19:42 ngày 22/12):** **18:45, Thứ Tư 23/12/2026** (11 nhóm; **Nhóm 007 xếp thứ 8/11**, sau Nhóm 12-2 và trước Nhóm B-Side).
- **Quy định thời lượng CỨNG:** **Tổng cộng chỉ 10 phút (`600 giây`) BAO GỒM CẢ TRÌNH BÀY VÀ DEMO** → phân bổ **Slide 1–12 & 14–15 trong `6:15` (`375s`) + Video Demo Slide 13 `2:18` (`138s`) = `8:33` (`513s`)** — dư **`57 giây`** so với mốc tiêu chí `9:30` và **`1 phút 27 giây`** so với trần cứng `10:00` (bo mạch thật cắm sẵn chỉ dùng khi thầy hỏi Q&A).
- **Tài liệu mở kèm lúc diễn tập:**
  - Bộ slide bản chốt (20 slide): [`Slide Báo cáo Đồ án CE340 Nhóm 007.pptx`](./Slide%20B%C3%A1o%20c%C3%A1o%20%C4%90%E1%BB%93%20%C3%A1n%20CE340%20Nh%C3%B3m%20007.pptx)
  - Kịch bản lời thoại 10 phút: [`kich_ban_thuyet_trinh_10_phut.md`](./kich_ban_thuyet_trinh_10_phut.md) *(bản in Word: [`Kịch bản thuyết trình 10 phút CE340 Nhóm 007.docx`](./K%E1%BB%8Bch%20b%E1%BA%A3n%20thuy%E1%BA%BFt%20tr%C3%ACnh%2010%20ph%C3%BAt%20CE340%20Nh%C3%B3m%20007.docx))*
  - Kế hoạch rà soát logic & đối chiếu phân công: [`ke_hoach_dieu_chinh_kich_ban_thuyet_trinh.md`](./ke_hoach_dieu_chinh_kich_ban_thuyet_trinh.md)
  - Video dự phòng: `Nộp đồ án cuối kỳ/03 Sản phẩm/03 Video demo/Demo_CE340_Nhom007.mp4`
  - Hướng dẫn vấn đáp dòng điện `mA` (Bước 6): [`huong_dan_do_dong_va_van_dap_buoc6.md`](../05_firmware_esp32s3/huong_dan_do_dong_va_van_dap_buoc6.md)

---

## 1. Chương trình buổi diễn tập 60 phút (20:00 – 21:00 tối 22/12/2026)

| Khung giờ | Chặng | Mục tiêu cụ thể | Người điều khiển |
| :---: | :--- | :--- | :---: |
| **20:00 – 20:10** *(10p)* | **Chặng 1: Kiểm tra kỹ thuật Share Screen, Audio & Mic** | Kiểm tra trình chiếu toàn màn hình (không dính Presenter View màu đen), kiểm tra phát video `Demo_CE340_Nhom007.mp4` rõ tiếng còi Buzzer, test mic 5 thành viên và kiểm tra mỗi người đã mở sẵn đúng thư mục chứng minh trên máy. | **Hôn** + Cả 5 TV |
| **20:10 – 20:25** *(15p)* | **Chặng 2: Chạy thử Lượt 1 Solo (Bấm giờ thật & đo tốc độ đọc)** | Hôn trình bày liền mạch **Slide 1–12 (`5:25`) → Video Demo Slide 13 (`2:18`) → Slide 14–15 (`0:50`)** không ngắt lời. Ghi giờ thật từng slide vào **Bảng 2.1** và tính tốc độ đọc thật (`~1.315` âm tiết ÷ số phút nói slide) điền vào header kịch bản. | **Hôn** nói chính · Duy bấm giờ |
| **20:25 – 20:38** *(13p)* | **Chặng 3: Rà số liệu, thuật ngữ (Mục 5) & Giả lập thay người dự phòng** | Nếu tổng Lượt 1 > `9:30`, áp dụng kịch bản rút gọn ở **Mục 2.2** (**tuyệt đối không phát video `1,2×`**). Chạy thử 1 lượt giả lập **"thầy yêu cầu người phụ trách trình bày"** ở **Slide 5 (`Sơn`), Slide 9 (`Khang`), Slide 10 (`Trung`), Slide 12 (`Duy`)** — bấm giờ mỗi lần chuyển `≤ 7 giây`. | Cả 5 TV |
| **20:38 – 21:00** *(22p)* | **Chặng 4: Chạy thử Lượt 2 (Chốt giờ ≤ `9:30`) + Vấn đáp nhanh** | Chạy lại Lượt 2 đủ cả video đảm bảo **tổng `≤ 9:30`** (dư tối thiểu `30 giây`); sau đó hỏi ngẫu nhiên **10 câu tủ (2 câu/người)** và kiểm tra tốc độ mở **Slide Phụ lục 16–20** + **thư mục bằng chứng trong 5 giây**. | **Hôn** hỏi · 5 TV đáp |

---

## 2. Bảng bấm giờ diễn tập & kịch bản cắt nhanh khi lố giờ

### 2.1. Phiếu ghi bấm giờ Lượt 1 & Lượt 2 (Mục tiêu TỔNG `8:33`, trần diễn tập `≤ 9:30` — gồm `6:15` Slide + `2:18` Video Demo)

> **Quy tắc giữ nhịp & tiếp quản dự phòng:**
> 1. **Trần Hoàng Hôn thuyết trình chính xuyên suốt Slide 1–15** và giữ chuột/bàn phím điều khiển màn hình để không mất thời gian chuyển mic trong luồng chuẩn (`8:33`).
> 2. **Khi nào đổi người:** Chỉ khi giảng viên yêu cầu rõ người phụ trách phần đó trình bày/giải thích, hoặc hỏi sâu ngay trên một slide. Hôn không tự nhượng slide trong luồng thường.
> 3. **Câu chuyển ≤ 4 giây:** Hôn nói *"Dạ, xin mời bạn [Sơn/Duy/Khang/Trung] trình bày phần này ạ"* → thành viên tiếp quản đúng phạm vi slide đó (không vượt thời lượng mục tiêu của slide) rồi trả lại bằng *"Em xin trả lại bạn Hôn"*.
> 4. **Trong lúc phát Video Demo (Slide 13):** Không đổi người; chỉ thuyết minh 3 câu ngắn đúng mốc và **không nói đè lên tiếng còi Buzzer** (nếu thầy hỏi thêm trong lúc phát video, chỉ Duy bổ sung 1 câu ngắn). Biên dự phòng `57 giây` trước mốc `9:30` đủ cho `~8` lần chuyển người; nếu chuyển nhiều hơn thì rút lời Slide 7–8 trước.

| Slide | Nội dung chính | Thuyết trình chính | Dự phòng tiếp quản / Q&A (mục 2b–2c) | Mục tiêu | Mốc đích | Lượt 1 | Lượt 2 | Ghi chú kiểm soát nhịp |
| :-: | :--- | :-: | :--- | :-: | :-: | :-: | :-: | :--- |
| **1** | Giới thiệu đề tài | **Hôn** | — | `15s` | `0:15` | `___s` | `___s` | Mở bài rõ ràng, tự tin |
| **2** | Mục lục *(lướt nhanh)* | **Hôn** | — | `10s` | `0:25` | `___s` | `___s` | Nêu đủ 5 phần (có nghiên cứu liên quan & dữ liệu) |
| **3** | Bài toán & 4 mục tiêu KPI | **Hôn** | **Duy** (BOM `380–480k`), **Khang** (`12→10` lớp) | `25s` | `0:50` | `___s` | `___s` | Đa số lưu lượng, `< 500k`, `MobileNetV2 128×128`, 4 KPI |
| **4** | Nghiên cứu liên quan | **Hôn** | **Duy** (so sánh chi phí phần cứng) | `20s` | `1:10` | `___s` | `___s` | `~450k` vs vài triệu; chỉ so về chi phí |
| **5** | Lượng tử hóa INT8 & cắt tỉa | **Hôn** | **Sơn** *(tiếp quản toàn bộ Slide 5)* | `30s` | `1:40` | `___s` | `___s` | Trọng số `~4×` vs tệp `−64%` (`218 KB` per-channel); cắt tỉa SSD |
| **6** | Kiến trúc tổng thể (2 nhánh) | **Hôn** | **Trung** (YOLO, recall `6,69%`), **Duy** (bo) | `20s` | **`2:00`** | `___s` | `___s` | **Mốc canh 1** (`> 2:20` → rút lời Slide 7–8) |
| **7** | Phần cứng & Sơ đồ nối dây | **Hôn** | **Duy** (lắp mạch, tụ `470 µF`, né `GPIO33–37`) | `15s` | `2:15` | `___s` | `___s` | Chỉ điểm danh linh kiện & chỉ sơ đồ bên phải |
| **8** | Phần mềm 2 lõi & Thời tiết | **Hôn** | **Duy** (2 lõi, lọc khung); **Khang & Trung** (thời tiết) | `30s` | `2:45` | `___s` | `___s` | Thực tế dùng `2 khung` (`< 4 FPS`); mAP YOLO `73,7% → 36–57%` |
| **9** | Dữ liệu v3 & Rò rỉ cảnh | **Hôn** | **Khang** *(tiếp quản toàn bộ Slide 9)* | `25s` | `3:10` | `___s` | `___s` | `3.275` ảnh, `10+1` lớp, rò rỉ cảnh & tập sạch |
| **10** | Kết quả AI (ROI & YOLO) | **Hôn** | **Trung** *(toàn bộ Slide 10)*; **Khang** (rò rỉ cảnh) | `35s` | `3:45` | `___s` | `___s` | `77,74%` (11 lớp) vs `68,09%` (7 lớp, khác bộ lớp); YOLO `73,69%` |
| **11** | Nén TinyML & Đo trên bo | **Hôn** | **Sơn** *(đoạn nén)* · **Duy** *(đoạn đo bo)* | `50s` | `4:35` | `___s` | `___s` | `−64%` (`0,99 MB`), `283,7 ms` (`16,7×`), `3,3 FPS`, bền `30p`, 4 KPI chưa đạt |
| **12** | Tối ưu bổ sung (ESP-NN 1.6 & KD) | **Hôn** | **Duy** *(ESP-NN 1.6.0, đo bo)*; **Sơn** *(Student KD)* | `50s` | **`5:25`** | `___s` | `___s` | **Mốc canh 2** (trần bấm video `6:35`; lý do giữ bản `30p` `27/27`) |
| **13** | **Video Demo ESP32-S3-CAM** | **Hôn** *(Play + 3 câu)* | **Duy** *(bo thật & thuyết minh khi thầy hỏi)* | **`2:18`** | **`7:43`** | `__:__` | `__:__` | **Mốc canh 3** — Không nói đè tiếng còi; **không tua `1,2×`** |
| **14** | Kết luận & Hướng phát triển | **Hôn** | **Khang, Trung, Duy** (xác nhận 3 hạn chế) | `40s` | `8:23` | `___s` | `___s` | Nêu rõ `recall 6,69%`, `0/13` clip thật, `mA` chưa đo |
| **15** | Kết thúc / Hỏi & Đáp | **Hôn** | Cả 5 thành viên sẵn sàng Q&A | `10s` | **`8:33`** | `___s` | `___s` | Cảm ơn gọn, mời Hội đồng đặt câu hỏi |
| **TỔNG** | **TRÌNH BÀY + VIDEO DEMO** | **Hôn** (+ 4 TV dự phòng) | **Đủ 5/5 thành viên trực Q&A** | **`8:33`** | **`8:33`** | `__:__` | `__:__` | **Đạt chuẩn khi tổng thực tế `≤ 9:30` (trần cứng `10:00`)** |

### 2.2. Kịch bản cắt nhanh `-35` đến `-45 giây` (khi trễ nhịp hoặc thay người nhiều lần — KHÔNG tua nhanh video)

- **Tuyệt đối không phát video ở tốc độ `1,2×`** vì sẽ làm lệch 3 mốc thuyết minh và méo/át tiếng còi Buzzer.
- **Nếu qua Slide 6 đã quá `2:20` (`-15s`):**
  - **Slide 7:** Chỉ nói 1 câu (`~8s`): *"Phần cứng gồm ESP32-S3-CAM, màn hình OLED, đèn, còi, nút tắt tiếng và tụ lọc 470 micro-Fara như sơ đồ bên phải ạ."*
  - **Slide 8:** Gộp gọn câu đầu (`~22s`), vẫn giữ ý thực tế lọc `2 khung` khi `< 4 FPS` và mAP thời tiết `73,7% → 36–57%`.
- **Nếu đến hết Slide 11 đã sát `5:40` (`-20s`):**
  - **Slide 12:** Lược gọn đoạn *"Hai:"* còn 1 câu: *"Hai là mô hình nhỏ 64×64 đạt 19,9 khung hình mỗi giây và vừa SRAM, nhưng trên bàn thử 3 vòng chỉ đạt 24 trên 27 và mới bền 10 phút; vì vậy bản trình diễn vẫn giữ cấu hình đã khóa đạt 27 trên 27, cùng mô hình đã chạy liên tục 30 phút trên firmware đo."*
- **Slide 2 (`-5s` nếu cần cắt ngay đầu):** *"Bài trình bày gồm 5 phần từ bài toán, nén mô hình, thiết kế hệ thống đến kết quả, video thực tế và kết luận."*

### 2.3. Bản đồ phím tắt mở nhanh 5 Slide Phụ lục (16–20) khi Hội đồng hỏi

> **Mẹo PowerPoint ở chế độ trình chiếu (Slide Show):** Chỉ cần gõ **số slide + phím `Enter`** là nhảy thẳng tới slide phụ lục mà **không** cần thoát toàn màn hình hay cuộn tìm!

| Khi Giảng viên hỏi về... | Gõ phím | Slide mở lên | Người phụ trách giải thích |
| :--- | :---: | :--- | :---: |
| Danh sách đủ 10 lớp QCVN 41:2019 hoặc **tỷ lệ đóng góp từng thành viên** | **`16` + `Enter`** | **Slide 16:** 10 lớp QCVN & phân công (`20%`/TV) | **Trần Hoàng Hôn** *(Khang phối hợp 10 lớp)* |
| Mô hình chạy trên **dữ liệu bên ngoài** thế nào? Có khái quát hóa không? | **`17` + `Enter`** | **Slide 17:** Kiểm tra ROI INT8 trên tập ngoài độc lập (`352` crop) | **Nguyễn Duy Khang** *(Trung phối hợp)* |
| **INT8 mất độ chính xác ở lớp nào?** Vì sao giảm `4,15 pp` trên test? | **`18` + `Enter`** | **Slide 18:** Confusion matrix FP32 vs Full INT8 (`W.245`, `50→40`) | **Hoàng Cao Sơn** *(Khang: chuỗi quay; Trung: CSV)* |
| **Kích thước `0,99 MB` lấy ở đâu?** Vì sao INT8 không giảm đủ `4×` (`75%`)? | **`19` + `Enter`** | **Slide 19:** Phân rã byte file `.tflite` (`218 KB` per-channel) | **Hoàng Cao Sơn** |
| **So sánh 3 baseline Đợt 1** (SSD/YOLOv8n/YOLOv5u) hoặc **4 kịch bản thời tiết**? | **`20` + `Enter`** | **Slide 20:** Hình 4.2 (3 baseline) + Hình 4.4 (4 thời tiết) | **Phạm Thành Trung** *(Khang: tập weather)* |
| Quay lại màn hình kết thúc Hỏi & Đáp | **`15` + `Enter`** | **Slide 15:** Kết thúc / Hỏi & Đáp | **Trần Hoàng Hôn** |

---

## 3. Checklist "Bật bằng chứng trong 5 giây" & Thẻ dự phòng cho từng thành viên

> **Nguyên tắc chống lỗi "GenAI bịa số" (Buổi 8) & sẵn sàng tiếp quản:** Mỗi thành viên mở sẵn các cửa sổ/tab bên dưới **trước giờ vào phòng bảo vệ** để chứng minh bất kỳ con số nào trong **5 giây**, đồng thời cầm sẵn **1 thẻ nhớ 1 trang** gồm lời thoại đã sửa và 3–5 con số chính của slide mình phụ trách (ngồi gần nhau theo thứ tự Slide: **Hôn – Sơn – Duy – Khang – Trung**).

### 1. Trần Hoàng Hôn (`26410046` — Trưởng nhóm, Thuyết trình chính, Kiến trúc/HMI & Tiến độ)
- **Mở sẵn trên màn hình:**
  1. `Nộp đồ án cuối kỳ/02 Trình bày/Slide/Slide Báo cáo Đồ án CE340 Nhóm 007.pptx` *(chế độ Slide Show toàn màn hình)*
  2. `Nộp đồ án cuối kỳ/01 Quyển/PDF/Báo cáo Đồ án CE340 Nhóm 007.pdf` *(để `Ctrl+F` tìm bảng/chú thích ngay)*
  3. `Nộp đồ án cuối kỳ/03 Sản phẩm/03 Video demo/Demo_CE340_Nhom007.mp4` *(mở sẵn trên trình phát media, đã test âm thanh, để tạm dừng ở giây `0:00`)*
  4. Tab VS Code mở sẵn:
     - `05_firmware_esp32s3/traffic_sign_alert/src/alert_policy.h` *(luật chống báo nhầm: mặc định 3 khung, tự hạ còn 2 khi dưới 4 FPS + cooldown)*
     - `06_reports_slides/figures/fig_wiring_diagram.png` *(sơ đồ nối dây GPIO/I2C/S8050/470 µF)*
     - `Kế hoạch thực hiện Đồ án CE340 Nhóm 007.xlsx` *(tiến độ Tuần 1–9 & phân công 5 thành viên)*

### 2. Nguyễn Duy Khang (`26410055` — Dữ liệu, Rò rỉ cảnh, Phân tích chuỗi & Thời tiết)
- **Mở sẵn trên màn hình:**
  1. Thư mục ảnh tăng cường thời tiết: `02_augmentation/preview_samples/` *(đặc biệt ảnh `_grid_overview.jpg` cho thấy đủ 4 kịch bản mưa, mờ rung, che khuất, ban đêm)*
  2. Thư mục ảnh kiểm tra dữ liệu & nhãn: `03_models_benchmark/roi_data_audit/` *(có `roi_label_audit.jpg`, `class_split_summary.csv`)* và thư mục ảnh dataset gốc đã giải nén từ `01_dataset/drive/ce340_dataset_v3.zip` / `ce340_roi_cls_v2.zip`
  3. Tab VS Code mở sẵn:
     - `01_dataset/classes.yaml` *(danh mục 10 lớp + lý do loại `R.301a`, `W.209`)*
     - `01_dataset/dataset_summary.md` *(số lượng 3.275 ảnh / 4.177 biển)*
     - `01_dataset/issue25_tap_val_test_sach.md`, `01_dataset/issue19_xac_minh_p104_p111.md` & `01_dataset/k5_3_bo_mau_demo_ban_test.md` *(rò rỉ cảnh SIFT/FLANN, lớp `P.104/P.111` & phân tích lỗi theo chuỗi)*
     - `02_augmentation/augment_weather.py` *(tham số `Albumentations` cụ thể cho 4 thời tiết)*

### 3. Phạm Thành Trung (`26410141` — Huấn luyện & So sánh mô hình AI)
- **Mở sẵn trên màn hình:**
  1. Thư mục biểu đồ & bảng kết quả:
     - `06_reports_slides/figures/` *(có `fig_week6_model_comparison.png`, `fig_week8_roi_clean_vs_full.png`, `fig_week8_yolo_weather.png`, `fig_final_roi_yolo_comparison.png`)*
     - `03_models_benchmark/comparison/` *(các file `confusion_matrix_*_fp32.png` / `_int8.png`, `benchmark_comparison_report.csv`, thư mục `week8_vr_tsd/`, `issue25_clean_weather/`, `external_jbfbz/`)*
  2. Tab VS Code mở sẵn:
     - `03_models_benchmark/week6_detection/benchmark_real_summary.csv` *(bảng 3 baseline Đợt 1)*
     - `03_models_benchmark/roi_classifier/roi_classifier_report.md`, `roi_classifier_metrics.json`, `06_reports_slides/issue25_roi_clean_split_check.md`
     - `03_models_benchmark/roi_localization/roi_proposal_metrics_val.json` *(chứng minh `recall@IoU0.5 = 6,69%`)*

### 4. Hoàng Cao Sơn (`25730061` — Tối ưu hóa TinyML & Chưng cất tri thức)
- **Mở sẵn trên màn hình:**
  1. Explorer mở sẵn thư mục: `Nộp đồ án cuối kỳ/03 Sản phẩm/02 Mã nguồn/AI_TinyML/04_tinyml_optimization/` để show trực tiếp dung lượng file thật:
     - `traffic_sign_model_int8.tflite` (**`1.038.768 B` = `0,99 MB` hệ nhị phân**)
     - `traffic_sign_model_int8.h` (**`6.493.105 B` = `6,19 MB` hệ nhị phân / `6,49 MB` hệ 10** dạng văn bản C-array)
  2. Tab VS Code mở sẵn:
     - `04_tinyml_optimization/roi_int8_evidence.json` & `04_tinyml_optimization/figures/roi_confusion_test_fp32_vs_int8_slide.png`
     - `04_tinyml_optimization/quantize_real_model.py`, `prune_and_tradeoff.py`, `tflite_to_header.py`
     - `04_tinyml_optimization/quantization_tradeoff_report.md` & `pareto_tradeoff.png`
     - `05_firmware_esp32s3/traffic_sign_alert/results/mnv2_a035_kd_int8_64_board_2026-12-19/mnv2_a035_kd_int8_64.tflite` (`637.376 B`)
  3. **Lệnh kiểm chứng chạy trực tiếp trong 3 giây (mở sẵn Terminal ở thư mục gốc `Đồ án`):**
     ```powershell
     python 04_tinyml_optimization/roi_int8_evidence.py --tflite "Nộp đồ án cuối kỳ/03 Sản phẩm/02 Mã nguồn/AI_TinyML/04_tinyml_optimization/traffic_sign_model_int8.tflite"
     ```

### 5. Vũ Văn Duy (`26410031` — Phần cứng, Firmware ESP32-S3, Đo bo & Video Demo)
- **Chuẩn bị sẵn phần cứng & màn hình:**
  1. Bo thật **`ESP32-S3-CAM N16R8 + OV3660 + OLED SH1106 + LED + Buzzer + nút Mute + tụ 470 µF`** cắm sẵn nguồn `5V/2A` / cáp USB dữ liệu tốt, có sẵn **bộ biển in giấy nhám chống lóa** (hoặc màn hình hiển thị mẫu chuẩn `demo_playlist_1vong.csv`).
  2. Cửa sổ **Serial Monitor (`115200 bps`)** mở sẵn thấy rõ dòng `CSV,model`, `CSV,status`, `CSV,alert`.
  3. Tab VS Code mở sẵn:
     - `05_firmware_esp32s3/traffic_sign_alert/src/main.cpp`, `frame_quality.h`, `platformio.ini`, `partitions.csv`
     - `05_firmware_esp32s3/mock_inference_test/results/d8_2026-12-12_roi11.md`, `bench_roi11_soak30m_report.md`, `bench_2026-12-04_ssd_soak30m_report.md`
     - `05_firmware_esp32s3/mock_inference_test/results/fp32_vs_int8_2026-12-18/README.md`
     - `05_firmware_esp32s3/traffic_sign_alert/results/espnn160_check_2026-12-18/README.md` & `mnv2_a035_kd_int8_64_board_2026-12-19/README.md`
  4. **Lệnh kiểm chứng nạp đúng model chạy trong 2 giây:**
     ```powershell
     python 05_firmware_esp32s3/tools/d8_roi_preflight.py
     ```

---

## 4. Bộ câu hỏi tủ vấn đáp theo đúng 5 vai trò (Bám sát lỗi "chết điểm" Buổi 8)

### 4.1. Phạm Thành Trung — Công thức bắt buộc thuộc lòng & Câu hỏi Mô hình AI

> **CẢNH BÁO TỪ BUỔI 8:** Giảng viên hỏi rất gắt định nghĩa và công thức `Precision`, `Recall`, `F1-Score`, `IoU`, `mAP@0.5` *(Nhóm 7 & Nhóm 8 bị trừ điểm nặng vì ngập ngừng công thức)*. Trung **phải đọc trôi chảy và giải thích được bằng ví dụ biển báo**:

1. **5 công thức cốt lõi phải thuộc lòng:**
   - **$\text{Precision} = \dfrac{TP}{TP + FP}$** — *Trong các lần hệ thống báo có biển X, tỷ lệ báo đúng là bao nhiêu?* (Precision cao = ít báo nhầm).
   - **$\text{Recall} = \dfrac{TP}{TP + FN}$** — *Trong tất cả các biển X thực sự có mặt, hệ thống bắt được bao nhiêu phần trăm?* (Recall cao = ít bỏ sót).
   - **$\text{F1-Score} = 2 \times \dfrac{\text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall}}$** — *Trung bình điều hòa giữa Precision và Recall (Macro-F1 là trung bình cộng F1 của tất cả các lớp, không phân biệt lớp ít hay nhiều mẫu).*
   - **$\text{IoU} = \dfrac{\text{Area}(B_{\text{pred}} \cap B_{\text{gt}})}{\text{Area}(B_{\text{pred}} \cup B_{\text{gt}})}$** — *Tỷ lệ diện tích giao trên diện tích hợp giữa khung dự đoán và khung nhãn thật; với bài toán phát hiện biển, hộp có $\text{IoU} \ge 0{,}5$ và đúng lớp được tính là $TP$.*
   - **$\text{AP}$ và $\text{mAP@0.5}$:** Với mỗi lớp, vẽ đường cong Precision–Recall khi thay đổi ngưỡng tự tin (confidence threshold), diện tích dưới đường cong là **AP** (Average Precision) tại ngưỡng $\text{IoU} = 0{,}5$; **$\text{mAP@0.5} = \dfrac{1}{C} \sum_{c=1}^{C} \text{AP}_c$** là trung bình cộng AP trên toàn bộ $C = 10$ lớp biển báo. *(Với `mAP@0.5:0.95`, lấy trung bình mAP ở 10 ngưỡng IoU từ `0,50` đến `0,95`, bước `0,05`.)*
2. **Vì sao so sánh 3 họ baseline (`MobileNetV2-SSD`, `YOLOv8n`, `YOLOv5u-nano`) và cuối cùng tách làm 2 nhánh?**
   - Ở `160×160` (Dataset v2), `MobileNetV2-SSD` chỉ đạt `2,25%` Test mAP@0.5 vì anchor nhỏ nhất (`0,08`) lớn hơn `87,7%` kích thước biển thật, còn `YOLOv5u-nano 320` đạt `34,9%` và `YOLOv8n 640` (Dataset v3) đạt `73,69%` Test mAP@0.5.
   - Tuy nhiên `YOLOv8n 640` tốn `4,046 G MACs` phần Conv và riêng tensor vào đã `~1,17 MB` (lớn hơn `512 KB` SRAM nội ESP32-S3). Do đó nhóm tách 2 nhánh: `YOLOv8n 640` làm mốc đối chứng trên GPU và `ROI Classifier 128×128` (`31,93 M MACs`) chạy thực tế trên ESP32-S3. *(Mở **Slide 20** nếu thầy muốn xem Hình 4.2.)*
3. **Vì sao không so trực tiếp `73,69% mAP@0.5` của YOLO với `77,74% Top-1` của ROI Classifier? Và so `77,74%` (11 lớp) với `68,09%` (7 lớp sạch) cần lưu ý gì?**
   - YOLO và ROI khác bài toán (YOLO phải tự tìm hộp vị trí + phân loại trên toàn ảnh `640×640`, còn ROI chỉ phân loại vùng cắt sẵn `128×128`).
   - Giữa `77,74%` (test đủ `602` crop, `11` lớp) và `68,09%` (test sạch `235` crop, `7` lớp): hai tập **khác bộ lớp** (test sạch thiếu 4 lớp `cam_re_trai`, `vong_xuyen`, `toc_do_40`, `di_cham`) nên không lấy hiệu số làm mức giảm chính xác tuyệt đối, mà chỉ dùng làm chỉ báo rò rỉ cảnh. Nếu tính Macro-F1 trên **cùng 7 lớp có mặt**, mức giảm là **`−7,48 pp`** ở FP32 (`78,03% → 70,55%`) và **`−7,19 pp`** ở INT8 (`73,51% → 66,32%`); Macro-Recall 7 lớp sạch là `64,01%` (FP32) / `61,10%` (INT8) so với 11 lớp đầy đủ `77,05%` / `72,47%`.
4. **Trong 4 kịch bản thời tiết, kịch bản nào giảm mạnh nhất và vì sao?**
   - **Mờ chuyển động (Motion Blur)** giảm nặng nhất (`73,7% → 36,5%`, mất `37,2 pp`), tiếp theo là **Che khuất** (`43,5%`), **Mưa** (`45,7%`) và **Ban đêm** (`57,1%`) — vì chuyển động kéo nhòe nét chữ số tốc độ (`40/50/60`) và đường viền biển báo nhỏ. *(Mở **Slide 20** Hình 4.4.)*

### 4.2. Nguyễn Duy Khang — Câu hỏi Dữ liệu, Rò rỉ cảnh, Phân tích chuỗi & Thời tiết

1. **Đề cương có 12 lớp, vì sao chốt còn 10 lớp?**
   - Trong 2 nguồn ảnh giao thông Việt Nam thu thập được, `R.301a` (hướng đi thẳng) có **0 mẫu phù hợp** và `W.209` (giao nhau có đèn tín hiệu) chỉ có **18 bbox trong đúng 1 cảnh duy nhất** nên không lập được tập val/test độc lập. Nhóm loại trung thực 2 lớp này sang mẫu âm của lớp nền và đưa vào hướng phát triển, không bịa chỉ số.
2. **Vì sao chia 70/20/10 theo cụm cảnh rồi mà vẫn bị rò rỉ dữ liệu? Nhóm phát hiện và xử lý thế nào?**
   - Bộ lọc gom nhóm ban đầu chỉ so sánh khung liền kề nên bỏ sót khi chuỗi video bị đứt ngưỡng hoặc ảnh từ nhiều clip bị đánh số xen kẽ. Nhóm dùng đối sánh đặc trưng cục bộ **SIFT/FLANN** kết hợp kiểm tra trực quan toàn bộ **107 nhóm val/test**, phát hiện tỷ lệ rò rỉ lớn nên tách riêng **tập kiểm tra sạch độc lập** (giữ `32%` ảnh val, `46%` ảnh test) để chấm song song. Trên cùng danh sách lớp có mặt, tập đầy đủ lạc quan hơn khoảng **`7–14 điểm %` Macro-F1** (`−7,19` đến `−7,48 pp` ở test 7 lớp; `−13,23` đến `−14,04 pp` ở val 9 lớp). Cách xử lý triệt để là dựng **Dataset v4** gom cụm toàn cục bằng SIFT/FLANN trước khi chia.
3. **Lớp `cam_xe_mo_to` (`P.104`) và phân tích lỗi theo chuỗi (`W.245`) cho thấy điều gì?**
   - Rà mắt toàn bộ `549` bbox lớp 4 cho thấy có `84` bbox `P.104` (tối đa 4 biển vật lý) và `465` bbox biển ghép cấm xe 2 và 3 bánh (`P.111`); phần độc lập chỉ còn 1 biển val (`14` crop) và 1 biển test (`10` crop) nên nhóm ghi minh bạch `P.104 / P.111`, không báo số riêng cho `P.104`.
   - Khi phân tích lỗi theo chuỗi quay (`[K5]-3`), toàn bộ `18` ảnh `W.245` mà INT8 mất thêm so với FP32 đều nằm gọn trong **2 đoạn quay liên tiếp (`0531–0534` và `0961–0988`)**, chứng tỏ số crop tuy là `602` nhưng số tình huống cảnh thực sự mỗi lớp chỉ `1–8` chuỗi nên sai lệch trên 1–2 chuỗi kéo tụt mạnh phần trăm toàn lớp.
4. **Quy trình tăng cường thời tiết `Albumentations` thiết lập thế nào?**
   - Tạo trực tiếp 4 kịch bản có kiểm soát (cố định `seed=42` tái lập) trên tập kiểm thử: **Mưa** (vệt mưa + giảm sáng nhẹ), **Mờ chuyển động** (`MotionBlur` mô phỏng xe máy rung/chạy nhanh), **Che khuất** (`CoarseDropout` che dưới 40% diện tích tránh xóa mất biển), **Ban đêm** (giảm độ sáng/tương phản + nhiễu cảm biến). Đây là dữ liệu tổng hợp để đánh giá độ nhạy nhánh YOLO, không thay thế kiểm thử thời tiết thật trên bo.

### 4.3. Hoàng Cao Sơn — Câu hỏi Tối ưu TinyML (PTQ INT8, Pruning, Student KD)

1. **Bản chất PTQ Full INT8 là gì? Vai trò của 150 ảnh calibration?**
   - Ánh xạ số thực 32-bit sang số nguyên 8-bit có dấu `[-128, 127]` theo công thức $r = S \times (q - Z)$ ($S$: scale, $Z$: zero-point). Trọng số lượng tử **theo từng kênh (per-channel)** để giữ độ chính xác các lớp Depthwise Conv; đầu vào/kích hoạt lượng tử **theo từng tensor (per-tensor)** nên cần **150 ảnh đại diện lấy từ tập train** (không đụng val/test để tránh rò rỉ) nhằm đo dải kích hoạt trung gian.
2. **Vì sao nén từ FP32 (`2,75 MB`) xuống INT8 (`0,99 MB`) chỉ giảm `63,9%` chứ không giảm đủ `70–75%` (`~4×`)?** *(Mở **Slide 19**)*
   - Tính theo đúng số byte: riêng trọng số int8 (`683.216 B`) + bias int32 (`37.140 B`) = `720.356 B`, nhỏ **`3,85×`** so với trọng số FP32 tương đương `2.770.004 B` (quy đổi hệ nhị phân `1024²` trên Slide 19 là **`0,69 MB` vs `2,64 MB`**; trên Báo cáo ghi hệ thập phân `10⁶` là `0,72 MB` vs `2,77 MB`). File `.tflite` tổng là `1.038.768 B` (`0,99 MB`) vì FlatBuffer phải lưu thêm tham số lượng tử **per-channel** (`scale float32 + zero-point int64` tốn **`223.584 B` = `218 KB`** cho `18.632` kênh, chiếm `21,5%` file) cộng `94.828 B` đồ thị. File `.h` (`6,19 MB` hệ nhị phân = `6.493.105 B` = `6,49 MB` hệ 10) chỉ là mảng C dạng chữ, nạp vào Flash vẫn chiếm đúng `1.038.768 B`.
3. **Vì sao INT8 giảm `4,15 điểm %` trên tập test và cách khắc phục?** *(Mở **Slide 18**)*
   - Phần sụt giảm sau lượng tử tập trung chủ yếu ở biển đi chậm `W.245`: FP32 đúng `44/51` → INT8 còn `26/51` (`25` crop bị đẩy sang lớp nền). Kiểm tra trực tiếp CSV dự đoán cho thấy **`16/18` ảnh mất thêm có độ tin cậy FP32 `≥ 0,80`** và cả `18` ảnh thuộc 2 đoạn quay liên tiếp (`0531–0534`, `0961–0988`) — tức **không phải** do mẫu nằm sát ranh giới độ tin cậy thấp; hiện nhóm chưa xác định tầng nào của mạng gây lệch.
   - Trong khi đó, lỗi nhầm tốc độ `50 → 40` đã có sẵn từ bản FP32 (`31/43`, nghi do lệch dữ liệu huấn luyện) và INT8 làm nặng thêm (`37/43`, số ảnh đúng giảm từ `10` xuống `4`). Hướng tiếp theo là so sánh đầu ra từng lớp giữa FP32 và INT8, áp dụng **QAT (Quantization-Aware Training)** và bổ sung dữ liệu `W.245`, biển tốc độ.
4. **Vì sao Pruning 20%–40% chưa dùng được? Và vì sao không chọn `Student KD 64×64` (`19,9 FPS`) cho bản demo chính?**
   - Pruning một lần (one-shot L1 masking 20%–40%, chưa fine-tune) trên `MobileNetV2-SSD` ($\alpha = 0{,}35$, vốn mAP test gốc chỉ `2,29%`) làm mAP về gần `0`; đồng thời cắt lẻ từng trọng số không được ESP-NN tăng tốc nên nhóm không dùng trong bản cuối.
   - Với **`Student KD 64×64`**: tốc độ rất nhanh (`40,2 ms / 19,9 FPS`), nằm gọn trong `182 KB` SRAM nội, độ chính xác offline và tĩnh đều tốt hơn bản `S8` (`88,5%` test sạch — phần lớn nhờ train lại kèm `838` crop YouTube đạt `84,3%`, chưng cất cộng thêm `~4,2 pp`; `10/13` biển PVD dừng hình; `43/63` trên bàn test 63 mẫu ở `20 cm` so với `39,5/63` của `S8`). Tuy nhiên trên playlist trình diễn 3 vòng ở `20 cm`, bản này chỉ đạt **`24/27`** (sót biển `W.245` đi chậm cả `3/3` vòng, báo nhầm biển `80` cả `3/3` vòng), mới chạy bền **`10 phút`** và mỗi cấu hình mới train 1 lần. Do đó nhóm giữ cấu hình `S8` đã khóa (`27/27` trên playlist 9 biển × 3 vòng bàn thử của nhóm; cùng mô hình `S8` đã soak test liên tục **`30 phút`** bằng firmware đo `mock_inference_test` — chạy camera + AI liên tục, không kích còi trong lúc soak) cho demo chính, báo cáo Student KD như kết quả tối ưu bổ sung.

### 4.4. Vũ Văn Duy — Câu hỏi Phần cứng, Toolchain & Đo đạc ESP32-S3

1. **Dùng công cụ gì build/nạp firmware? Định dạng file mô hình nạp xuống chip là gì?**
   - Build và nạp bằng **PlatformIO** trên nền **ESP-IDF** (khung TFLite Micro tích hợp thư viện tăng tốc SIMD **ESP-NN**). File `.tflite` được chuyển thành mảng hằng số byte C-array (`traffic_sign_model_int8.h`, gắn `alignas(16)` để tối ưu đọc 128-bit SIMD) và biên dịch thẳng vào phân vùng Flash của firmware `.bin`.
2. **Đo `Latency`, `FPS`, `SRAM/PSRAM`, nhiệt độ và giải thích `3,3 FPS` vs `3,2 FPS` thế nào?**
   - Đo trực tiếp bằng `esp_timer_get_time()` quanh `interpreter->Invoke()` và toàn chu trình khung hình, xuất log Serial CSV (`115200 bps`): `Invoke()` INT8 mất **`283,7 ms`**, nhanh gấp **`16,7×`** so với FP32 (`4.745,5 ms`) nhờ INT8 kết hợp SIMD của ESP-NN (nếu tắt ESP-NN, INT8 mất tới `14.866,6 ms`); Tensor Arena thực dùng giảm từ `1.106,3 KB` xuống **`359,7 KB`** trên PSRAM.
   - **`3,3 FPS` (`301,7 ms`) và `3,2 FPS` (`295,4 ms` xử lý/khung)** là hai cách đo cùng một cấu hình `S8` + `ESP-NN 1.5.0`: `3,3 FPS` đo trên firmware benchmark `mock_inference_test` (Pipeline B), còn `3,2 FPS` đo trên firmware cảnh báo đầy đủ `traffic_sign_alert` (`-O2`, gồm cả chụp camera, kiểm tra chất lượng ảnh và đẩy hàng đợi OLED/LED/còi). Bài soak test **30 phút** (`1.800 s`) chạy bằng firmware đo `mock_inference_test` (camera + AI liên tục trên cùng mô hình `S8`, không kích còi trong lúc soak) đạt **0 lỗi, 0 reset**, PSRAM trống giữ nguyên `7.469 KB`, nhiệt độ chip `42,8–45,8 °C` (`178/180` mốc Serial); riêng trên firmware cảnh báo `traffic_sign_alert` với `ESP-NN 1.5.0`, lượt có log dài nhất đạt `~11,5 phút` không khởi động lại (`13/12`, có 1 đoạn mất ghi `~4 phút`).
3. **Vì sao không dùng `ESP-NN 1.6.0` (`5,6 FPS`) cho bản demo chính?**
   - Khi nâng `esp-nn` từ `1.5.0` lên `1.6.0` (kéo theo nâng `esp-tflite-micro 1.4.4` và `esp32-camera 2.2.0`), đầu ra khớp từng bit `13/13` khung và firmware đầy đủ tăng từ `3,21` lên **`5,59 FPS`**. Tuy nhiên thời gian xử lý **`172,2 ms` vẫn chưa dưới mốc KPI `150 ms`**, bản này mới chạy soak test **`15 phút`** trên `traffic_sign_alert` (`5.000` khung, `0` lỗi), và repo đã khóa `dependencies.lock` ở `1.5.0` (cấu hình demo đạt `27/27` playlist, cùng mô hình `S8` đã kiểm chứng chạy liên tục đủ `30 phút` trên firmware đo `mock_inference_test`) để bảo đảm an toàn tuyệt đối khi trình diễn.
4. **Tại sao chưa đo dòng tiêu thụ (`mA`)? Và hệ thống trên bo có tự tìm biển ngoài đường không?**
   - **Dòng `mA`:** Khai báo trung thực *"Chưa đo"* vì thiếu đồng hồ USB tester; dẫn **ESP32-S3 Datasheet v2.2 (Bảng 5-9)** ở `240 MHz` (tắt Wi-Fi/BLE: lõi `WAITI` `32,9–47,6 mA`, vector 128-bit `72,4–107,9 mA`) → cả mạch 5V ước tính `Idle ~60–110 mA` (`~0,3–0,55 W`), `Active ~180–280 mA` (`~0,9–1,4 W`), `Peak còi+LED ~210–330 mA` (`~1,05–1,65 W`); nhờ INT8 + ESP-NN nhanh `16,7×`, năng lượng mỗi lần suy luận (`E = P × t`) giảm `~15–17×`.
   - **Ngoài đường:** Bộ đề xuất vùng bằng màu (`roi_proposals.h`) mới đạt `recall@IoU0.5 = 6,69%` nên chưa bật ngoài đường; trên clip đường phố PVD phát tốc độ thật `1×`, cả bản chính lẫn bản `5,6 FPS` và `19,9 FPS` đều đạt **`0/13`** do vùng ROI cố định và mờ chuyển động.

### 4.5. Trần Hoàng Hôn — Câu hỏi Kiến trúc, HMI, Luật chống báo nhầm & Quản lý nhóm

1. **Giải thích sơ đồ nối dây I2C/GPIO, vì sao phải né GPIO33–37, gắn tụ `470 µF` và transistor `S8050`?**
   - `OLED SH1106` dùng I2C (`SDA = GPIO41`, `SCL = GPIO42`, địa chỉ `0x3C`); `Buzzer` qua `GPIO14` (PWM); `LED đỏ` ở `GPIO21`; nút `Mute` ở `GPIO47` (`INPUT_PULLUP`); thẻ nhớ ở `GPIO38–40`. Toàn bộ né **`GPIO33–37`** vì bo N16R8 dành dải chân này cho **Octal PSRAM 8 MB**.
   - Chân GPIO ESP32-S3 xuất `3,3 V` dòng nhỏ, còn còi `5V` (`16 Ω` nối tiếp trở `100 Ω`) có dòng đỉnh `~41 mA` nên cần transistor `S8050` đóng cắt cách ly. Tụ hóa **`470 µF / 16V`** mắc sát `5V–GND` bù xung dòng tức thời khi camera chụp đồng thời với lúc còi kêu, chống sụt áp Brownout gây reset.
2. **Cơ chế chống báo nhầm hoạt động thế nào?**
   - Cài đặt trong `alert_policy.h` (`confirm_frames_for_fps()`): yêu cầu cùng 1 lớp biển vượt ngưỡng tin cậy liên tiếp — **mặc định `3` khung (`confirm_frames = 3`), nhưng khi tốc độ dưới `4 FPS` thì tự hạ còn `2` khung** (nên trên bo chạy `3,2–3,3 FPS` thực tế đang dùng `2` khung liên tiếp) — kèm thời gian nghỉ (`cooldown`) tránh kêu lặp liên tục trước cùng một biển. Song song đó, `frame_quality.h` kiểm tra độ sáng/tương phản để báo `CAMERA BI CHE` hoặc `THIEU SANG` thay vì đoán nhầm.
3. **Vì sao không dùng `ESP-NN 1.6.0` / `Student KD` cho bản demo, và tỷ lệ đóng góp 5 thành viên thế nào?** *(Mở **Slide 12, 16**)*
   - Nhóm khóa cổng kỹ thuật theo tiêu chí lặp lại ổn định trên bàn thử và mô hình đã chạy bền đủ **30 phút** (`S8` + `ESP-NN 1.5.0`: `27/27` playlist bàn thử; cùng mô hình `S8` đã soak `30 phút 0 lỗi` trên firmware đo `mock_inference_test`), trong khi `ESP-NN 1.6.0` mới soak `15 phút` (và `172,2 ms` vẫn `> 150 ms`) còn `Student KD` mới soak `10 phút` và sót biển đi chậm trên playlist 3 vòng (`24/27`), nên báo cáo trung thực làm kết quả tối ưu bổ sung.
   - Tỷ lệ đóng góp chia đều **20%/thành viên** (khớp Bảng 1.2 Mục 1.5 Báo cáo), mỗi thành viên chịu trách nhiệm số liệu và trực tiếp trả lời Q&A ở đúng mảng mình thực hiện.

---

## 5. Rà soát thuật ngữ khó bảo vệ (Đã đồng bộ theo Kế hoạch Tuần 4–9 & Bảng truy vết)

> **Quy tắc của Giảng viên:** *Thuật ngữ nào trên slide mà người phụ trách nội dung & Q&A chưa giải thích gọn được trong 1 câu thì luyện nói ngay trong Chặng 3 buổi diễn tập.*

| Thành viên (người phụ trách nội dung & Q&A) | Danh sách thuật ngữ trên Slide phần mình phụ trách phải nắm chắc trước giờ bảo vệ | Đã hiểu & giải thích mượt? |
| :--- | :--- | :---: |
| **Trần Hoàng Hôn** *(Slide 1–3, 4\*, 6, 7, 14–16; phối hợp 8, 13)* | `Edge AI`, `TinyML`, `QCVN 41:2019/BGTVT`, `KPI`, `Kiến trúc 2 nhánh P1`, `ROI`, `I2C (0x3C)`, `S8050`, `Brownout (470 µF)`, `confirm_frames (3→2 khi < 4 FPS)`, `cooldown`, `IP65` | [ ] |
| **Nguyễn Duy Khang** *(Slide 9, 17; phối hợp 3, 8 thời tiết, 10 tập sạch, 18 chuỗi, 20)* | `Scene-level split` / rò rỉ cảnh, `SIFT/FLANN`, `Tập sạch (7 lớp test / 9 lớp val)`, `Lỗi theo chuỗi quay`, `Albumentations`, `MotionBlur`, `CoarseDropout`, lớp nền (`background`), `CC BY 4.0` | [ ] |
| **Phạm Thành Trung** *(Slide 10, 20; phối hợp 6 recall 6,69%, 8 mAP thời tiết, 11a, 14, 17, 18)* | `Precision`, `Recall`, `F1-Score`, `Macro-F1`, `Macro-Precision / Macro-Recall`, `Top-1 Accuracy`, `IoU`, `mAP@0.5`, `mAP@0.5:0.95`, `Anchor`, `Detector` vs. `Classifier`, `Recall đề xuất vùng (6,69%)` | [ ] |
| **Hoàng Cao Sơn** *(Slide 5, 11a, 18, 19; phối hợp 11b runtime, 12 Student KD)* | `PTQ Full INT8`, `r = S(q - Z)`, `per-channel (218 KB / 18.632 kênh)` vs. `per-tensor`, `Calibration (150 ảnh)`, `QAT`, `Structured` vs. `Unstructured Pruning`, `Knowledge Distillation (CE + KL, T=4)`, `FlatBuffer`, `alignas(16)` | [ ] |
| **Vũ Văn Duy** *(Slide 8, 11b, 12 ESP-NN & đo bo, 13 bo thật & video; phối hợp 3–4 BOM, 6, 7, 14 mA)* | `Octal PSRAM (né GPIO33–37)`, `Tensor Arena (PSRAM vs 182 KB SRAM)`, `Invoke() (283,7 ms, 16,7×)`, `ESP-NN 1.5.0 vs 1.6.0 (172,2 ms)`, `FreeRTOS 2 nhân (Core 0 / Core 1)`, `PWM`, `INPUT_PULLUP`, `Soak test (30p / 15p / 10p)`, `WAITI / LDO 5V→3,3V` | [ ] |

*(\*Lưu ý nội bộ: Slide 4 nghiên cứu liên quan tạm giao Hôn phụ trách chính và Duy phối hợp phần chi phí phần cứng; nếu Sơn hoặc Khang là người soạn chính thì xác nhận lại trong buổi diễn tập.)*

---

## 6. Checklist kỹ thuật trình chiếu & phòng vệ sự cố (Buổi diễn tập 22/12 & Ngày bảo vệ 23/12)

### 6.1. Kiểm tra trình chiếu online / máy chiếu (Chặng 1 buổi diễn tập)
- [ ] **Chống lỗi màn hình Presenter View màu đen:** Trong PowerPoint, vào tab **Slide Show → bỏ tick `Use Presenter View`** (nếu dùng 1 màn hình) hoặc chọn đúng màn hình trình chiếu **Full Screen** khi Share Screen trên Teams/Meet/Zoom.
- [ ] **Kiểm tra âm thanh Video Demo:** Khi bảo vệ online, tick chọn **`Include computer sound / Share audio`** trước khi mở `Demo_CE340_Nhom007.mp4` để thầy nghe rõ tiếng còi Buzzer 3 bíp và thấy sự im lặng sau khi bấm nút `Mute` (**không nói đè lên tiếng còi**).
- [ ] **Tắt thông báo gây nhiễu:** Bật chế độ **Do Not Disturb / Focus Assist**, tắt Zalo/Messenger popup trên máy người chia sẻ màn hình (Hôn) và máy demo (Duy).
- [ ] **Kiểm tra chữ nhỏ:** Chỉnh sẵn con trỏ chuột (hoặc `Ctrl + L` laser pointer trong PowerPoint) để chỉ đúng dòng số liệu khi nói trên Slide 10, 11, 12, 20.

### 6.2. Checklist phương án dự phòng ngày 23/12/2026
- [ ] Đủ **5/5 thành viên** vào phòng / vào cuộc họp sớm ít nhất **15 phút** trước giờ bảo vệ; ngồi gần nhau theo thứ tự **Hôn – Sơn – Duy – Khang – Trung** kèm thẻ nhớ 1 trang của từng người.
- [ ] Copy sẵn bộ file chốt (**PDF Báo cáo + PPTX & PDF Slide + `Demo_CE340_Nhom007.mp4`**) lên **ít nhất 2 máy** (Hôn + Duy) và 1 USB dự phòng (nếu bảo vệ trực tiếp).
- [ ] Duy kiểm tra bo `ESP32-S3-CAM` chạy thông `d8_roi_preflight.py`, sạc đầy pin dự phòng `5V/2A`, mang theo 2 cáp USB dữ liệu tốt và **bộ ảnh biển in giấy nhám chống lóa**.
- [ ] Nếu thầy yêu cầu live demo tại chỗ trong Q&A mà gặp sự cố quá **30 giây** (lỏng dây, lóa đèn phòng, lỗi cổng COM): **không loay hoay gỡ lỗi**, mở ngay video + log Serial `CSV,alert` gốc để giải thích trực tiếp.

---

## 7. Tin nhắn mẫu gửi cả nhóm 5 thành viên (copy-paste)

> Cả nhà ơi, anh đã rà soát lại toàn bộ logic, số liệu (khớp PR #47 + bảng truy vết `[H11]`) và cập nhật xong bộ kịch bản bảo vệ **18:45 tối Thứ Tư 23/12/2026** (**Nhóm 007 thứ 8/11**, tổng cứng **10 phút gồm cả trình bày + video demo**):
>
> - Phân bổ mới an toàn hơn: **Slide 1–12 & 14–15 trong `6:15` + Video Demo Slide 13 `2:18` = `8:33`** (dư `57 giây` trước mốc `9:30`, `1 phút 27 giây` trước trần `10:00`; không tua nhanh video).
> - Hôn nói chính xuyên suốt để giữ nhịp; khi thầy yêu cầu người phụ trách phần nào trình bày/giải thích thì bạn đó tiếp quản ngay theo bảng dự phòng (câu chuyển `≤ 4 giây`).
> - Tài liệu đã đồng bộ 100%:
>   1. Kịch bản lời thoại & Q&A: `06_reports_slides/kich_ban_thuyet_trinh_10_phut.md` *(và bản Word `Kịch bản thuyết trình 10 phút CE340 Nhóm 007.docx`)*
>   2. Bộ 20 Slide chốt (đã sửa Slide 2, 3, 4, 5, 11, 12, 18, 19 + Speaker Notes): `06_reports_slides/Slide Báo cáo Đồ án CE340 Nhóm 007.pptx` *(đã đồng bộ sang `Nộp đồ án cuối kỳ/`)*
>   3. Giáo án diễn tập, phiếu bấm giờ, thẻ tiếp quản dự phòng & bộ câu hỏi tủ 5 vai trò: `06_reports_slides/huong_dan_dien_tap_va_van_dap_buoc7.md`
>
> **Cả 5 thành viên đọc lại phần mình phụ trách, xác nhận số liệu, chuẩn bị thẻ 1 trang + mở sẵn thư mục chứng minh 5 giây (Mục 3) để mình chạy diễn tập bấm giờ chốt `≤ 9:30` nhé!**
