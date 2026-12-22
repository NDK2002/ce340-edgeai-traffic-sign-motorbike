# CHECKLIST CHẤM ĐỒ ÁN MÔN HỌC CE340 – NHÓM 007

- **Môn học:** Trí tuệ nhân tạo cho Hệ thống nhúng (`CE340.G12.LT.TTNT`)
- **Đề tài:** Hệ thống nhận diện biển báo giao thông đường bộ Việt Nam cho xe máy trong điều kiện thời tiết phức tạp dựa trên Edge AI & TinyML
- **Giảng viên hướng dẫn:** ThS. Phan Đình Duy (`duypd@uit.edu.vn`)
- **Lịch bảo vệ đã đăng ký:** 23/12/2026 (Tuần 9)
- **Nguồn tổng hợp:**
  - Recording Buổi 7 (`Week 7/Buổi 7-20261209_184335-Meeting Recording.txt`)
  - Recording Buổi 8 (`Week 8/Buổi 8-20261216_184507-Meeting Recording.txt`)
  - Đề cương chi tiết (`Đồ án/Đề cương chi tiết Đồ án CE340.md`)

---

## 1. Cơ cấu điểm & Thang chấm đồ án (Thang 10 điểm – chiếm 60% điểm cuối kỳ)

> **Lưu ý quan trọng:** Môn học **không thi cuối kỳ**. Đồ án + vấn đáp tính làm cột điểm cuối kỳ (**60%**); quá trình **20%**; kiểm tra tổng kết online tuần cuối **10%**. Điểm đồ án được chấm **theo cá nhân** dựa trên tỷ lệ đóng góp thực tế và phần trả lời vấn đáp của từng thành viên.

| Hạng mục chấm | Trọng số dự kiến | Nội dung trọng tâm giảng viên kiểm tra |
| :--- | :---: | :--- |
| **1. Tổng quan, khảo sát tài liệu & Tính mới / Tính sáng tạo** | **2 điểm** *(phần còn lại của thang 10)* | Chương 1–2 & Slide tổng quan: khảo sát nghiên cứu trong/ngoài nước có số liệu đối chiếu, tài liệu tham khảo chuẩn IEEE, thể hiện rõ điểm mới của môn học (**tối ưu mô hình TinyML**) |
| **2. Thiết kế giải pháp, hiện thực & Kết quả thực nghiệm** | **4 điểm** *(quan trọng nhất)* | Chương 3–4 & Demo: kiến trúc tổng thể, sơ đồ khối, mức độ hoàn thiện phần cứng/firmware, kịch bản kiểm thử và bảng số liệu so sánh |
| **3. Trình bày Báo cáo, Slide & Thuyết trình** | **3 điểm** | Đúng template/định dạng báo cáo, bố cục slide rõ ràng dễ nhìn, kỹ năng thuyết trình tự tin, logic và đúng thời lượng |
| **4. Lập kế hoạch, tổ chức & quản lý thực hiện** | **1 điểm** | Đề cương/Plan ban đầu, báo cáo tiến độ tuần trên Google Drive, mức độ đạt mục tiêu cam kết và phân công nhóm minh bạch |

---

## 2. Checklist Hồ sơ nộp trên Google Drive (Deliverables)

- [ ] **Báo cáo đồ án đầy đủ cả 2 file:** **Word (`.docx`)** và **PDF (`.pdf`)** *(nộp kèm PDF để tránh lỗi nhảy chữ/vỡ định dạng)*.
- [ ] **File Slide thuyết trình:** `.pptx` và/hoặc `.pdf`.
- [ ] **Video Demo dự phòng (2–3 phút):** **bắt buộc chuẩn bị sẵn**, ngay cả khi dự định live demo *(Buổi 8: nhóm live demo gặp sự cố mà không có video sẵn sẽ mất toàn bộ điểm demo)*.
- [ ] **Mã nguồn (Source code / link GitHub)** & đầy đủ **báo cáo tiến độ tuần** trên thư mục Google Drive của nhóm.

---

## 3. Checklist Báo cáo Đồ án (Word & PDF)

### 3.1. Hình thức & Quy chuẩn Template
- [ ] **Độ dài bắt buộc:** từ **30 đến 70 trang** *(đẹp nhất 40–60 trang; đề cương Nhóm 007 dự kiến 40–50 trang là đạt chuẩn)*.
- [ ] **Dùng đúng template và Styles của thầy:** giữ nguyên `Heading 1/2/3`, nội dung `Normal` canh đều 2 bên (`Justify`), không phá vỡ định dạng mẫu.
- [ ] **Đủ 2 trang bìa:**
  - Bìa ngoài: chỉ ghi tên sinh viên (**không** MSSV, **không** GVHD).
  - Bìa trong: ghi đầy đủ họ tên + MSSV cả 5 thành viên và GVHD (`ThS. Phan Đình Duy`).
- [ ] **Các mục lục tạo tự động** *(Ctrl + Click nhảy được tới đúng vị trí, không gõ thủ công)*:
  - [ ] Mục lục
  - [ ] Danh mục hình vẽ
  - [ ] Danh mục bảng biểu
- [ ] **Danh mục từ viết tắt:** gọn trong **1 trang** (từ viết tắt + nghĩa tường minh tiếng Anh/tiếng Việt).
- [ ] **Tóm tắt đồ án (~1 trang)** và **Phần mở đầu (~0,5 trang)**.
- [ ] **Tài liệu tham khảo chuẩn IEEE:** tối thiểu **3 bài báo**, tạo bằng tính năng `Insert Citation` tự động và đánh số trích dẫn `[1]`, `[2]`... đúng vị trí trong bài.

### 3.2. Nội dung 5 chương (đối chiếu mục tiêu Nhóm 007)
- [ ] **Chương 1 – Tổng quan đề tài:**
  - [ ] Đặt vấn đề, tính cấp thiết, mục tiêu tổng quát & cụ thể, đối tượng & phạm vi (12 lớp biển báo theo QCVN 41:2019/BGTVT, 4 tình huống thời tiết khó, xử lý offline trên ESP32-S3), cấu trúc báo cáo.
  - [ ] **Mục 1.5 (BẮT BUỘC):** Bảng/danh sách nêu rõ **tỷ lệ đóng góp (%) và nội dung công việc cụ thể** của từng thành viên (Trần Hoàng Hôn, Nguyễn Duy Khang, Phạm Thành Trung, Vũ Văn Duy, Hoàng Cao Sơn).
- [ ] **Chương 2 – Cơ sở lý thuyết *(viết gọn ~5–7 trang, không kéo dài vì trọng tâm chấm ở Chương 3–4)*:**
  - [ ] Tổng quan nghiên cứu liên quan: **2 bài báo quốc tế** (Smaali et al. 2025, Song & Suandi 2023) + **2 nghiên cứu Việt Nam** (Tran et al. 2024, Pham et al. 2024), kèm bảng tổng hợp số liệu để đối chiếu ở Chương 4.
  - [ ] Cơ sở lý thuyết cô đọng cho các kỹ thuật sử dụng thực tế: YOLOv8n, YOLOv5u nano, MobileNetV2-SSD, Structured Pruning, PTQ INT8, TFLite Micro / ESP-NN, giao tiếp I2C / Camera OV2640-OV3660.
- [ ] **Chương 3 – Phân tích và thiết kế hệ thống *(trọng tâm chấm điểm)*:**
  - [ ] **Kiến trúc tổng thể & Sơ đồ khối 4 tầng** (Thu nhận hình ảnh → Tiền xử lý & cắt ROI → Suy luận Edge AI → Cảnh báo OLED/LED/Buzzer), vẽ sạch, tự diễn giải bằng lời (không copy-paste thô từ GenAI).
  - [ ] **Thiết kế phần cứng:** bo `ESP32-S3-CAM N16R8` (16 MB Flash, 8 MB OPI PSRAM), camera OV2640/OV3660, màn hình OLED SH1106 1.3" I2C, còi Buzzer 5V, LED cảnh báo, nút tắt còi, nguồn 5V, sơ đồ nối dây & thiết kế hộp bảo vệ gắn ghi-đông.
  - [ ] **Dữ liệu & Tăng cường ảnh thời tiết:** nguồn dữ liệu công khai/dashcam, số lượng ảnh tổng & phân bố từng lớp trong 12 lớp, file `classes.yaml`, cách chia Train/Val/Test (**70/20/10 không rò rỉ khung hình cùng cảnh**), script `Albumentations` giả lập mưa, mờ rung, che khuất (<40%) và thiếu sáng.
  - [ ] **Huấn luyện & Tối ưu TinyML:** cấu hình huấn luyện thống nhất 3 mô hình; quy trình Structured Pruning (20%–40%), PTQ Full INT8 (tập hiệu chuẩn 100–200 ảnh đại diện), xuất mảng C-array `.h`, logic lọc báo nhầm theo nhiều khung hình liên tiếp.
- [ ] **Chương 4 – Kết quả thực nghiệm *(trọng tâm chấm điểm)*:**
  - [ ] **Môi trường & Công cụ triển khai:** cấu hình máy train GPU, thông số phần cứng ESP32-S3, phiên bản thư viện/ESP-IDF/PlatformIO để có thể tái lập kết quả.
  - [ ] **Ảnh minh họa kết quả chọn lọc:** chỉ chọn ảnh đại diện quan trọng và mô tả rõ từng ảnh (**không** spam ảnh chụp màn hình vô nghĩa).
  - [ ] **Đầy đủ 4 nhóm chỉ số đo đạc bắt buộc:**
    - [ ] **Độ chính xác (đúng bài toán Object Detection):** `Precision`, `Recall`, `F1-Score`, `mAP@0.5` *(và `mAP@0.5:0.95` / `IoU` nếu có)* — tách rõ tập thường (mục tiêu `>= 85%`) và tập thời tiết khó (mục tiêu `>= 75%`).
    - [ ] **Tốc độ xử lý:** `FPS` và độ trễ suy luận `Latency` (`ms/frame`; mục tiêu `< 150 ms`, `>= 5–15 FPS`).
    - [ ] **Kích thước mô hình & Bộ nhớ thiết bị:** dung lượng file `.tflite`/`.h` (mục tiêu giảm `>= 70%` so với FP32), `SRAM / Tensor Arena`, `PSRAM`, `Flash`.
    - [ ] **Năng lượng & Độ ổn định phần cứng:** dòng tiêu thụ (`mA`), công suất (`W`), nhiệt độ chip, kết quả chạy liên tục **soak test 30 phút**.
  - [ ] **Đầy đủ 3 bảng so sánh bắt buộc:**
    - [ ] So sánh **3 mô hình baseline**: `YOLOv8n` vs `YOLOv5u nano` vs `MobileNetV2-SSD`.
    - [ ] So sánh **Trước vs. Sau tối ưu**: `FP32` vs `Pruning` vs `INT8` (bảng đánh đổi / Pareto giữa mAP, Latency và Size).
    - [ ] So sánh với **các nghiên cứu / đồ án liên quan** *(dù không cao hơn paper quốc tế vẫn phải đặt bảng đối chiếu minh bạch)*.
- [ ] **Chương 5 – Kết luận và hướng phát triển:**
  - [ ] Đối chiếu kết quả thực tế đạt được với các mục tiêu đã cam kết trong đề cương.
  - [ ] Thẳng thắn chỉ ra các hạn chế chưa giải quyết hết (báo nhầm, giới hạn ánh sáng/tốc độ...) và đề xuất hướng cải tiến cụ thể *(được thầy đánh giá là điểm cộng)*.

---

## 4. Checklist Slide & Thuyết trình (Cập nhật cho Tuần 9 – 23/12/2026)

- [ ] **Thời lượng NGHIÊM NGẶT (thông báo cuối Buổi 8):** Tuần 9 rất đông nhóm nên thời gian rút ngắn còn **~10 phút thuyết trình + 2–3 phút demo**. Cả nhóm cần tập bấm giờ trước 1–2 lần.
- [ ] **Số lượng slide:** **10 – 20 slide**, bám đúng 5 phần chuẩn (Tổng quan → Cơ sở lý thuyết ngắn → Phân tích & Thiết kế → Kết quả thực nghiệm & Demo → Kết luận & Hướng phát triển).
- [ ] **Slide Phụ lục (Appendix):** đưa các bảng chi tiết (quy trình train, chi tiết dataset, chi tiết PTQ/Pruning, thông số cấu hình) xuống phần Phụ lục sau cùng để mở ngay khi thầy hỏi.
- [ ] **Khớp 100% giữa Slide – Báo cáo – Demo:**
  - [ ] Mọi tính năng xuất hiện trong demo đều phải có trong sơ đồ thiết kế trên slide *(lỗi bị trừ điểm ở Nhóm 7)*.
  - [ ] Slide **bắt buộc có thông số tập dữ liệu**: tổng số ảnh, số lượng 12 lớp, nguồn ảnh, tỷ lệ chia Train/Val/Test *(lỗi bị nhắc ở Nhóm 8)*.
  - [ ] Con số chính xác, nhất quán, **không ghi kiểu ước lượng mơ hồ** cho kích thước file tĩnh *(như lỗi ghi "208–26 KB" ở Nhóm 8)*.
- [ ] **Kỹ năng trình bày & trình chiếu:**
  - [ ] Share đúng màn hình trình chiếu toàn màn hình (không để màn hình Presenter View màu đen).
  - [ ] Trình bày tự tin, không đọc thuộc lòng script đều đều như trả bài.
  - [ ] Dùng con trỏ chuột hoặc zoom cận cảnh vào sơ đồ/bảng biểu nếu chữ nhỏ để thầy đọc rõ.

---

## 5. Checklist Demo & Vấn đáp (Các lỗi "chết điểm" ở Buổi 8 cần tránh)

### 5.1. Nguyên tắc sống còn khi vấn đáp
- [ ] **Đủ 100% thành viên (cả 5 bạn) có mặt:** Thầy sẽ gọi đích danh từng bạn hỏi sâu vào phần việc của mình. Vắng mặt hoặc không giải thích được phần mình làm sẽ bị chấm tách riêng hoặc đánh rớt phần đóng góp *(lỗi ở Nhóm 99, Nhóm 7)*.
- [ ] **Chứng minh được nguồn gốc mọi con số (chống lỗi "GenAI bịa số"):** Thầy nhấn mạnh *"nhóm nào càng nhiều số càng hỏi nhiều"*. Chuẩn bị sẵn máy tính mở ngay được khi thầy yêu cầu:
  - [ ] Thư mục dataset thật (ảnh gốc 12 lớp + ảnh sau tăng cường thời tiết `Albumentations`).
  - [ ] Log kết quả train/val/test, biểu đồ loss, confusion matrix / PR curve của 3 mô hình.
  - [ ] File mô hình thực tế (`.pt`, `.onnx`, `.tflite`, `.h`) để show trực tiếp dung lượng trước và sau tối ưu.
  - [ ] Code firmware & log Serial Monitor đo `Latency (ms)`, `FPS`, `SRAM/Tensor Arena/PSRAM` và cách đo dòng `mA` *(phải phân biệt được dòng lúc idle và dòng lúc chạy suy luận để không bị bắt bẻ như Nhóm 8)*.
- [ ] **Dùng GenAI có kiểm soát:** Thầy không cấm dùng GenAI, nhưng **tuyệt đối không để trên slide bất kỳ sơ đồ, thuật ngữ hay con số nào mà nhóm không hiểu bản chất**. Cái gì không giải thích được thì cắt bỏ khỏi slide.

### 5.2. Chuẩn bị câu hỏi tủ theo vai trò từng thành viên Nhóm 007
- [ ] **Trần Hoàng Hôn** *(Trưởng nhóm, mạch & ngoại vi OLED/Buzzer/LED)*: sơ đồ nối dây I2C/GPIO, cơ chế chống báo nhầm theo nhiều khung hình liên tiếp, kiểm thử tích hợp & quản lý tiến độ nhóm.
- [ ] **Nguyễn Duy Khang** *(Dữ liệu & tăng cường ảnh thời tiết)*: nguồn & số lượng ảnh cho từng lớp trong 12 lớp, cách chia 70/20/10 tránh rò rỉ dữ liệu cùng cảnh, quy trình và tham số `Albumentations` (mưa, mờ rung, che khuất, thiếu sáng), sẵn sàng mở folder dataset.
- [ ] **Phạm Thành Trung** *(Huấn luyện & so sánh mô hình)*: lý do chọn và so sánh `YOLOv8n`, `YOLOv5u nano`, `MobileNetV2-SSD`; **thuộc lòng định nghĩa và công thức chính xác của `Precision`, `Recall`, `F1-Score`, `mAP@0.5`, `IoU`** *(thầy hỏi công thức rất gắt ở Nhóm 7 & Nhóm 8)*.
- [ ] **Hoàng Cao Sơn** *(Tối ưu hóa TinyML)*: bản chất Structured Pruning (20%–40%) và PTQ Full INT8, vai trò tập calibration 100–200 ảnh, tại sao dung lượng giảm `>= 70%`, độ sụt giảm mAP và cách chuyển thành C-array `.h`.
- [ ] **Vũ Văn Duy** *(Phần cứng & Firmware ESP32-S3)*: IDE/toolchain build và nạp firmware (`ESP-IDF` / `PlatformIO`), định dạng file nạp xuống chip, cách đo thực tế `Latency`, `FPS`, `SRAM/PSRAM/Flash`, dòng tiêu thụ (`mA` khi idle vs. inference) và kết quả soak test 30 phút.

### 5.3. Kịch bản Video Demo chuẩn (học theo Nhóm 6 & Nhóm 22 được thầy khen)
- [ ] Quay rõ thiết bị thật hoàn thiện (hộp gắn ghi-đông chứa ESP32-S3-CAM, màn hình OLED, LED, Buzzer, nguồn 5V).
- [ ] Giới thiệu ngắn gọn bối cảnh/thiết lập test → demo các tình huống nhận diện thành công (điều kiện thường + điều kiện thời tiết khó: thiếu sáng/mưa/che khuất) cho thấy rõ biểu tượng trên OLED và tín hiệu LED/Buzzer.
- [ ] **Thẳng thắn trình bày 1–2 ca thất bại hoặc báo nhầm** và giải thích rõ nguyên nhân kỹ thuật *(giúp phần demo trung thực và thuyết phục cao)*.
