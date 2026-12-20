# Checklist tiêu chí đánh giá đồ án CE340 (ThS. Phan Đình Duy)

Trích xuất trực tiếp từ 3 nguồn của môn *Trí tuệ nhân tạo cho Hệ thống nhúng* (`CE340.G12.LT.TTNT`):

- **Tuần 1:** `Week 1/Tong_Hop_Tuan_1_TTNT_Cho_He_Thong_Nhung.md` (quy chế môn học, trọng tâm TinyML, ưu tiên phần cứng thật).
- **Buổi 7 (09/12/2026):** `Week 7/Buổi 7-20261209_184335-Meeting Recording.txt` (thay đổi cơ cấu điểm, thang điểm 10, quy chuẩn báo cáo/slide/demo, góp ý Nhóm 6 & Nhóm 10).
- **Buổi 8 (16/12/2026):** `Week 8/Buổi 8-20261216_184507-Meeting Recording.txt` (chấm trực tiếp & câu hỏi vấn đáp thực tế của thầy với Nhóm 99, 7, 8, 18, 22; lưu ý cho buổi bảo vệ Tuần 9).

---

## 1. Cơ cấu điểm và thang chấm đồ án

### Cơ cấu điểm môn học (cập nhật Buổi 7 so với Tuần 1)
- **Không thi cuối kỳ tập trung**; chuyển sang lấy **điểm đồ án + vấn đáp làm điểm cuối kỳ** (`60%`, gồm báo cáo tiến độ và báo cáo đồ án; Buổi 7 `172s–195s`, `5679s–5798s`).
- **Quá trình (`20%`):** hoàn thành 3 bài học bất đồng bộ trên Moodle, chuyên cần 7 buổi Teams và hoạt động đánh giá môn học.
- **Bài kiểm tra tổng kết online tuần cuối (`10%`):** mở làm online theo thông báo của thầy (mục `10%` còn lại trong slide phân bổ điểm chưa đọc rõ trong phụ đề Buổi 7).
- **Chấm điểm cá nhân từng thành viên:** thầy hỏi trực tiếp từng bạn theo phần việc đã kê khai. Nhóm nào để 1 người làm hết hoặc có thành viên vắng buổi báo cáo sẽ **không được chấm chung**; người vắng hoặc không trả lời được phần mình làm phải làm việc riêng với thầy để chấm lại (Buổi 8 `997s–1024s`, `1311s–1331s`, `1455s–1471s`, `4795s–4893s`).

### Thang điểm đồ án (10 điểm — Buổi 7 `5447s–5599s`)

| Hạng mục | Trọng số | Trọng tâm đánh giá |
| :--- | :-: | :--- |
| 1. Tổng quan, khảo sát tài liệu, tính mới & tiềm năng ứng dụng (Chương 1–2) | **2 điểm** | Khảo sát nghiên cứu liên quan trong/ngoài nước, ý tưởng rõ ràng, tài liệu tham khảo đầy đủ, tính ứng dụng (không bắt buộc mới hoàn toàn, `5628s–5633s`) |
| 2. Thiết kế giải pháp, hiện thực, kịch bản đánh giá & kết quả thực nghiệm (Chương 3–4) | **4 điểm** | **Phần quan trọng nhất:** giải pháp rõ ràng, mức độ hoàn thiện sản phẩm, bộ chỉ số đo kiểm trước/sau tối ưu, đối chiếu kết quả |
| 3. Trình bày quyển báo cáo, thiết kế slide & thuyết trình/vấn đáp | **3 điểm** | Đúng format, mạch lạc, slide trực quan, thuyết trình tự tin đúng giờ, trả lời vấn đáp vững |
| 4. Lập kế hoạch, tổ chức & quản lý thực hiện đề tài | **1 điểm** | Kế hoạch rõ ràng, báo cáo tiến độ tuần đầy đủ trên Drive, mức độ đạt mục tiêu so với kế hoạch |

---

## 2. Checklist nội dung kỹ thuật và thực nghiệm (6 điểm: Chương 1–4)

### 2.1. Trọng tâm môn học (TinyML / Edge AI & phần cứng thật)
- [ ] Áp dụng rõ kỹ thuật **tối ưu hóa mô hình** (*Pruning*, *Quantization FP32 → INT8*, *Knowledge Distillation*) thay vì chỉ huấn luyện mô hình lớn trên PC/GPU (Tuần 1; Buổi 7 `286s–310s`).
- [ ] Triển khai và đo thực tế trên **kit phần cứng thật** (`ESP32-S3-CAM N16R8 + OV3660`), không thay số đo bo bằng số ước lượng trên PC (Tuần 1; Buổi 8 Nhóm 7 chưa có board bị nhắc).
- [ ] Phân tích rõ lý do chọn phần cứng, kiến trúc mô hình, kích thước đầu vào (`128×128`, `64×64`), ngưỡng cảnh báo (`min_score`, số khung xác nhận, cooldown) dựa trên đo đạc thật, không nói "mặc định trên doc" (Buổi 8 `1052s–1158s`, `4239s–4330s`).

### 2.2. Bộ chỉ số đo kiểm bắt buộc — TRƯỚC và SAU tối ưu (Buổi 7 `3671s–3770s`, `4693s–4734s`)
- [ ] **Tốc độ xử lý (`FPS` và `ms/khung`):** có bảng so sánh trước tối ưu (`FP32`) và sau tối ưu (`INT8`, `esp-nn 1.6.0`, mô hình chưng cất) đo trong cùng điều kiện.
- [ ] **Kích thước mô hình (Model Size):** ghi số chính xác lấy từ tệp thật (`.tflite` / `.h`), **không ghi khoảng ước lượng mập mờ** kiểu "208–26 KB" (Buổi 8 `5078s–5108s`).
- [ ] **Độ chính xác đúng loại bài toán:**
  - Phân lớp (ROI Classifier): nêu đủ `Accuracy (Top-1)`, `Precision`, `Recall`, `F1-score`, `Macro-F1` (Buổi 8 `2567s–2645s`).
  - Phát hiện đối tượng (YOLO đối chứng): nêu đủ `Precision`, `Recall`, `mAP@0.5`, `mAP@0.5:0.95`.
- [ ] **Tài nguyên hệ thống nhúng:** ghi rõ `Tensor Arena` (`SRAM` hay `PSRAM`), mức dùng RAM/PSRAM, độ ổn định chạy dài (soak test, số reset/lỗi).
- [ ] **Tiêu thụ năng lượng / dòng điện (`mA` / `W`):** chỉ ghi số đo thật (phân biệt lúc chạy model vs không chạy model); nếu chưa đo được bằng USB tester thì ghi thẳng `Chưa đo`, **tuyệt đối không đo đại hoặc điền số ước lượng** (Buổi 8 Nhóm 8 `4362s–4458s`, `4651s–4657s`).

### 2.3. Dữ liệu và so sánh đối chứng
- [ ] Công bố rõ nguồn dữ liệu, tổng số ảnh/crop, số mẫu theo từng lớp, tỷ lệ chia `train / val / test` **cả trong báo cáo lẫn trên slide** (Buổi 8 `4020s–4101s`).
- [ ] Trình bày rõ cách xử lý rò rỉ dữ liệu / chia tập sạch (`Issue #25`), tập kiểm tra ngoài (`jbfbz`) và 4 kịch bản thời tiết.
- [ ] Có **so sánh nội bộ** giữa các phương án/mô hình của nhóm và giữa trước/sau lượng tử hóa.
- [ ] Có **bảng so sánh với nghiên cứu / đồ án liên quan** (≥ 2–3 bài báo ngoài nước và tài liệu/đồ án tiếng Việt trong nước); nêu rõ sự khác biệt điều kiện đo nếu không cùng phần cứng/tập dữ liệu (Buổi 7 `3188s–3259s`, `4734s–4845s`).

---

## 3. Checklist quyển báo cáo cuối kỳ (Buổi 7 `2589s–4217s`)

### 3.1. Hình thức, độ dài và định dạng
- [ ] **Độ dài đúng quy định:** nằm trong khoảng **30–70 trang** (đẹp nhất 50–60 trang; không dưới 30 trang và không vượt 70 trang; `4006s–4035s`).
- [ ] **Nộp đủ 2 định dạng:** `.docx` (Word) và `.pdf` đã xuất lại mới nhất sau lần sửa cuối để tránh lỗi nhảy chữ/lệch trang (`4035s–4046s`, `5262s–5269s`).
- [ ] Dùng đúng **template mẫu của thầy**: giữ nguyên Styles (`Heading 1/2/3`, `Normal` canh đều 2 bên — Justify; `2696s–2715s`, `3053s–3155s`).
- [ ] **Hai trang bìa đúng chuẩn:**
  - Bìa ngoài: ghi đúng tên Khoa (theo ngành sinh viên/nhóm), tên đề tài, **chỉ ghi họ tên sinh viên** (không ghi MSSV, không ghi GVHD; `2690s–2696s`, `2771s–2788s`).
  - Bìa trong: bổ sung đầy đủ **MSSV** của từng thành viên và **Giảng viên hướng dẫn**.

### 3.2. Các danh mục đầu quyển
- [ ] **Mục lục tự động** (`Update Table` cập nhật đúng số trang, Ctrl+Click nhảy được đến mục; không gõ tay; `2799s–2803s`).
- [ ] **Danh mục hình vẽ tự động** (Ctrl+Click nhảy tới đúng hình; `2803s–2813s`).
- [ ] **Danh mục bảng biểu tự động** (Ctrl+Click nhảy tới đúng bảng; `2813s–2819s`).
- [ ] **Danh mục từ viết tắt:** gói gọn trong **1 trang**, chỉ chọn từ dùng nhiều, có nghĩa tường minh (`2820s–2868s`).
- [ ] **Tóm tắt đồ án** (~1 trang) và **Phần mở đầu** (~nửa trang; `2871s–2904s`).

### 3.3. Cấu trúc 5 chương và Tài liệu tham khảo
- [ ] **Chương 1 — Tổng quan đề tài:** (1.1) Đặt vấn đề & tính cần thiết; (1.2) Mục tiêu; (1.3) Đối tượng & phạm vi; (1.4) Cấu trúc báo cáo; **(1.5) Bảng tỷ lệ đóng góp (%) và nội dung công việc cụ thể của từng thành viên** *(bắt buộc riêng môn này; `2972s–3008s`, `3157s–3167s`)*.
- [ ] **Chương 2 — Cơ sở lý thuyết (~5–7 trang, gọn):** Tổng quan nghiên cứu liên quan (trong nước & ngoài nước) + các thuật toán/giao thức thực sự dùng trong đề tài (`3173s–3404s`).
- [ ] **Chương 3 — Phân tích và thiết kế hệ thống *(trọng tâm chấm điểm)*:** Có sơ đồ khối kiến trúc tổng thể từ cảm biến/dữ liệu đến cảnh báo, thiết kế phần cứng & phần mềm/pipeline; **mỗi sơ đồ/hình có đoạn văn giải thích đi kèm**, viết lại bằng giọng sinh viên, không dán thô nội dung GenAI (`3404s–3498s`).
- [ ] **Chương 4 — Kết quả thực nghiệm:**
  - Nêu rõ **môi trường & công cụ triển khai** (cấu hình máy train, phần cứng bo ESP32-S3, phiên bản thư viện để tái lập được; `3504s–3544s`).
  - **Không chèn hàng loạt ảnh giao diện thừa**; chỉ chọn ảnh tiêu biểu và mô tả rõ chức năng của từng ảnh (`3561s–3633s`).
  - Đủ bảng đánh giá trước/sau tối ưu và so sánh nghiên cứu liên quan (`3638s–3770s`).
- [ ] **Chương 5 — Kết luận và hướng phát triển:** đối chiếu kết quả đạt được với mục tiêu/kế hoạch ban đầu; nêu thẳng **hạn chế hiện tại** và **hướng khắc phục cụ thể** (điểm cộng; `3770s–3825s`).
- [ ] **Tài liệu tham khảo chuẩn IEEE:** tối thiểu **3 bài báo** (tra từ Google Scholar), đánh số `[1], [2]...` tự động (`Insert Citation`) và được trích dẫn đầy đủ trong thân bài (`3830s–3988s`).

---

## 4. Checklist Slide, thuyết trình và thời lượng (Buổi 7 `4227s–5027s`, Buổi 8 `8360s–8391s`)

### 4.1. Thiết kế slide
- [ ] Số lượng slide chính nằm trong khung **10–20 slide** (theo luồng: Tổng quan → Cơ sở lý thuyết [1–2 slide] → Phân tích thiết kế → Kết quả thực nghiệm & so sánh → Kết luận & hướng phát triển → Tài liệu tham khảo; `4240s–4273s`, `4966s–5009s`).
- [ ] **Slide Phụ lục tách riêng ở cuối**, không trình bày trong 10 phút chính, chỉ mở khi thầy đặt câu hỏi vấn đáp (`5002s–5009s`).
- [ ] Cỡ chữ và sơ đồ đủ rõ để thầy đọc được trên màn hình Teams; nếu hình chi tiết nhỏ, biết cách **zoom lên** và dùng **con trỏ chuột** chỉ vào khối đang nói (`4414s–4506s`, `1585s–1593s`).
- [ ] **Đồng bộ 100% giữa Slide, Báo cáo và Demo:** mọi tính năng xuất hiện trong demo đều phải có mô tả kiến trúc/mô hình trên slide (tránh lỗi của Nhóm 7 demo thêm tính năng không có trong slide; Buổi 8 `2241s–2380s`).
- [ ] Loại bỏ dấu hiệu GenAI thô (sơ đồ phức tạp không khớp quy trình làm thật, chữ quá dày đặc; Buổi 8 `1302s–1318s`, `4721s–4762s`, `6335s–6357s`).
- [ ] **Bản `.pdf` của slide khớp số trang với bản `.pptx` cuối cùng** và khớp số thứ tự slide trong kịch bản thuyết trình.

### 4.2. Thuyết trình & kiểm soát thời gian
- [ ] **Tổng thời lượng gọn cho Tuần 9 (đông nhóm):** thuyết trình chính **≤ 10 phút** + demo **2–3 phút** (tối đa không quá 13–15 phút; Buổi 7 `147s–159s`, Buổi 8 `3918s–3933s`, `8360s–8391s`).
- [ ] **Phong thái tự nhiên:** trình bày nhìn slide giải thích bằng ý hiểu của mình, **không đọc script đều đều** (Buổi 8 Nhóm 7 bị ngắt lời vì đọc script; `1568s–1579s`).
- [ ] Đã **diễn tập ít nhất 1–2 lượt có bấm giờ** (Buổi 7 `4914s–4930s`, `7778s–7796s`).
- [ ] Kiểm tra trước chế độ chia sẻ màn hình Teams (share đúng màn hình trình chiếu Fullscreen, không share nhầm Presenter View hoặc màn hình đen; Buổi 8 `1593s–1655s`).

---

## 5. Checklist Demo, video dự phòng và hồ sơ nộp Drive (Buổi 7 `5055s–5411s`, Buổi 8 `817s–834s`)

- [ ] **Bắt buộc có video demo dự phòng (`2–5 phút`):** kể cả khi dự định live demo trên bo thật, bắt buộc quay sẵn clip dự phòng (Buổi 8 Nhóm 99 mất kết nối thiết bị mà không có clip → thầy cảnh báo *"mất hết điểm demo"*; `817s–834s`).
- [ ] **Nội dung video demo đạt chuẩn** (tham khảo Nhóm 6 & Nhóm 22 được đánh giá tốt):
  - Giới thiệu nhanh phần cứng, bố trí bàn test và kịch bản chạy.
  - Quay đồng thời **bo ESP32-S3-CAM + OLED/LED/buzzer/nút Mute**, **màn hình hiển thị biển mẫu**, và **log Serial/HUD** (nếu có).
  - Thể hiện đủ: nhận diện đúng các lớp biển, trạng thái nền im lặng không báo nhầm, thao tác nút Mute, và (nếu kiểm chứng đạt) tình huống che camera `CAMERA BI CHE`.
  - Thẳng thắn nêu 1–2 tình huống giới hạn/báo nhầm hoặc bỏ sót nếu có (Nhóm 22 được khen trung thực; Buổi 8 `7511s–7585s`).
- [ ] **Đầy đủ bộ tệp nộp lên thư mục Google Drive của nhóm trước buổi báo cáo** (Buổi 7 `2641s–2658s`, `5262s–5274s`, `8166s–8176s`):
  - Quyển báo cáo cuối kỳ (`.docx` + `.pdf`).
  - Slide trình bày (`.pptx` + `.pdf`).
  - Video demo thực tế (`2–5 phút`) và video trình bày (nếu nhóm nộp thêm theo cấu trúc gói nộp).
  - Mã nguồn + link GitHub + log/CSV/JSON nguồn đối chiếu số liệu.
  - Đề cương chi tiết, kế hoạch thực hiện và đầy đủ báo cáo tiến độ các tuần (đảm bảo trọn vẹn 1 điểm quản lý dự án).

---

## 6. Checklist chuẩn bị vấn đáp — Tránh các "bẫy" thực tế từ Buổi 8

### 6.1. Kỷ luật nhóm & minh bạch đóng góp
- [ ] **Cả 5 thành viên đều có mặt đầy đủ** trong buổi bảo vệ ngày `23/12/2026`, mic/loa hoạt động tốt (Buổi 8 `1435s–1471s`, `4831s–4893s`).
- [ ] Từng thành viên nắm chắc phần việc trong bảng phân công (Mục 1.5), tự nói được mình đã làm gì và tự trả lời câu hỏi thuộc mảng phụ trách:
  - **Hôn (`26410046`):** tổng thể, mạch ngoại vi HMI (OLED SH1106, LED, Buzzer + S8050, nút Mute), kiểm tra tích hợp & truy vết số liệu.
  - **Khang (`26410055`):** Dataset v3 (10 lớp QCVN 41:2019), lọc rò rỉ cảnh Issue #25, tập ngoài `jbfbz`, tăng cường 4 kịch bản thời tiết.
  - **Trung (`26410141`):** huấn luyện & đối chứng YOLOv8n VR-TSD 640, YOLOv5u-nano, MobileNetV2-SSD, ROI Classifier 11 lớp trên tập đầy đủ/sạch/thời tiết.
  - **Sơn (`25730061`):** Pruning/Pareto, PTQ Full INT8 TFLite (`S8`), đối chiếu sai lệch FP32 vs INT8, checksum SHA-256 & tối ưu bổ sung (`esp-nn 1.6.0`, KD student).
  - **Duy (`26410031`):** ESP32-S3-CAM + OV3660, firmware `traffic_sign_alert`, đo bo thật (Arena, Invoke, FPS, soak test, bench 63 mẫu, playlist 27/27, PVD 1x vs tĩnh).

### 6.2. Sẵn sàng mở tệp nguồn chứng minh mọi con số trên slide
Thầy nhấn mạnh *"nhóm nào càng nhiều số thì càng hỏi nhiều"* và yêu cầu mở trực tiếp code/file/log để kiểm chứng (`2480s–2677s`, `4523s–4715s`, `7764s–7840s`, `7980s–8140s`). Trước khi bảo vệ, mở sẵn các thư mục/tệp sau để cần là share màn hình ngay:
- [ ] Bảng truy vết số liệu gốc: `06_reports_slides/bang_truy_vet_so_lieu.md`.
- [ ] Dữ liệu & audit rò rỉ cảnh: `01_dataset/classes.yaml`, `01_dataset/audit/issue25/summary.md`, `01_dataset/audit/class4/summary.md`, `01_dataset/external_roi/jbfbz/`.
- [ ] Kết quả huấn luyện & đối chứng: `03_models_benchmark/comparison/issue25_clean_weather/summary.csv`, `03_models_benchmark/comparison/week8_vr_tsd/comparison_report.md`.
- [ ] Tệp model & đo lượng tử hóa: `04_tinyml_optimization/roi_classifier_model_int8.json`, `04_tinyml_optimization/roi_int8_validation_report.md`, `05_firmware_esp32s3/mock_inference_test/results/fp32_vs_int8_2026-12-18/`.
- [ ] Log bo thật & bench: `05_firmware_esp32s3/traffic_sign_alert/results/bench_2026-12-12/`, `bench_2026-12-13_ab_s8_s9b/`, `espnn160_check_2026-12-18/`, `mnv2_a035_kd_int8_64_board_2026-12-19/`.

### 6.3. Bộ câu hỏi vấn đáp thầy hay hỏi (tự kiểm trước buổi bảo vệ)
- [ ] **Độ đo:** Giải thích và đọc đúng công thức `Precision`, `Recall`, `F1-score`, `Macro-F1` (khác gì `Accuracy` và `F1` từng lớp?), `mAP@0.5` (`2398s–2471s`, `2567s–2645s`, `4465s–4523s`).
- [ ] **Lựa chọn mô hình & thiết kế:** Tại sao chuyển từ detector full-frame (YOLO/SSD) sang ROI Classifier 11 lớp `128×128` trên ESP32-S3? Tại sao chốt giữ `S8` cho demo thay vì `s9b` hay `mnv2_a035_kd_int8_64`? (`1052s–1158s`).
- [ ] **Dữ liệu:** Tổng số ảnh/crop là bao nhiêu? Chia `train/val/test` thế nào? Tại sao lớp 4 (`P.104`/`P.111`) và tập sạch bị giới hạn? (`4020s–4101s`, `7980s–8140s`).
- [ ] **Tối ưu TinyML:** Kích thước `.tflite` FP32 vs INT8 đo ở đâu? `Tensor Arena` (`359,7 KB` vs `396,6 KB` PSRAM; `182 KB` SRAM cho student) đo bằng lệnh/log nào? Tại sao `Invoke()` giảm từ `4.745,5 ms` xuống `283,7 ms` (`16,7×`)? (`4523s–4625s`, `5026s–5158s`, `7693s–7840s`).
- [ ] **Phần cứng & firmware:** Code/build/nạp cho ESP32-S3 bằng công cụ gì (PlatformIO + ESP-IDF)? Tệp nạp xuống chip là gì (`.bin`)? Tại sao chọn ESP32-S3 (không NPU) và giới hạn vật lý của nó ngoài đường thực tế là gì (chứng minh bằng PVD tĩnh `10/13` vs PVD 1x `0/13`)? (`6086s–6140s`, `7632s–7676s`).
- [ ] **Tính trung thực với số chưa đo:** Nếu thầy hỏi về dòng tiêu thụ `mA` hoặc chạy ngoài đường công cộng → trả lời thẳng hiện trạng `Chưa đo` (thiếu USB tester) và phạm vi demo bàn test có kiểm soát, tuyệt đối không bịa số (`4651s–4715s`).

---

## 7. Rà soát nhanh các đầu việc còn mở của Nhóm 007 (cập nhật 20/12/2026)

Đối chiếu gói `Nộp đồ án cuối kỳ/` hiện tại với các tiêu chí bắt buộc trên trước ngày bảo vệ `23/12/2026`:

- [x] **Xuất lại 2 tệp PDF trong `Nộp đồ án cuối kỳ/`** sau cập nhật PR #40 & điều chỉnh Đợt 1–2 (`20/12/2026`):
  - `02 Trình bày/Slide/Slide Báo cáo Đồ án CE340 Nhóm 007.pdf` đã xuất lại đủ **19 trang** khớp `.pptx`.
  - `01 Quyển/PDF/Báo cáo Đồ án CE340 Nhóm 007.pdf` đã cập nhật Mục lục/Danh mục hình-bảng bằng Microsoft Word và xuất lại mới nhất (**39 trang**, nằm trong khung 30–70 trang) khớp `.docx`.
- [x] **Đồng bộ kịch bản thuyết trình 10 phút** (`06_reports_slides/kich_ban_thuyet_trinh_10_phut.md` + `.docx`) cho khớp 19 slide (đã bổ sung lời thoại Slide 12 mới và đánh lại số thứ tự các slide sau — hoàn tất `20/12/2026`).
- [x] **Kiểm tra 2 trang bìa và Mục 1.5 (tỷ lệ đóng góp %)** trong `Báo cáo Đồ án CE340 Nhóm 007.docx`: đã chuẩn hóa tên Khoa (`Khoa Khoa học Máy tính`), bìa ngoài chỉ ghi tên sinh viên, bìa trong đủ MSSV + GVHD, Mục 1.5 ghi rõ % đóng góp của 5 thành viên (`20/12/2026`).
- [ ] **Quay và nộp Video demo thực tế (`2–5 phút`)** vào `Nộp đồ án cuối kỳ/03 Sản phẩm/03 Video demo/` (Vũ Văn Duy phụ trách; hiện thư mục đang trống — hạng mục bắt buộc tránh mất điểm demo khi live demo gặp sự cố).
- [x] **Cập nhật `06_reports_slides/bang_truy_vet_so_lieu.md`** cho các số đo bổ sung ngày 18–19/12 (FP32 vs INT8 trên bo, `esp-nn 1.6.0`, Student KD + `plan_b_bench`), đối chiếu `Macro-P`/`Macro-R`/`mAP@0.5:0.95` và khớp số Slide 17 phụ lục `jbfbz` (`20/12/2026`).
- [ ] **Diễn tập đủ 5 thành viên (≥ 2 lượt bấm giờ):** đảm bảo trình bày ≤ 10 phút + demo 2–3 phút, kiểm tra share màn hình và tập hỏi-đáp nhanh theo Mục 6.3.
- [ ] **Upload toàn bộ gói cuối cùng lên Google Drive của nhóm** trước buổi bảo vệ `23/12/2026`.
