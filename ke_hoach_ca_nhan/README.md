# Kế hoạch công việc còn lại theo từng thành viên (08/12 – 16/12/2026)

- **Đề tài:** Hệ thống nhận diện biển báo giao thông đường bộ Việt Nam cho xe máy trong điều kiện thời tiết phức tạp dựa trên Edge AI & TinyML (`CE340.G12.LT.TTNT` — Nhóm 007)
- **Mốc lập kế hoạch:** Chiều `08/12/2026` (cuối Tuần 7, sau PR #15–#18); **cập nhật tiến độ ngày `10/12/2026`** (sau khi merge PR #20–#24, #27 & chốt Issue #25):
  - **Đã xong (`09–10/12`):** `[T9]-1` ROI Classifier 11 lớp FP32 + `YOLOv8n VR-TSD 640` (**PR #21**), `[S5]` `tflm_device_verified=true` (**PR #20**), `[S6]` Pruning/Pareto SSD (**PR #22**), `[S8]` Full INT8 ROI 11 lớp (**PR #23**), `[K5]-1` rà nhãn lớp 4 & đóng Issue #19 (**PR #24**), `[H11]` cập nhật bảng truy vết, Báo cáo Word & Slide (**PR #27**) — đều đã merge `main`; `[K5]-3` đã mở **PR #26 (Draft)**; **Issue #25** đã chốt theo đề xuất **A + B** của Khang (đưa **C — Dataset v4** vào Hướng phát triển).
  - **Đường găng tiếp theo (`10–15/12`):** (1) Duy nạp đo bo thật ROI 11 lớp INT8 + `mA` + soak 30 phút (`[D8]-2`); (2) Khang thực hiện bước B Issue #25 (gom nhóm toàn cục `vn_dashcam`, rà mắt xuất `clean_val.csv`/`clean_test.csv`) và hoàn thiện PR #26 sau khi Trung/Sơn xuất CSV dự đoán từng crop; (3) Trung/Sơn chấm lại ROI FP32/INT8 & YOLO trên tập sạch (giữ nguyên checkpoint/ngưỡng); (4) Hôn bổ sung song song số tập đầy đủ/tập sạch + số đo bo thật và đóng băng hồ sơ `[H12]`.
- **Các mốc cứng toàn nhóm:**
  - **23h59 ngày 08/12/2026:** Nộp `Báo cáo Tuần 7 CE340.pdf` và **tự chốt phạm vi nội bộ ngay** (không chờ hỏi thầy: thực tế chạy **10 lớp**, nhánh demo chính **ROI Classifier 11 lớp INT8**, lấy log bo + `CSV,alert` làm bằng chứng; báo/cập nhật lại Đề cương nếu cần)
  - **09/12/2026:** Tham dự buổi học về **cách trình bày báo cáo & slide** cùng ThS. Phan Đình Duy, lấy form đăng ký đợt báo cáo (`16/12`, `23/12`, `30/12`)
  - **10/12/2026:** Khóa model ROI Classifier 11 lớp FP32 (`[T9]-1`) và đóng Issue #19 (`[K5]-1`)
  - **12/12/2026 (Cổng kỹ thuật):** Giao ROI Classifier 11 lớp INT8 (`[S8]`) + tự chốt khóa demo trên bàn test hay bật tự định vị nếu đạt trên bo
  - **13–14/12/2026:** Đo xong bo thật (`FPS`, `latency`, `Arena`, `RAM`, `mA`, soak 30 phút), quay video demo 1–2 phút và chốt toàn bộ bảng số liệu
  - **15/12/2026:** Đóng băng Báo cáo đồ án (Word/PDF), 15 Slide, mã nguồn sạch và bản backup ngoài Git
  - **16/12/2026 (hoặc 23/12, 30/12 theo đăng ký):** Bảo vệ & demo trực tiếp Đợt 1 (Tuần 9)

## Ai có thể làm NGAY từ hôm nay (08–09/12) mà KHÔNG cần chờ ai?

| Thành viên | Việc làm ngay không cần chờ | Việc PHẢI CHỜ người khác (chặn đường găng) |
| :--- | :--- | :--- |
| **Trần Hoàng Hôn** (`26410046`) | Nộp `Báo cáo Tuần 7 CE340.pdf` trước `23h59 08/12`; chốt phạm vi nội bộ 10 lớp + cập nhật Đề cương (nếu nộp lại); rà khung chữ Báo cáo (Phương pháp/Giới hạn). | Chỉ chờ buổi `09/12` để nghe cách trình bày báo cáo/slide & lấy link đăng ký lịch báo cáo; chờ PR/log từ **Khang, Trung, Sơn, Duy** để điền Bảng 4.1, 4.2 & Slide 10–12. |
| **Nguyễn Duy Khang** (`26410055`) | Kiểm tra ảnh gốc lớp 4 để đóng **Issue #19** (`P.104`/`P.111`), xuất danh sách ảnh `P.104` trên `val/test`, chốt bảng phân bố `Dataset v3` & `ROI v2`. | Chờ **Trung** (`[T9]-1`) xuất confusion matrix để chọn mẫu lỗi cho `[K5]-3`; nếu chụp thêm ảnh `OV3660` đối chứng thì chờ **Duy** trích frame từ bo thật. |
| **Phạm Thành Trung** (`26410141`) | Train ngay **ROI Classifier 11 lớp** trên `ce340_roi_cls_v2` (dữ liệu đã chốt ở PR #18); tự quyết chạy thêm `YOLO 640` sau khi xong ROI 11 lớp nếu kịp. | Chỉ chờ **Khang** gửi danh sách `P.104` để tách điểm riêng lớp 4 (không chặn tiến độ train/export). |
| **Hoàng Cao Sơn** (`25730061`) | Sửa `tflm_device_verified: true` trong `traffic_sign_model_int8.json` (`[S5]`); chạy Pruning `20/30/40%` trên `mobilenetv2_ssd.keras` thật (`[S6]`). | **Chờ Trung** (`[T9]-1`, `10/12`) giao gói `saved_model/` 11 lớp để nén INT8 `[S8]`; **chờ Duy** giao log bo/dòng `mA` để chốt Pareto cuối. |
| **Vũ Văn Duy** (`26410031`) | Chuẩn bị **USB tester**, rà dây breadboard, build sạch baseline 10 lớp, đo bù `mA` cho `SSD INT8` & chuẩn bị khung/hộp cơ khí demo. | **Chờ Sơn** (`[S8]`, `12/12`) giao `traffic_sign_model_int8.h` 11 lớp để đo `[D8]-2`, soak 30 phút, xuất log `CSV,alert` & quay video demo cuối. |

## Danh sách kế hoạch cá nhân

| STT | Thành viên | MSSV | Vai trò | Kế hoạch chi tiết |
| :-: | :--- | :---: | :--- | :--- |
| 1 | Trần Hoàng Hôn | `26410046` | Trưởng nhóm, ngoại vi, tích hợp & báo cáo | [01_plan_tran_hoang_hon.md](./01_plan_tran_hoang_hon.md) |
| 2 | Nguyễn Duy Khang | `26410055` | Dữ liệu và tăng cường ảnh | [02_plan_nguyen_duy_khang.md](./02_plan_nguyen_duy_khang.md) |
| 3 | Phạm Thành Trung | `26410141` | Huấn luyện và đánh giá mô hình | [03_plan_pham_thanh_trung.md](./03_plan_pham_thanh_trung.md) |
| 4 | Hoàng Cao Sơn | `25730061` | Tối ưu hóa TinyML (INT8, Pruning, Pareto) | [04_plan_hoang_cao_son.md](./04_plan_hoang_cao_son.md) |
| 5 | Vũ Văn Duy | `26410031` | Phần cứng, firmware ESP32-S3 & demo | [05_plan_vu_van_duy.md](./05_plan_vu_van_duy.md) |

## Đường găng phụ thuộc (Critical Path)

```mermaid
flowchart LR
    K5["Khang [K5]-1<br/>Đóng Issue #19 & chốt v3/v2<br/>(09-10/12)"] --> T9["Trung [T9]-1<br/>Train ROI Classifier 11 lớp v2<br/>(09-10/12)"]
    T9 --> S8["Sơn [S8]<br/>Nén INT8 ROI 11 lớp + val check<br/>(10-12/12)"]
    S5["Sơn [S5][S6]<br/>Sửa JSON verified & Pruning/Pareto<br/>(09-11/12)"] --> H11["Hôn [H11]<br/>Truy vết số liệu & review PR<br/>(10-14/12)"]
    S8 --> D8["Duy [D8]-2<br/>Nạp bo đo FPS/Arena/mA/Soak<br/>(10-13/12)"]
    D8 --> D8V["Duy & Nhóm [D8]-3<br/>Hộp/giá đỡ + CSV,alert + Video 1-2p<br/>(13-14/12)"]
    D8 --> S8F["Sơn [S8]<br/>Chốt Pareto & Bảng 4.2<br/>(13-14/12)"]
    D8V --> H12["Hôn & Nhóm [H12]<br/>Báo cáo + Slide + Đóng băng repo<br/>(14-15/12)"]
    S8F --> H12
    H11 --> H12
```

## Tài liệu gốc đối chiếu

- [Kế hoạch thực hiện Tuần 8.md](../K%E1%BA%BF%20ho%E1%BA%A1ch%20th%E1%BB%B1c%20hi%E1%BB%87n%20Tu%E1%BA%A7n%208.md)
- [bang_truy_vet_so_lieu.md](../06_reports_slides/bang_truy_vet_so_lieu.md)
