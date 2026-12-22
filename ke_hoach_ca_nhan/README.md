# Kế hoạch công việc còn lại theo từng thành viên (08/12 – 23/12/2026)

- **Cập nhật điều phối cuối: tối 21/12/2026** *(ưu tiên cao nhất — bám sát [Kế hoạch chỉnh sửa đồ án trước bảo vệ CE340.md](../K%E1%BA%BF%20ho%E1%BA%A1ch%20ch%E1%BB%89nh%20s%E1%BB%ADa%20%C4%91%E1%BB%93%20%C3%A1n%20tr%C6%B0%E1%BB%9Bc%20b%E1%BA%A3o%20v%E1%BB%87%20CE340.md)):* Toàn bộ phần xử lý trên máy của **7/7 bước** đã hoàn tất (Báo cáo Word/PDF 38 trang sạch thuật ngữ nội bộ + sơ đồ nối dây `Hình 3.2`, bộ **20 slide** kèm Slide Phụ lục 20 & Speaker Notes đồng bộ, kịch bản 10 phút `.md`/`.docx`, `154 passed` + `d8_roi_preflight.py OK`, đủ 3 tài liệu hướng dẫn Bước 3, 6, 7). **Không** huấn luyện lại mô hình, **không** sửa firmware đang ổn định.
- **Lịch chốt cuối ngày 22/12 → Bảo vệ 23/12/2026:**
  - **12:00 (22/12):** **Duy** bàn giao `Demo_CE340_Nhom007.mp4` + 2–3 ảnh mạch/OLED thật (Bước 3) & chốt có/không USB tester đo `mA` (Bước 6).
  - **15:00 (22/12):** **Hôn** rà thư mục Google Drive nộp lớp CE340 + quyền chia sẻ GVHD; **Khang** kiểm tra ẩn danh link Roboflow (Bước 4).
  - **18:00 (22/12):** **Hôn** (phối hợp **Sơn** nếu có số `mA`) ghép ảnh thật, `F9` cập nhật Mục lục, xuất PDF bản cuối, chép video vào `03 Sản phẩm/03 Video demo/`, tải đè Drive & `git push` (Bước 5).
  - **20:00 – 21:00 (22/12):** **Đủ 5/5 thành viên** họp diễn tập 60 phút (test Share Screen/Audio, 2 lượt bấm giờ `9:30–10:00` + `2–3p` demo, chốt rà thuật ngữ Mục 1.4.4, hỏi đáp nhanh 10 câu tủ — Bước 7) và đóng băng hồ sơ.
  - **23/12/2026:** Bảo vệ đồ án & demo trực tiếp trên bàn cố định (có sẵn video dự phòng).

## Việc còn lại theo thành viên — cập nhật tối 21/12/2026

| Thành viên | Đã hoàn tất đến tối 21/12 | Việc còn lại bắt buộc (`22–23/12`) | Hạn chót |
| :--- | :--- | :--- | :---: |
| **Trần Hoàng Hôn** (`26410046`) | Lọc sạch Word/PDF/20 Slide, chèn sơ đồ nối dây, thêm Slide 20, cập nhật Mục lục & `LINK_TAI_DU_LIEU.txt` + Excel tiến độ, test `154 passed`, soạn đủ hướng dẫn Bước 3/6/7 & kịch bản 10p `.md`/`.docx`. | (1) Rà thư mục Drive nộp lớp & quyền GVHD; (2) Ghép ảnh thật + video Duy gửi (và số `mA` nếu có), `F9` xuất PDF bản cuối, tải đè Drive & `git push`; (3) Tự rà thuật ngữ Slide 1–3, 13–16 & gửi tin hẹn họp; (4) Chủ trì diễn tập 2 lượt (`20:00`) & điều khiển slide/fallback sáng `23/12`. | `15:00` / `18:00` / `20:00` ngày **22/12** |
| **Nguyễn Duy Khang** (`26410055`) | Xong Dataset v3/ROI v2, PR #24 (`P.104/P.111`), PR #26 (63 mẫu bàn), PR #29 (tập sạch SIFT/FLANN), PR #35 (tập ngoài), PR #36 (`ghi_chu_van_dap_du_lieu.md`); đã lọc sạch mã nội bộ trên Word & Slide 9, 17. | (1) Mở thử link Roboflow trên **Chrome ẩn danh** xác nhận công khai bình thường và báo Hôn; (2) Tự rà thuật ngữ Slide 9 & 17 (Mục 1.4.4), đọc lời thoại Slide 9 (`55s`), ôn Q&A & mở sẵn thư mục 5s; (3) Tham gia diễn tập `20:00` & bảo vệ `23/12`. | `15:00` / `20:00` ngày **22/12** |
| **Phạm Thành Trung** (`26410141`) | Xong toàn bộ benchmark ROI/YOLO/3 baseline/tập sạch/4 thời tiết, đối chiếu 18/12; đã tái tạo Hình 4.3 & 4.4 sạch, đồng nhất Bảng 4.1 & hoàn thiện Slide Phụ lục 20. | (1) Đọc lời thoại Slide 10 (`60s`) & Note Slide 20, tự rà thuật ngữ (Mục 1.4.4); (2) **Ôn thuộc lòng 5 công thức** `Precision`, `Recall`, `F1-Score`, `IoU`, `mAP@0.5`; (3) Mở sẵn thư mục biểu đồ/CSV 5s; (4) Tham gia diễn tập `20:00` & bảo vệ `23/12`. | `20:00` ngày **22/12** |
| **Hoàng Cao Sơn** (`25730061`) | Xong INT8 (`0,99 MB`, `63,94%`), Pruning, `ESP-NN 1.6.0`, `Student KD 64×64`; đã lọc sạch `S8`/changelog trên Phụ lục, Bảng 4.2, Slide 5/11/12/18/19 và chốt lập luận năng lượng `E = P × t`. | (1) Nếu Duy đo được `mA` trước `12:00`, phối hợp Hôn cập nhật Bảng 4.2/JSON/Slide 11 trước `18:00` (không thì chốt Phương án B); (2) Rà thuật ngữ Slide 4, 5, 11a, 12, 18, 19, đọc lời thoại, ôn Q&A & mở sẵn thư mục `.tflite`/`.h` + lệnh `roi_int8_evidence.py`; (3) Tham gia diễn tập `20:00` & bảo vệ `23/12`. | `17:00` *(nếu có mA)* / `20:00` ngày **22/12** |
| **Vũ Văn Duy** (`26410031`) *(Đường găng 22/12)* | Xong đo bo thật (`283,6–283,7 ms`/`3,3 FPS`/soak 30p 0 lỗi), `27/27`, `16,7×` FP32 vs INT8, `ESP-NN 1.6.0`, `Student KD`; đã chốt nhiệt độ (`38,8–39,8 °C` SSD & `42,8–45,8 °C` ROI) và có sẵn hướng dẫn Bước 3 & Bước 6. | (1) Quay & gửi **`Demo_CE340_Nhom007.mp4`** (`2–3p`, 1080p, có tiếng Buzzer, đủ ca đúng + `Mute` + 1–2 ca lỗi + Serial) + **2–3 ảnh mạch/OLED thật** dạng HD/File; (2) Chốt có/không USB tester đo `Idle/Active mA`; (3) Khóa đồ dự phòng (`5V/2A`, 2 cáp USB, biển in giấy nhám, `.bin` sạch), rà thuật ngữ Slide 6–8, 11b & mở sẵn Serial + `d8_roi_preflight.py`; (4) Diễn tập `20:00` & demo bảo vệ `23/12`. | **`12:00` trưa** *(video/ảnh/mA)* / `20:00` ngày **22/12** |

---

## Lịch sử điều phối trước đó (17/12/2026 — giữ tham chiếu)

- **Cập nhật điều phối: 17/12/2026** (sau khi merge **PR #33–#36**, đồng bộ metadata TinyML `[S9]`, kiểm tra tập ngoài `jbfbz`, lập ghi chú Q&A dữ liệu `[K6]` và đóng gói bộ nộp `Nộp đồ án cuối kỳ/` tại commit `d81ea38` / `b2ca05b`). Các mốc 08–17/12 đã hoàn tất ở phần lịch sử bên dưới không còn là đầu việc phải làm lại; các hạng mục chưa có minh chứng (log sau PR #32, dòng `mA`, video demo) tiếp tục xử lý hoặc khóa theo cổng fallback trước khi đóng băng.
- **Mục tiêu chung:** hoàn tất bổ sung video/log (nếu có), rà soát chéo hồ sơ và đồng bộ bộ nộp trước tối **20/12**; diễn tập tối thiểu 2 lượt ngày **21–22/12** và đóng băng tối **22/12**; bảo vệ ngày **23/12/2026**. Không mở rộng tính năng hoặc thay mô hình sát ngày bảo vệ.

## Việc còn lại theo thành viên — cập nhật 17/12

| Thành viên | Đã hoàn tất đến 17/12 (trên `main`) | Việc còn lại ưu tiên (`18–23/12`) | Hạn |
| :--- | :--- | :--- | :--- |
| **Trần Hoàng Hôn** | Hoàn thiện Word/PDF, 16 slide kèm Speaker Notes (sạch placeholder), đóng gói `Nộp đồ án cuối kỳ/` (`d81ea38`, `b2ca05b`), đồng bộ `bang_truy_vet_so_lieu.md` & kịch bản thuyết trình 10 phút (`.md` + `.docx`) lên mốc 17/12 (16 slide). | Nhận xác nhận log sau PR #32 / `mA` (`18/12`) và video từ Duy; gom review chéo cả nhóm (`19/12`); ghép video và đồng bộ cả 2 thư mục `Nộp đồ án cuối kỳ` (gốc & `Đồ án/`, `20/12`); chạy kiểm thử cuối; điều hành ≥ 2 lượt diễn tập và bảo vệ. | Kiểm chứng/chốt log `18/12`; review & đồng bộ gói nộp `19–20/12`; diễn tập & đóng băng `21–22/12` |
| **Nguyễn Duy Khang** | Xong PR #24 (`Issue #19`), PR #26 (`[K5]-3` 63 mẫu), PR #29 (`Issue #25 B`), PR #35 (khảo sát v4 & `jbfbz`), PR #36 (`ghi_chu_van_dap_du_lieu.md`). | Rà chéo lần cuối số liệu dữ liệu/giới hạn trong Word, Slide 9 & Slide 16 (đảm bảo ảnh minh họa dùng `roboflow_vn`, khớp ghi chú giấy phép); hoàn thiện Q&A sau review nhóm; phối hợp Duy bộ mẫu 63 crop khi quay video; tham gia diễn tập & bảo vệ. | Rà chéo `18–19/12`; diễn tập `21–22/12` |
| **Phạm Thành Trung** | Xong PR #21, #30 (ROI v2, YOLO 640, tập sạch & 4 weather), kiểm tra chéo `jbfbz` (PR #35). | Rà chéo lần cuối Bảng 4.1 Word, Slide 10 & Slide 16 khớp CSV/JSON nguồn (tách bạch crop vs detector, host vs board, `S8` vs `s9b` và `jbfbz`); chạy `03_models_benchmark/tests` nếu có chỉnh sửa; chuẩn bị Q&A mô hình và diễn tập. | Rà chéo `18–19/12`; diễn tập `21–22/12` |
| **Hoàng Cao Sơn** | Xong PR #20, #22, #23 và PR #34 (`[S9]` đồng bộ `roi_classifier_model_int8.json` theo log 12/12 pre-PR #32), kiểm tra checksum gói nộp `b2ca05b`. | Cập nhật `post_pr32_reverified` / `current_ma` nếu Duy có log mới ngày `18/12` (nếu không thì giữ nguyên `false`/`null`); rà chéo lần cuối Bảng 4.2 Word & Slide 11; chạy `04_tinyml_optimization/tests` + `d8_roi_preflight.py` nếu có thay đổi; chuẩn bị Q&A TinyML và diễn tập. | Cập nhật/rà chéo `18–19/12`; diễn tập `21–22/12` |
| **Vũ Văn Duy** | Xong đo bo ROI 11 lớp INT8 ngày 12/12 (`301,7 ms` / `3,3 FPS`, soak 30p 0 lỗi), demo 63 mẫu & 3 vòng `27/27` (`8c72027`), A/B `S8` vs `s9b` ngày 13/12 (chốt giữ `S8`). | (1) Chốt chạy/đo lại sau PR #32 + `mA` nếu có USB tester, hoặc xác nhận giữ nguyên bản `8c72027` (`18/12`); (2) Kiểm tra nhánh che tay `CAMERA BI CHE` (`≥ 3 s`); (3) Quay **video demo thực tế** (và video trình bày nếu cần) bổ sung vào 2 thư mục đang trống trong `Nộp đồ án cuối kỳ/`; (4) Khóa đồ dự phòng (`5V/2A`, 2 cáp USB, biển in giấy nhám, `.bin` `8c72027`); (5) Diễn tập 2 lượt demo & fallback. | Chốt log/`mA` `18/12`; video & khóa demo `19–20/12`; diễn tập `21–22/12` |

### Các mốc và phụ thuộc chung

1. **18/12:** Duy gửi log đo sau PR #32 / `mA` (nếu có) hoặc xác nhận giữ nguyên cấu hình `8c72027` ngày 12/12; kiểm tra nhánh che tay `CAMERA BI CHE`. Sơn chỉ cập nhật `roi_classifier_model_int8.json` nếu có log gốc mới.
2. **19/12:** Khang, Trung, Sơn hoàn tất review chéo Word/PDF/Slide; Hôn tổng hợp chỉnh sửa (nếu có) trước khi đồng bộ gói nộp.
3. **20/12:** Bổ sung file vào `03 Sản phẩm/03 Video demo/` (và `02 Trình bày/Video trình bày/` nếu có), đồng bộ cả 2 thư mục `Nộp đồ án cuối kỳ`, khóa bộ demo bàn/đồ dự phòng và kiểm tra mở file trên máy khác.
4. **21–22/12:** Diễn tập ít nhất **2 lượt** (bấm giờ chặt 10 phút cho Slide 1–14, luyện demo trực tiếp + chuyển fallback video, ôn Q&A theo `ghi_chu_van_dap_du_lieu.md` & `kich_ban_demo_va_thuyet_trinh.md`); chạy kiểm thử cuối và đóng băng tối **22/12**.
5. **23/12:** Bảo vệ theo lịch đã đăng ký; demo trên bàn/giá đỡ cố định, không thử nghiệm trên đường công cộng.

- **Cổng fallback:** Nếu đến hết **18/12** chưa có log bo sau PR #32 hoặc chưa có USB tester đo `mA`, giữ nguyên trạng thái đã khóa trong Báo cáo/Slide (`pre-PR #32` `8c72027`, `mA: Chưa đo`, `post_pr32_reverified: false`), tập trung hoàn tất **video demo** và diễn tập bảo vệ.

- **Đề tài:** Hệ thống nhận diện biển báo giao thông đường bộ Việt Nam cho xe máy trong điều kiện thời tiết phức tạp dựa trên Edge AI & TinyML (`CE340.G12.LT.TTNT` — Nhóm 007)
- **Mốc lập kế hoạch:** Chiều `08/12/2026` (cuối Tuần 7, sau PR #15–#18); **cập nhật tiến độ ngày `11/12/2026`** (sau khi merge PR #20–#24, #27, **PR #29**, **PR #30** & đẩy commit `1817477`):
  - **Đã xong (`09–11/12`):** `[T9]-1` ROI Classifier 11 lớp FP32 + `YOLOv8n VR-TSD 640` (**PR #21**), `[S5]` `tflm_device_verified=true` (**PR #20**), `[S6]` Pruning/Pareto SSD (**PR #22**), `[S8]` Full INT8 ROI 11 lớp (**PR #23**), `[K5]-1` rà nhãn lớp 4 & đóng Issue #19 (**PR #24**), **Issue #25 bước B phần dữ liệu** (`clean_val.csv`/`clean_test.csv`, **PR #29**), xuất đủ 4 tệp CSV dự đoán từng crop FP32 & INT8 (commit `1817477` — gỡ chặn **PR #26**), **Issue #25 bước B phần chấm mô hình + 4 kịch bản thời tiết YOLO** (**PR #30**, đã review & khớp `0,00 pp` với đối chiếu ROI `[H11]`), đồng bộ truy vết / Báo cáo Word / Slide / kịch bản demo (`[H11]`).
  - **Đường găng tiếp theo (`11–15/12`):** (1) **Duy** nạp đo bo thật ROI 11 lớp INT8 + `mA` + soak 30 phút (`[D8]-2`); (2) **Khang** hoàn thiện & bỏ Draft **PR #26** (`[K5]-3`, đã có 4 CSV dự đoán); (3) **Sơn** phối hợp Duy hoàn thiện Pareto cuối sau `[D8]-2`; (4) **Hôn** cập nhật số đo bo thật `[D8]-2`, điền ghi chú buổi `09/12` + lịch bảo vệ, ghép ảnh/video demo và đóng băng hồ sơ `[H12]`.
- **Các mốc cứng toàn nhóm:**
  - **23h59 ngày 08/12/2026:** Nộp `Báo cáo Tuần 7 CE340.pdf` và **tự chốt phạm vi nội bộ ngay** (không chờ hỏi thầy: thực tế chạy **10 lớp**, nhánh demo chính **ROI Classifier 11 lớp INT8**, lấy log bo + `CSV,alert` làm bằng chứng; báo/cập nhật lại Đề cương nếu cần)
  - **09/12/2026:** Tham dự buổi học về **cách trình bày báo cáo & slide** cùng ThS. Phan Đình Duy; đã đăng ký bảo vệ ngày `23/12/2026`
  - **10/12/2026:** Khóa model ROI Classifier 11 lớp FP32 (`[T9]-1`) và đóng Issue #19 (`[K5]-1`)
  - **12/12/2026 (Cổng kỹ thuật):** Giao ROI Classifier 11 lớp INT8 (`[S8]`) + tự chốt khóa demo trên bàn test hay bật tự định vị nếu đạt trên bo
  - **13–14/12/2026:** Đo xong bo thật (`FPS`, `latency`, `Arena`, `RAM`, `mA`, soak 30 phút), quay video demo 1–2 phút và chốt toàn bộ bảng số liệu
  - **15/12/2026:** Đóng băng Báo cáo đồ án (Word/PDF), 15 Slide, mã nguồn sạch và bản backup ngoài Git
  - **23/12/2026:** Bảo vệ & demo trực tiếp theo lịch đã đăng ký (Tuần 9)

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
