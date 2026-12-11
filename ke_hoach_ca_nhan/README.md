# Kế hoạch công việc còn lại theo từng thành viên (08/12 – 16/12/2026)

- **Đề tài:** Hệ thống nhận diện biển báo giao thông đường bộ Việt Nam cho xe máy trong điều kiện thời tiết phức tạp dựa trên Edge AI & TinyML (`CE340.G12.LT.TTNT` — Nhóm 007)
- **Mốc lập kế hoạch:** Chiều `08/12/2026` (cuối Tuần 7, sau PR #15–#18); **cập nhật tiến độ ngày `11/12/2026`** (sau khi merge PR #20–#24, #27, **PR #29**, **PR #30** & đẩy commit `1817477`):
  - **Đã xong (`09–11/12`):** `[T9]-1` ROI Classifier 11 lớp FP32 + `YOLOv8n VR-TSD 640` (**PR #21**), `[S5]` `tflm_device_verified=true` (**PR #20**), `[S6]` Pruning/Pareto SSD (**PR #22**), `[S8]` Full INT8 ROI 11 lớp (**PR #23**), `[K5]-1` rà nhãn lớp 4 & đóng Issue #19 (**PR #24**), **Issue #25 bước B phần dữ liệu** (`clean_val.csv`/`clean_test.csv`, **PR #29**), xuất đủ 4 tệp CSV dự đoán từng crop FP32 & INT8 (commit `1817477` — gỡ chặn **PR #26**), **Issue #25 bước B phần chấm mô hình + 4 kịch bản thời tiết YOLO** (**PR #30**, đã review & khớp `0,00 pp` với đối chiếu ROI `[H11]`), đồng bộ truy vết / Báo cáo Word / Slide / kịch bản demo (`[H11]`).
  - **Đường găng tiếp theo (`11–15/12`):** (1) **Duy** nạp đo bo thật ROI 11 lớp INT8 + `mA` + soak 30 phút (`[D8]-2`); (2) **Khang** hoàn thiện & bỏ Draft **PR #26** (`[K5]-3`, đã có 4 CSV dự đoán); (3) **Sơn** phối hợp Duy hoàn thiện Pareto cuối sau `[D8]-2`; (4) **Hôn** cập nhật số đo bo thật `[D8]-2`, điền ghi chú buổi `09/12` + lịch bảo vệ, ghép ảnh/video demo và đóng băng hồ sơ `[H12]`.
- **Các mốc cứng toàn nhóm:**
  - **23h59 ngày 08/12/2026:** Nộp `Báo cáo Tuần 7 CE340.pdf` và **tự chốt phạm vi nội bộ ngay** (không chờ hỏi thầy: thực tế chạy **10 lớp**, nhánh demo chính **ROI Classifier 11 lớp INT8**, lấy log bo + `CSV,alert` làm bằng chứng; báo/cập nhật lại Đề cương nếu cần)
  - **09/12/2026:** Tham dự buổi học về **cách trình bày báo cáo & slide** cùng ThS. Phan Đình Duy, lấy form đăng ký đợt báo cáo (`16/12`, `23/12`, `30/12`)
  - **10/12/2026:** Khóa model ROI Classifier 11 lớp FP32 (`[T9]-1`) và đóng Issue #19 (`[K5]-1`)
  - **12/12/2026 (Cổng kỹ thuật):** Giao ROI Classifier 11 lớp INT8 (`[S8]`) + tự chốt khóa demo trên bàn test hay bật tự định vị nếu đạt trên bo
  - **13–14/12/2026:** Đo xong bo thật (`FPS`, `latency`, `Arena`, `RAM`, `mA`, soak 30 phút), quay video demo 1–2 phút và chốt toàn bộ bảng số liệu
  - **15/12/2026:** Đóng băng Báo cáo đồ án (Word/PDF), 15 Slide, mã nguồn sạch và bản backup ngoài Git
  - **16/12/2026 (hoặc 23/12, 30/12 theo đăng ký):** Bảo vệ & demo trực tiếp Đợt 1 (Tuần 9)

## Ai có thể làm NGAY từ 11/12 mà KHÔNG cần chờ ai?

| Thành viên | Việc làm ngay (11/12, không cần chờ) | Việc PHẢI CHỜ người khác (chặn đường găng) |
| :--- | :--- | :--- |
| **Vũ Văn Duy** (`26410031`) *(Đường găng số 1)* | **Đã gỡ chặn từ `[S8]` (PR #23):** nạp ngay `traffic_sign_model_int8.h` của **ROI Classifier 11 lớp INT8** (`0,99 MB`) lên ESP32-S3-CAM để đo `[D8]-2` (`Arena`, `Invoke`, `FPS`, `RAM/PSRAM`, `mA` qua USB tester, soak 30 phút), đo bù `mA` cho `SSD INT8` (`[D6]`), hiệu chỉnh `traffic_sign_alert` và làm giá đỡ/hộp demo. | Chờ **Khang** (`[K5]-3`, PR #26) chốt bộ mẫu đại diện (ca dễ + ca khó) để quay video demo 1–2 phút và xuất `CSV,alert` cuối (`13–14/12`). |
| **Nguyễn Duy Khang** (`26410055`) | **Đã gỡ chặn PR #26 từ commit `1817477` (`11/12`):** dùng 4 file `roi_classifier*_predictions_{val,test}.csv` đã có trên `main` để kiểm chứng `H1–H5`, chốt bộ mẫu test bàn cho Duy và bỏ Draft **PR #26** (`[K5]-3`) trước `13/12`. *(PR #29 bước B Issue #25 đã xong và merge!)* | Rà khớp bản ghép Báo cáo/Slide cuối cùng cùng **Hôn** (`14–15/12`). |
| **Phạm Thành Trung** (`26410141`) | **Đã xong PR #30 (`11/12`, bước B Issue #25 + 4 weather YOLO)!** Phối hợp **Duy** chốt cổng kỹ thuật `12/12` (`[T9]-3`); tùy chọn chạy lại kịch bản `rain` sau bản vá `BGR→RGB` nếu có thời gian; rà cuối số liệu/slide (`[T9]-4`). | Không còn bị chặn đầu vào; chỉ hỗ trợ nếu đo bo `[D8]-2` cần bản nhẹ hơn (`α=0,35` / `96×96`). |
| **Hoàng Cao Sơn** (`25730061`) | Ghi nhận đối chiếu tập sạch ROI INT8 (đã khớp `0,00 pp` giữa PR #30 và `[H11]`, chênh lệch nhẹ CSV `1817477` vs PR #23 đã làm rõ ở PR #26); đồng hành cùng **Duy** khi nạp đo bo thật `[D8]-2`. | **Chờ Duy** giao log bo thật ROI INT8 & dòng `mA` (`[D8]-2`) để cập nhật `tflm_device_verified: true`, bảng Pareto & `pareto_tradeoff.png` cuối. |
| **Trần Hoàng Hôn** (`26410046`) | Điền ghi chú buổi hướng dẫn `09/12` & xác nhận ngày bảo vệ đã đăng ký; đôn đốc `[D8]-2` & PR #26; chủ trì chốt Cổng kỹ thuật `12/12` (đã soạn sẵn dự thảo checklist). *(Đã xong review/vá PR #30, sinh & chèn `Hình 4.3`–`4.4` Tuần 8 vào Word kèm tự cập nhật Mục lục/Danh mục hình-bảng, nhúng đủ Speaker Notes `15/15` Slide và đồng bộ toàn bộ kế hoạch cá nhân.)* | Chờ **Duy** (`[D8]-2` log bo/mA/ảnh/video), **Khang** (merge PR #26) và **Sơn** (Pareto cuối) để xóa 2 mục `[CẬP NHẬT]` cuối cùng và đóng băng hồ sơ `[H12]` (`15/12`). |

## Danh sách kế hoạch cá nhân

| STT | Thành viên | MSSV | Vai trò | Kế hoạch chi tiết |
| :-: | :--- | :---: | :--- | :--- |
| 1 | Trần Hoàng Hôn | `26410046` | Trưởng nhóm, ngoại vi, tích hợp & báo cáo | [01_plan_tran_hoang_hon.md](./01_plan_tran_hoang_hon.md) |
| 2 | Nguyễn Duy Khang | `26410055` | Dữ liệu và tăng cường ảnh | [02_plan_nguyen_duy_khang.md](./02_plan_nguyen_duy_khang.md) |
| 3 | Phạm Thành Trung | `26410141` | Huấn luyện và đánh giá mô hình | [03_plan_pham_thanh_trung.md](./03_plan_pham_thanh_trung.md) |
| 4 | Hoàng Cao Sơn | `25730061` | Tối ưu hóa TinyML (INT8, Pruning, Pareto) | [04_plan_hoang_cao_son.md](./04_plan_hoang_cao_son.md) |
| 5 | Vũ Văn Duy | `26410031` | Phần cứng, firmware ESP32-S3 & demo | [05_plan_vu_van_duy.md](./05_plan_vu_van_duy.md) |

## Đường găng phụ thuộc (Critical Path — cập nhật 11/12)

```mermaid
flowchart LR
    T9["✅ Trung [T9]-1<br/>ROI 11 lớp FP32 + YOLO 640<br/>(PR #21 đã merge)"] --> S8["✅ Sơn [S8]<br/>Full INT8 ROI 11 lớp 0,99 MB<br/>(PR #23 đã merge)"]
    S56["✅ Sơn [S5][S6]<br/>SSD verified + Pruning/Pareto<br/>(PR #20/#22 đã merge)"] --> H11["✅ Hôn [H11]<br/>Truy vết + Báo cáo/Slide đợt 2<br/>(đồng bộ 11/12)"]
    K51["✅ Khang [K5]-1<br/>Đóng Issue #19<br/>(PR #24 đã merge)"] --> I25B["✅ Khang [Issue #25 B]<br/>clean_val / clean_test<br/>(PR #29 đã merge 11/12)"]
    I25B --> EVALB["✅ Trung [Issue #25 B + Weather]<br/>ROI sạch + YOLO sạch + 4 weather<br/>(PR #30 đã merge 11/12)"]
    T9 --> PRED["✅ Hôn (1817477)<br/>Xuất 4 CSV dự đoán FP32/INT8<br/>(đã lên main 11/12)"]
    S8 --> PRED
    PRED --> K53["Khang [K5]-3 (PR #26)<br/>Kiểm chứng H1-H5 & bộ mẫu bàn<br/>(11-13/12)"]
    S8 --> D8["🔥 Duy [D8]-2 (Đường găng #1)<br/>Nạp bo đo FPS/Arena/mA/Soak<br/>(11-13/12)"]
    D8 --> D8V["Duy & Nhóm [D8]-3<br/>Hộp/giá đỡ + CSV,alert + Video 1-2p<br/>(13-14/12)"]
    K53 --> D8V
    D8 --> S8F["Sơn [S8]<br/>Chốt Pareto & Bảng 4.2 cuối<br/>(13-14/12)"]
    D8V --> H12["Hôn & Nhóm [H12]<br/>Báo cáo + Slide + Đóng băng repo<br/>(14-15/12)"]
    S8F --> H12
    EVALB --> H12
    H11 --> H12
```

## Tài liệu gốc đối chiếu

- [Kế hoạch thực hiện Tuần 8.md](../K%E1%BA%BF%20ho%E1%BA%A1ch%20th%E1%BB%B1c%20hi%E1%BB%87n%20Tu%E1%BA%A7n%208.md)
- [bang_truy_vet_so_lieu.md](../06_reports_slides/bang_truy_vet_so_lieu.md)
