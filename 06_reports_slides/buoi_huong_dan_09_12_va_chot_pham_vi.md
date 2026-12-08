# Chuẩn bị buổi hướng dẫn 09/12/2026 & Checklist chốt phạm vi demo (`[H10]`, `[H11]`)

- **Phụ trách lập:** Trần Hoàng Hôn (`26410046` — Trưởng nhóm 007)
- **Mốc chuẩn bị:** 08/12/2026 (dùng cho buổi học đồng bộ MS Teams ngày **09/12/2026** cùng ThS. Phan Đình Duy, chuẩn bị bảo vệ Đợt 1 dự kiến **16/12/2026**)
- **Tài liệu đối chiếu:** [`Kế hoạch thực hiện Tuần 7.md`](../K%E1%BA%BF%20ho%E1%BA%A1ch%20th%E1%BB%B1c%20hi%E1%BB%87n%20Tu%E1%BA%A7n%207.md) | [`Kế hoạch thực hiện Tuần 8.md`](../K%E1%BA%BF%20ho%E1%BA%A1ch%20th%E1%BB%B1c%20hi%E1%BB%87n%20Tu%E1%BA%A7n%208.md) | [`bang_truy_vet_so_lieu.md`](./bang_truy_vet_so_lieu.md)

---

## 1. Tóm tắt báo cáo nhanh tại buổi 09/12 (2 phút)

1. **Dữ liệu & phạm vi lớp (đã chốt 06–07/12, PR #18):** Xây dựng `Dataset v3` gồm **3.275 ảnh / 4.177 biển** (349 cụm cảnh, chia 70/20/10 chống rò rỉ frame) và bộ crop `ce340_roi_cls_v2` gồm **5.977 crop `128×128`** (**11 lớp** = 10 biển + `background`). Đã bỏ `R.301a` (`0` mẫu) và `W.209` (`18` biển từ 1 cảnh, không có val/test) thành mẫu âm nền; giữ `P.111` trong lớp 4 `cam_xe_mo_to` và mở **Issue #19** xác minh riêng `P.104`.
2. **Huấn luyện AI đã xác nhận:**
   - Baseline Đợt 1 tốt nhất (`YOLOv5u-nano 320ft`, PR #15): clean `49,06%` val / `34,90%` test `mAP@0.5`; trên 4 kịch bản thời tiết mô phỏng (`329` ảnh/tập, `conf=0,319`) đạt `16,34%–21,29% mAP@0.5`.
   - Bản tham chiếu **ROI Classifier v1** (`MobileNetV2 α=0,50`, `128×128`, 13 đầu ra, PR #16): val `86,75%` Top-1 / `83,35%` Macro-F1; test `80,00%` / `77,76%` trên crop (chưa đạt `85%`). Hiện cần train lại **11 lớp** trên `ce340_roi_cls_v2` vì firmware mới yêu cầu `[1, 11]`.
   - Bộ đề xuất vùng biển bằng màu (`roi_proposals.h`): mới đạt recall `6,69%` tại IoU ≥ 0,5 trên validation (`659` ảnh), chưa dùng làm detector ngoài đường.
3. **Thử nghiệm bo thật ESP32-S3-CAM N16R8 + OV3660 (`[D6]`, PR #17):** Đã nạp `MobileNetV2-SSD` INT8 (`1,85 MB`, giảm `72,78%`, 6 op chuẩn TFLM/ESP-NN): Tensor Arena `657 KB` (PSRAM), `Invoke()` `719 ms`, Pipeline B (QVGA + ROI 160) `767 ms/khung` (`1,3 FPS`), Pipeline C (VGA + ROI 160) `816 ms` (`1,2 FPS`). **Soak test 30 phút** ở phương án B đạt `180` mốc, `38,8–39,8 °C`, PSRAM trống `7.142 KB`, **0 lỗi, không reset**. Chưa đo dòng `mA` (chưa có USB tester).
4. **Còn mở chuyển sang Tuần 8:** train lại ROI Classifier **11 lớp** trên `v2` (`[T9]`) → nén Full INT8 (`[S8]`) → đo bo/mA/soak trên ESP32-S3 (`[D8]`), chốt trạng thái `YOLO 640×640` (`[T7]`), điền bảng Pruning 20%–40% / Pareto (`[S6]`), hoàn thiện báo cáo Word/PDF, slide và video demo 1–2 phút (`[H12]`).

---

## 2. Danh sách câu hỏi xin ý kiến giảng viên ngày 09/12 (`[H10]`)

1. **Về phạm vi 10 lớp so với 12 lớp trong Đề cương:**
   - Hai lớp `R.301a` (`0` mẫu) và `W.209` (`18` bbox từ 1 cảnh) đã được tách làm mẫu âm nền, chuyển bộ dữ liệu & firmware sang **10 lớp biển** có đủ mẫu ở cả train/val/test, và trình bày minh bạch trong phần hạn chế – hướng phát triển. Cách xử lý này có đáp ứng yêu cầu nghiệm thu ngày **16/12** không?
2. **Về kịch bản demo trên bo thật ESP32-S3-CAM khi tự định vị còn hạn chế:**
   - Do `MobileNetV2-SSD` INT8 trên chip mới đạt `1,3 FPS` (`767 ms`) và bộ đề xuất vùng bằng màu mới đạt recall `6,69%`, nếu đến cổng quyết định **12/12** chưa có detector 1 lớp đạt ngưỡng khả thi trên bo thật, nhóm xin phép demo kịch bản **ROI Classifier 11 lớp INT8** đặt biển/ảnh cắt trong vùng quan sát cố định trên bàn test (kèm cảnh báo OLED SH1106 + LED + còi PWM + chống báo nhầm 3 khung + phát hiện che camera), và phân tách rõ trong báo cáo phần *phân loại ROI* với *tự định vị toàn khung hình*. Phương án demo kiểm soát như vậy có được thầy chấp thuận cho buổi bảo vệ **16/12** không?
3. **Về mức độ ưu tiên trong Tuần 8 (09–15/12):**
   - Với quỹ thời gian còn 1 tuần, giữa việc tập trung hoàn tất **ROI Classifier 11 lớp INT8 chạy thật trên bo (< 150 ms) + đo mA + Pruning/Pareto** với việc train bổ sung **YOLO 640×640** trên GPU để đối chứng, thầy có yêu cầu bắt buộc phải có cả YOLO 640×640 trên Dataset v3 không?
4. **Về hình thức nộp & bảo vệ Đợt 1 ngày 16/12/2026:**
   - Quy cách nộp bản cuối (file Word/PDF quyển báo cáo, slide, mã nguồn, video demo dự phòng) và thời lượng trình bày + demo phần cứng trực tiếp của mỗi nhóm trong buổi **16/12** như thế nào?

---

## 3. Biên bản góp ý buổi hướng dẫn ngày 09/12/2026 *(điền trực tiếp khi họp)*

- **Thời gian:** 09/12/2026 | **Hình thức:** MS Teams (Buổi 8 CE340)
- **Giảng viên hướng dẫn:** ThS. Phan Đình Duy
- **Thành viên tham dự:** Trần Hoàng Hôn, Nguyễn Duy Khang, Phạm Thành Trung, Vũ Văn Duy, Hoàng Cao Sơn

| STT | Nội dung góp ý / yêu cầu từ giảng viên | Quyết định chốt của nhóm | Người phụ trách | Hạn hoàn thành |
| :-: | :--- | :--- | :--- | :---: |
| 1 | *[Điền góp ý về phạm vi 10 lớp / `P.104`–`P.111`]* | | Khang / Hôn | |
| 2 | *[Điền góp ý về kịch bản demo ROI vs detector]* | | Trung / Duy / Hôn | |
| 3 | *[Điền góp ý về YOLO 640 / TinyML / Pruning Pareto]* | | Trung / Sơn | |
| 4 | *[Điền góp ý về cấu trúc Báo cáo đồ án & 15 Slide]* | | Hôn & cả nhóm | |
| 5 | *[Điền quy định nộp hồ sơ & lịch demo 16/12]* | | Cả nhóm | |

---

## 4. Checklist chốt phạm vi demo & điều phối Tuần 8 (`09/12 – 15/12/2026`, `[H11]`)

> **Nguyên tắc khóa phạm vi:** Không cam kết tính năng chưa có bằng chứng chạy thật hoặc đo kiểm trên validation/bo mạch. Mọi số liệu đưa vào báo cáo và slide phải truy vết được trong [`bang_truy_vet_so_lieu.md`](./bang_truy_vet_so_lieu.md).

| Mã việc | Đầu việc cần chốt & thực hiện | Người phụ trách | Thời hạn | Trạng thái (08/12) | Bằng chứng nghiệm thu bắt buộc |
| :---: | :--- | :--- | :---: | :---: | :--- |
| `[H10]` | Xuất PDF và nộp **Báo cáo Tuần 7** | Trần Hoàng Hôn | **08/12** (23h59) | Đã xuất PDF (`Báo cáo Tuần 7 CE340.pdf`), sẵn sàng nộp | File `.docx`/`.pdf` và xác nhận đã nộp |
| `[K5]-1` | Đóng **Issue #19**: xác minh `P.104` vs `P.111`, tách số liệu `P.104`, chốt bảng phân bố `Dataset v3` & `ce340_roi_cls_v2` | Nguyễn Duy Khang | **09–10/12** | Đang mở (Issue #19) | Comment/PR đóng Issue #19 + bảng phân bố theo split |
| `[T9]-1` | Train lại **ROI Classifier 11 lớp** trên `ce340_roi_cls_v2` (`[1, 11]`, `batch=1`) + calibration từ `train` | Phạm Thành Trung | **09–10/12** | Chờ chạy (bản hiện có là 13 lớp v1) | Gói SavedModel/Keras `batch=1`, checksum, metrics val/test, confusion matrix |
| `[T9]-2` | Chốt trạng thái **YOLO `640×640`** (eval clean + 4 weather hoặc khóa baseline `320ft`) | Phạm Thành Trung | **10–11/12** | Chưa có log/checkpoint | CSV kết quả + đường dẫn checkpoint hoặc quyết định khóa scope |
| `[S5]` | Cập nhật cờ `tflm_device_verified` trong `traffic_sign_model_int8.json` theo log `[D6]` | Hoàng Cao Sơn | **09/12** | Đang để `false` | PR cập nhật JSON khớp SHA256 `8aab8e5c...` |
| `[S6]` | Chạy **Structured Pruning 20%–40%** trên `mobilenetv2_ssd.keras` & lập Pareto | Hoàng Cao Sơn | **09–11/12** | Đang `*TBD*` | Bảng số liệu đủ cột trong `quantization_tradeoff_report.md`, `pareto_tradeoff.png`, `pareto_summary.json` |
| `[S8]` | Nén **Full INT8** cho ROI Classifier 11 lớp từ `[T9]-1`, đối chiếu FP32/INT8 trên validation, xuất `.h` (`alignas(16)`) | Hoàng Cao Sơn | **10–12/12** | Chờ model từ `[T9]-1` | `.tflite`, `.h`, `.json`, danh sách 100% ops ESP-NN, báo cáo sai lệch val |
| `[D8]-1` | Chuẩn bị **USB tester** (đo bù `mA` SSD nếu cần), build sạch baseline 10 lớp & kiểm tra dây/camera/OLED/LED/còi | Vũ Văn Duy | **09–10/12** | Sẵn sàng làm ngay | Log build sạch + ảnh setup + xác nhận thiết bị đo `mA` |
| `[D8]-2` | Nạp **ROI Classifier 11 lớp INT8** từ `[S8]`, đo Arena/FPS/latency/**mA**, chạy **soak 30 phút**, xuất `bench_report.py` | Vũ Văn Duy | **10–13/12** | Chờ `.h` từ `[S8]` | File `bench_roi_cls.csv`, báo cáo/biểu đồ `bench_report.py`, ảnh/log dòng `mA` |
| `[T9][K5]` | **Cổng quyết định tự định vị:** đánh giá detector 1 lớp hoặc ảnh camera `OV3660` độc lập (nếu buổi 09/12 duyệt làm) | Trung, Khang, Duy | **Chậm nhất 12/12** | Proposal màu `6,69%` (không đạt) | Báo cáo validation recall/latency; khóa chọn 2 bước hoặc ROI kiểm soát |
| `[H11]` | Cập nhật hoàn chỉnh bảng truy vết số liệu & đối chiếu chéo AI – TinyML – Nhúng | Trần Hoàng Hôn | **10–14/12** | Đã lập khung `bang_truy_vet_so_lieu.md` | Không còn số liệu thiếu nguồn hoặc mâu thuẫn giữa các báo cáo |
| `[D8]-3` | Lắp giá đỡ/hộp bảo vệ demo, test cảnh báo bàn & quay video kiểm thử 1–2 phút | Vũ Văn Duy & cả nhóm | **13–14/12** | Chờ `[D8]-2` | Video demo 1–2 phút + log `CSV,alert` đếm đúng/nhầm/sót |
| `[H12]` | Hoàn thiện `Báo cáo Đồ án CE340 Nhóm 007.docx`/PDF, 15 Slide, `README`, review chéo & đóng băng repo | Trần Hoàng Hôn & cả nhóm | **14–15/12** | Khung báo cáo/slide đã cập nhật mốc 08/12 | Bộ hồ sơ mở chuẩn, hết `[CẬP NHẬT]`, tag/backup bản nộp trước **16/12** |

---

## 5. Cổng quyết định & phương án dự phòng ngày 12/12 → 16/12

1. **Nếu ROI Classifier 11 lớp INT8 chạy đạt `< 150 ms` / `>= 5 FPS` trên ESP32-S3:** Dùng làm cấu hình demo chính thức; phân tích rõ so sánh với SSD INT8 (`767 ms`, `1,3 FPS`) để chứng minh hiệu quả tối ưu bộ nhớ/độ trễ.
2. **Nếu chưa có bộ tự định vị đạt ngưỡng trước 12/12:** Demo phân loại ROI trong vùng quan sát cố định trên bàn test (`QVGA/VGA`), trình bày minh bạch giới hạn theo số đo `6,69%` recall của proposal màu và nêu hướng phát triển detector 1 lớp.
3. **Nếu chưa kịp đóng hộp gắn xe ngoài trời:** Demo tĩnh trên bàn với nguồn `5V/2A` ổn định và giá đỡ cố định, chuẩn bị sẵn video quay trước (`1–2 phút`) làm phương án dự phòng khi trình chiếu ngày **16/12**.
