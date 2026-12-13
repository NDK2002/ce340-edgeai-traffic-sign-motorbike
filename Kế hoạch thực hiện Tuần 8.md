# Kế hoạch thực hiện Đồ án Tuần 8 (09/12 - 15/12/2026)

Môn: **Trí tuệ nhân tạo cho Hệ thống nhúng (CE340.G12.LT.TTNT)** - **Nhóm 007**  
Mục tiêu tuần: tự chốt phạm vi thực tế 10 lớp + demo ROI 11 lớp INT8 ngay từ tối 08/12 (không chờ xác nhận giảng viên; ghi dự kiến 12 lớp và đưa R.301a, W.209 vào hướng phát triển), dự buổi hướng dẫn cách trình bày báo cáo & slide ngày 09/12 để căn chỉnh định dạng và đăng ký đợt bảo vệ (23/12/2026 đã đăng ký), hoàn thiện tích hợp phần cứng và đóng gói báo cáo/slide/mã nguồn.

Tài liệu liên quan: [Đề cương chi tiết Đồ án CE340.md](./Đề%20cương%20chi%20tiết%20Đồ%20án%20CE340.md) | [Kế hoạch thực hiện Tuần 7.md](./Kế%20hoạch%20thực%20hiện%20Tuần%207.md) | [Kế hoạch thực hiện Tuần 9.md](./Kế%20hoạch%20thực%20hiện%20Tuần%209.md) | [Kế hoạch cá nhân từng thành viên](./ke_hoach_ca_nhan/README.md) | [README.md](./README.md) | [bang_truy_vet_so_lieu.md](./06_reports_slides/bang_truy_vet_so_lieu.md) | [roi_classifier_report.md](./03_models_benchmark/roi_classifier/roi_classifier_report.md) | [roi_int8_validation_report.md](./04_tinyml_optimization/roi_int8_validation_report.md) | [roi_localization_plan.md](./05_firmware_esp32s3/traffic_sign_alert/roi_localization_plan.md)

## Cập nhật tiến độ đến 13/12/2026 (mốc ~78% ghi nhận ngày 12/12; chưa tính lại)

> Mốc đối chiếu: `main` đã hợp nhất **PR #20–#24, #26, #27, #29, #30 và #32**; PR #32 bổ sung tối ưu FPS/giảm nhòe cho firmware, sửa ngưỡng xác nhận theo số khung có Invoke thật và thay viewer bằng logger USB. Ngày 12/12, ROI 11 lớp INT8 đã được nạp và chạy thật trên ESP32-S3: `301,7 ms/khung`, `3,3 FPS`, Arena `396,6 KB` ở PSRAM, soak 30 phút `0 lỗi/không reset/178 mốc`, nhưng chưa đạt latency/FPS và chưa đo dòng điện. Ngày 13/12 chưa có build/log xác nhận mới sau PR #32. Các mốc dữ liệu gồm commit `1817477` (4 tệp CSV dự đoán từng crop FP32/INT8), đóng **Issue #19**, hoàn tất **Issue #25 bước B** ([`issue25_clean_weather/README.md`](./03_models_benchmark/comparison/issue25_clean_weather/README.md), [`issue25_roi_clean_split_check.md`](./06_reports_slides/issue25_roi_clean_split_check.md)), và hoàn tất **`[K5]-3`** ([`k5_3_phan_tich_loi_roi.md`](./01_dataset/k5_3_phan_tich_loi_roi.md), [`k5_3_bo_mau_demo_ban_test.md`](./01_dataset/k5_3_bo_mau_demo_ban_test.md)). Tỷ lệ ~78% là mốc 12/12, chưa được tính lại sau các thay đổi mới.

| Hạng mục / Mã CV | Phụ trách | Trạng thái (`13/12/2026`) | Bằng chứng / Ghi chú |
| :--- | :---: | :--- | :--- |
| **`[T9]-1` ROI Classifier 11 lớp FP32** | Phạm Thành Trung | **Hoàn thành** (PR #21, PR #30 đã merge) | `MobileNetV2 α=0,50, 128×128` trên `ce340_roi_cls_v2`: full val `88,04%` / test `81,89%` Top-1 (`77,37%` F1); test sạch `235` crop `7` lớp đạt **`71,06%` Top-1 / `70,55%` F1** (`-7,48 pp` vs full cùng 7 lớp). Đã bàn giao `ROI_MobileNetV2_11classes_v2.zip` (`165/165` SHA-256). |
| **`[T9]-2` `YOLOv8n VR-TSD 640×640`** | Phạm Thành Trung | **Hoàn thành (clean + tập sạch + 4 weather)** (PR #21, PR #30 đã merge) | Full 10 lớp: Val `71,13%` / Test **`73,69%`** (`conf=0,531`). Test sạch `149` ảnh (`6` lớp): **`83,07%`** vs full cùng 6 lớp `90,13%` (`-7,06 pp`, không đại diện đủ 10 lớp). 4 weather test v3: Rain `45,68%`*, Blur `36,54%`, Occl `43,54%`, Night `57,13%` (*bản vá `BGR→RGB` đã thêm sau review). Giữ làm đối chứng GPU/Edge mạnh. |
| **`[S5]` Xác minh bo SSD INT8** | Hoàng Cao Sơn | **Hoàn thành** (PR #20 đã merge) | Cập nhật `tflm_device_verified: true` trong `04_tinyml_optimization/traffic_sign_model_int8.json` khớp log `[D6]`. |
| **`[S6]` Pruning 20%–40% & Pareto SSD** | Hoàng Cao Sơn | **Hoàn thành trên host** (PR #22 đã merge) | One-shot L1 masking (`587/888/1191` kênh) tụt val mAP `11,52% → 0,47% / 0,19% / 0,01%`; `ssd035_int8` là điểm Pareto duy nhất; đã xuất `tradeoff_results.csv`, `pareto_tradeoff.png`, `pareto_summary.json`. Còn chờ bổ sung cột `mA` và điểm ROI 11 lớp từ `[D8]-2`. |
| **`[S8]` Nén Full INT8 ROI 11 lớp** | Hoàng Cao Sơn | **Hoàn thành conversion & host** (PR #23, PR #30 đã merge) | `0,99 MB` (`1.014,4 KB`, giảm `70,07%` vs `.keras`), `6/6` ops ESP-NN, `.h` `alignas(16)` output `[1, 11]`; full val `86,40%` / test `77,57%` (`PIL`); test sạch `235` crop `7` lớp (CSV `1817477`) **`68,09%` Top-1 / `66,32%` F1** (`-7,19 pp`). **`tflm_device_verified: false` — sẵn sàng giao Duy nạp bo `[D8]-2` ngay.** |
| **`[K5]-1` Xác minh `P.104`/`P.111` (Issue #19)** | Nguyễn Duy Khang | **Hoàn thành & đã đóng Issue #19** (PR #24 đã merge) | `549` bbox lớp 4 = `84` `P.104` (tối đa `4` biển vật lý) + `465` biển ghép xe 2 & 3 bánh (`P.111`, không có `P.111a` đơn). Phần `P.104` độc lập chỉ còn `1` biển val (`14` crop) và `1` biển test (`10` crop) → không báo điểm riêng `P.104`. |
| **Issue #25 Rò rỉ cảnh `vn_dashcam` & `roboflow_vn` (A + B)** | Khang → Trung → Hôn | **Hoàn thành A + B & đồng bộ hồ sơ** (PR #29 & PR #30 đã merge `11/12`) | Phần **A** (ghi giới hạn) đã cập nhật theo PR #29. Phần **B**: Khang merge `clean_val.csv`/`clean_test.csv` (**PR #29**, `32%` val / `46%` test sạch); Trung hoàn tất chấm lại ROI FP32/INT8 + `YOLOv8n VR-TSD 640` (**PR #30**, khớp `0,00 pp` với đối chiếu ROI `[H11]`); đã đồng bộ đầy đủ vào Báo cáo Word & Slide 10. Phần **C** (Dataset v4) đưa vào Hướng phát triển. |
| **`[K5]-3` Phân tích lỗi ROI theo chuỗi & Bộ mẫu demo bàn test** | Nguyễn Duy Khang | **Hoàn thành** (PR #26 đã merge `12/12`) | Kiểm chứng đủ `H1–H5` (H1, H3 đúng; H4 đúng 1 nửa — che khuất gây lỗi, mờ không lỗi; H2 loại được lẫn biển 60; H5 sai); crop biển test sạch vs trùng: FP32 `62,0%` vs `88,4%`, INT8 `57,3%` vs `80,5%`; điểm yếu tập trung ở `toc_do_50` (`4/35`) và `P.104` đứng riêng (`9/24`). Chốt `63` crop sạch (`27` dễ + `24` khó + `12` nền) bàn giao Duy (`[D8]-3`), kèm hướng dẫn tách chấm `CSV,status` vs `CSV,alert`. |
| **`[H11]` Truy vết, Báo cáo, Slide & Kịch bản demo** | Trần Hoàng Hôn | **Hoàn thành đợt 3 (`11–12/12`)** | Đã cập nhật `bang_truy_vet_so_lieu.md` đến PR #30, sinh & chèn thêm 2 biểu đồ Tuần 8 (`Hình 4.3` ROI đầy đủ vs sạch, `Hình 4.4` YOLO 4 thời tiết) vào Báo cáo Word kèm tự cập nhật Mục lục/Danh mục hình-bảng (`Hình 4.5` Pareto, `Hình 4.6` Pipeline ESP32-S3), nhúng đủ **Speaker Notes (`15/15` slide)**, lập dự thảo Cổng kỹ thuật `12/12` trong `kich_ban_demo_va_thuyet_trinh.md` và chạy xanh cả 4 bộ unit test Python (`105 passed, 1 skipped`); còn chờ `[D8]-2`, ghi chú buổi `09/12` + lịch bảo vệ và video/ảnh demo `[H12]`. |
| **`[D8]` Đo bo thật ROI INT8, `mA`, soak 30p & video** | Vũ Văn Duy | **Đã có kết quả bo cục bộ; cổng kỹ thuật ROI 128×128 chưa đạt, còn găng mA/CI/log cuối** | Ngày 12/12 đã nạp model `[S8]` thật trên ESP32-S3: `301,7 ms/khung`, `3,3 FPS`, Arena pipeline `396,6 KB` ở PSRAM, soak `1800 s / 178 mốc / 0 lỗi / 1 boot`, PSRAM `7469 KB` đầu-cuối. Kết quả chưa đạt latency/FPS mục tiêu và chưa đo `mA`. PR #32 ngày 13/12 đã sửa policy, tối ưu nhòe và logger; cần build/nạp lại, chạy soak đủ 180 mốc, kiểm thử `CSV,alert`, chụp ảnh setup và quay demo 1–2 phút. |

## Phần việc còn lại của từng thành viên (cập nhật 13/12/2026)

| Thành viên | Việc còn lại (13–15/12) | Đầu ra bắt buộc để chốt tuần |
| :--- | :--- | :--- |
| **Trần Hoàng Hôn** | 1) Chốt cập nhật `[H12]` theo log mới sau PR #32 (không dùng số cũ của mốc 12/12 làm số phát hành cuối). 2) Bổ sung ghi chú buổi 09/12 + xác nhận lịch bảo vệ vào hồ sơ chính thức. 3) Điều phối review chéo trước khi đóng băng bản nộp. | Báo cáo Word/PDF + slide đồng bộ số liệu cuối; checklist phát hành có xác nhận review chéo; trạng thái nộp được ghi rõ trong hồ sơ nhóm. |
| **Nguyễn Duy Khang** | 1) Khóa phần dữ liệu đưa vào slide/báo cáo (ảnh minh họa, giới hạn mẫu, phạm vi kết luận). 2) Hỗ trợ Duy đối chiếu `CSV,status` và `CSV,alert` cho bộ mẫu demo bàn test. 3) Soát lần cuối mô tả lớp ít mẫu (`P.104`, `toc_do_50`) để tránh suy rộng kết luận. | Gói ảnh/bảng dữ liệu dùng cho báo cáo có nguồn rõ ràng; chú thích giới hạn dữ liệu nhất quán giữa Word, slide và truy vết. |
| **Phạm Thành Trung** | 1) Cập nhật phần mô hình theo kết quả tích hợp thật sau PR #32 (nếu có thay đổi ngưỡng/chính sách xác nhận). 2) Chốt bộ chỉ số cuối dùng trong báo cáo (ROI FP32/INT8, YOLO clean/weather) kèm split và điều kiện đo. 3) Hỗ trợ kiểm tra logic fallback demo nếu detector không qua cổng khả thi. | Bảng metric cuối cùng có nguồn và điều kiện đo đầy đủ; nội dung mô hình trong Word/slide khớp artefact và không lẫn crop-vs-pipeline. |
| **Hoàng Cao Sơn** | 1) Phối hợp với Duy hoàn tất xác minh runtime bo thật cho ROI INT8 (`[D8]-2`) để chuyển `tflm_device_verified` sang trạng thái đã xác nhận. 2) Bổ sung cột `mA` và điểm ROI device vào phần Pareto/TinyML khi có log đo thật. 3) Chốt metadata model INT8 phát hành (shape, ops, kích thước, checksum). | Hồ sơ TinyML có đủ host + device; báo cáo Pareto không còn ô chờ cho cấu hình phát hành; metadata model sẵn để truy xuất khi bảo vệ. |
| **Vũ Văn Duy** | 1) Build/nạp lại firmware sau PR #32 và chạy lại benchmark ROI INT8 trên bo thật. 2) Đo bổ sung dòng điện (`mA`) và soak test đủ 180 mốc có log đầy đủ. 3) Kiểm thử `CSV,alert`, chụp ảnh setup và quay video demo 1–2 phút để khóa bản trình diễn. | Log bo thật cuối cùng (latency/FPS/Arena/RAM-PSRAM/mA/soak), ảnh setup và video demo; xác nhận pass tiêu chí phát hành hoặc ghi rõ giới hạn còn tồn tại. |

## 1. Điểm xuất phát (mốc 08/12) và nguyên tắc tuần 8

- Đã có ROI Classifier MobileNetV2 α=0,50, 128×128: validation 86,75% Top-1 / 83,35% Macro-F1; test 80,00% / 77,76%. Kết quả test chưa đạt mục tiêu 85%, và đo trên crop đã có sẵn chứ không đo khả năng tự tìm biển trong toàn khung hình. Bản này là 13 lớp, train trên `ce340_roi_cls_v1`; từ 06/12 phạm vi đã chốt 10 lớp biển nên phải train lại bản 11 lớp (10 biển + nền) trên `ce340_roi_cls_v2` trước khi lượng tử hóa và nạp bo (firmware từ chối model 13 lớp).
- Đã chốt 10 lớp biển (06/12): bỏ `huong_di_thang` (R.301a, 0 mẫu) và `giao_nhau_den_tin_hieu` (W.209, 18 mẫu một cảnh, không có val/test); hai biển này thành mẫu âm của lớp nền. Dataset v3 có đủ 10/10 lớp ở cả train/val/test. P.111 vẫn gộp trong lớp 4 (`cam_xe_mo_to`); báo cáo riêng độ chính xác trên ảnh P.104.
- Đến 07/12, `[D6]` đã có [log đo SSD INT8 trên ESP32-S3 và soak 30 phút](./05_firmware_esp32s3/mock_inference_test/results/d6_2026-12-04_ssd.md): pipeline B khoảng 767 ms/khung, 1,3 FPS, chưa đạt mục tiêu; chưa đo dòng điện. Đây không phải kết quả classifier.
- Chưa có trong repo minh chứng classifier Full INT8 chạy trên ESP32-S3, hoặc kết quả YOLO 640 và Pareto pruning. Đây là việc cần xác minh/đóng trước khi khẳng định demo hoặc báo cáo đã hoàn tất.
- Đề cương dự kiến 12 lớp; phiên bản 10 lớp không đánh giá R.301a và W.209. Tiếp tục khảo sát thêm dữ liệu theo cảnh độc lập để có thể huấn luyện và đánh giá lại đủ 12 lớp; không suy diễn độ chính xác cho hai lớp này.
- Tìm ROI bằng màu chỉ đạt recall proposal 6,69% trên validation và chưa chạy trên bo thật; không sử dụng như một giải pháp định vị đã đạt yêu cầu ngoài đường.
- Mọi số liệu báo cáo phải truy ra được log, CSV, checkpoint hoặc phép đo có ngày tháng. Phân biệt rõ kết quả crop, kết quả mô hình, kết quả trên bo và kết quả toàn pipeline.

## 2. Mục tiêu và đầu ra nghiệm thu

| Mã | Mục tiêu | Đầu ra | Tiêu chí nghiệm thu |
| :--- | :--- | :--- | :--- |
| `[H11]` | Tự chốt phạm vi nội bộ (10 lớp + ROI 11 lớp INT8), theo dõi format buổi 09/12, điều phối và kiểm tra chéo | Checklist phạm vi demo và phân công cá nhân; đăng ký lịch báo cáo (23/12/2026 đã đăng ký); nhánh `main` ổn định | Mỗi yêu cầu có người phụ trách, thời hạn và minh chứng; không ghi việc chưa đo thành kết quả đạt |
| `[S8]` | Hoàn tất đường lượng tử hóa model được chọn | `.tflite`, header C/C++ và metadata; báo cáo sai lệch FP32/INT8 | Batch 1, shape/chuẩn hóa/lớp đúng; ghi kích thước, toán tử và sai lệch trên cùng tập validation; xác nhận runtime thực tế |
| `[D8]` | Chạy luồng demo có thể tái lập trên ESP32-S3-CAM | Firmware, log benchmark, ảnh/video kiểm thử và cấu hình nguồn/phần cứng | Build/test đạt; model nạp và suy luận không lỗi; log FPS/latency/arena/RAM/dòng điện. Chạy soak 30 phút nếu cấu hình model ổn định; nêu rõ thiết bị và điều kiện đo |
| `[T9][K5]` | Đánh giá giới hạn tự định vị và dữ liệu camera | Kết quả thử detector/ROI hoặc tập ảnh camera độc lập đã gán nhãn | Không dùng test để train/chọn ngưỡng; báo cáo rõ số ảnh, split và recall. Chỉ đưa detector vào demo khi qua cổng khả thi ở mục 5 |
| `[H12]` | Hoàn thiện bộ hồ sơ bảo vệ và phát hành bản mã nguồn | Báo cáo đồ án Word/PDF, slide, video demo 1–2 phút, README hướng dẫn chạy | Số liệu nhất quán với artefact; nêu giới hạn dữ liệu/runtime; mã nguồn có hướng dẫn build và không kèm weights/tệp nặng ngoài quy ước repo |

## 3. Kế hoạch chi tiết từng thành viên

Các mốc dưới đây là kế hoạch triển khai tự chốt của nhóm từ 08/12 (căn chỉnh thêm định dạng theo buổi học trình bày báo cáo/slide ngày 09/12; chi tiết phụ thuộc từng người xem [`ke_hoach_ca_nhan/`](./ke_hoach_ca_nhan/README.md)). Mỗi đầu việc cần lưu artefact vào repo hoặc ghi rõ vị trí lưu ngoài repo để người khác kiểm tra được.

### 3.1. Trần Hoàng Hôn (`26410046`) - Trưởng nhóm, tích hợp và báo cáo

| Thời hạn | Mã việc | Công việc chi tiết | Bàn giao và tiêu chí hoàn thành |
| :--- | :--- | :--- | :--- |
| 08–09/12 | `[H11]` | Tự chốt phạm vi nội bộ (thực tế 10 lớp, nhánh demo ROI 11 lớp, ưu tiên P0 không chờ hỏi thầy); dự buổi 09/12 nghe hướng dẫn cách trình bày báo cáo/slide và điền link đăng ký ngày báo cáo (23/12/2026 đã đăng ký) | Checklist cá nhân có người phụ trách, trạng thái chờ và bằng chứng cần nộp; cả nhóm xác nhận ngày đăng ký bảo vệ |
| 10/12 | `[H11]` | Cập nhật bảng truy vết số liệu: tên chỉ số, tập đánh giá, model/checkpoint, tệp nguồn, ngày đo và người cung cấp; đôn đốc hoàn tất các mục thiếu tuần 7 | `06_reports_slides/bang_truy_vet_so_lieu.md` đầy đủ nguồn AI/TinyML/firmware; số liệu thiếu nguồn được đánh dấu chưa xác minh |
| 11–12/12 | `[H12]` | Chỉnh khung Báo cáo đồ án theo hướng dẫn trình bày 09/12 (ghi dự kiến 12 lớp, thực tế 10 lớp và đưa R.301a, W.209 vào hướng phát triển); đồng bộ kết quả, giới hạn tự định vị và đo bo với artefact thực tế | Bản báo cáo ứng viên không còn placeholder cũ; số liệu và kết luận khớp báo cáo chuyên môn, phân biệt rõ kết quả crop và toàn pipeline |
| 13–14/12 | `[H12]` | Hoàn thiện slide, lời trình bày và video demo 1–2 phút cùng nhóm; rà chính tả, hình/bảng, trích dẫn và nội dung có thể chứng minh | Slide có luồng bài toán → phương pháp → kết quả → giới hạn; video thể hiện đúng cấu hình demo đã khóa |
| 15/12 | `[H12]` | Review phát hành: kiểm tra Word/PDF/slide, hướng dẫn chạy, trạng thái mã nguồn, backup checkpoint/log; chốt bản nộp cùng xác nhận của thành viên | Bộ hồ sơ mở được, nhất quán phiên bản; checklist phát hành được đánh dấu; giữ bản backup ngoài Git cho tệp lớn |

### 3.2. Nguyễn Duy Khang (`26410055`) - Dữ liệu và tăng cường ảnh

| Thời hạn | Mã việc | Công việc chi tiết | Bàn giao và tiêu chí hoàn thành |
| :--- | :--- | :--- | :--- |
| 09–10/12 | `[K5]` | Rà bảng phân bố Dataset v3 / `ce340_roi_cls_v2` theo từng split (10 lớp biển + nền) và ghi chú phạm vi kết luận: R.301a, W.209 đã loại khỏi danh mục; tách số liệu P.104 trong lớp 4 | Bảng phân bố train/val/test mới nhất và ghi chú lớp ít mẫu; không suy rộng kết quả sang biển ngoài danh mục |
| 10–11/12 | `[K5]` | Nếu được phép thu ảnh, lập quy tắc chụp ảnh OV3660/camera thật: khoảng cách, góc, ánh sáng, nền; lưu ảnh kiểm tra riêng, không đưa vào train/test hiện hữu | Thư mục/tệp manifest ghi nguồn, thời gian, thiết bị và nhãn; tách riêng dữ liệu mới khỏi các split dùng báo cáo |
| 11–12/12 | `[K5]` | Rà nhãn các ảnh mới và kiểm tra trùng lặp/frame gần giống; phối hợp Trung chỉ dùng bộ này cho đánh giá camera độc lập nếu số lượng và chất lượng đủ | Báo cáo kiểm tra nhãn, ảnh lỗi/không rõ được loại có lý do; không chỉnh nhãn test dựa trên dự đoán của model |
| 13/12 | `[K5]` | Tổng hợp lỗi theo lớp, điều kiện chụp và trường hợp nền; đề xuất các ảnh đại diện đưa vào demo có kiểm soát | CSV/Markdown ngắn, có số mẫu và cách chọn; cảnh báo rõ nếu tập nhỏ, thiên lệch hoặc chưa đủ để kết luận |
| 14–15/12 | `[K5]` | Cung cấp phần dữ liệu và giới hạn cho báo cáo/slide; hỗ trợ diễn tập nhận diện các mẫu đã chọn | Bảng và chú thích ảnh được kiểm tra bởi trưởng nhóm; ảnh đưa vào slide không chứa nhãn/metadata mâu thuẫn |

### 3.3. Phạm Thành Trung (`26410141`) - Huấn luyện và đánh giá mô hình

| Thời hạn | Mã việc | Công việc chi tiết | Bàn giao và tiêu chí hoàn thành |
| :--- | :--- | :--- | :--- |
| 09–10/12 | `[T9]` | Train lại ROI Classifier 11 lớp trên `ce340_roi_cls_v2` (script đã tự đọc số lớp từ `classes.txt`); đồng bộ checkpoint, cấu hình, thứ tự lớp, chuẩn hóa và xác nhận hash của gói chuyển cho Sơn và Duy | Gói model có README/metadata batch 1, shape đầu vào/đầu ra `[1, 11]`, preprocessing, class order và checksum; chỉ định rõ đây là bản tham chiếu FP32 |
| 10–11/12 | `[T9]` | Xử lý trạng thái YOLO 640 (tùy chọn sau ROI 11 lớp): nếu còn quota GPU và kịp hạn thì chạy/evaluate clean và các weather set bằng ngưỡng từ validation; nếu không kịp thì khóa mốc GPU tại `320ft` | CSV kết quả, cấu hình và đường dẫn checkpoint hoặc ghi chú khóa scope tại `320ft` |
| 10–12/12 | `[T9]` | Cùng Khang đánh giá khả năng dùng detector định vị một lớp hoặc tập `OV3660` (tùy chọn); tách chỉ số proposal/detector khỏi classifier và kiểm tra trên validation | Báo cáo recall/precision theo định nghĩa rõ ràng, kích thước ảnh và số vùng; không dùng dữ liệu test để chọn ngưỡng hoặc tinh chỉnh |
| 12/12 | `[T9]` | Cùng Duy kiểm tra tương thích model với decoder/luồng camera trước khi khóa lựa chọn demo | Xác nhận bằng build/smoke test, hoặc ghi rõ điểm nghẽn và phương án fallback; không coi SavedModel/ONNX là đã chạy trên ESP32 |
| 13–14/12 | `[T9]` | Cung cấp số liệu, confusion matrix và giới hạn mô hình cho báo cáo/slide; rà các tuyên bố về độ chính xác, thời tiết và lớp thiếu mẫu | Mỗi chỉ số có split, tập mẫu, metric và nguồn; test tái sử dụng được ghi chú rõ, không gọi là holdout mới |

### 3.4. Hoàng Cao Sơn (`25730061`) - Tối ưu hóa TinyML

| Thời hạn | Mã việc | Công việc chi tiết | Bàn giao và tiêu chí hoàn thành |
| :--- | :--- | :--- | :--- |
| 09/12 | `[S8]` | Nhận model đã khóa từ Trung; kiểm tra version, lớp, input range, batch và chữ ký đầu ra trước khi chuyển đổi | Biên bản đầu vào model và checksum; dừng chuyển đổi nếu metadata không khớp hoặc thiếu calibration đại diện |
| 10–11/12 | `[S8]` | Chạy Full INT8 PTQ cho classifier với calibration chỉ lấy từ train; kiểm tra input/output dtype, quantization scale/zero-point và toán tử | `.tflite` INT8, metadata I/O, danh sách ops, checksum và script/lệnh tái lập; không dùng validation/test làm calibration |
| 11–12/12 | `[S8]` | So sánh FP32/INT8 trên cùng validation; kiểm tra accuracy/Macro-F1, confusion và sai khác đầu ra; bàn giao model cho Duy | Báo cáo sai lệch và model header nếu pipeline xuất thành công; nếu conversion/runtime không tương thích, gửi log lỗi và phương án giữ model FP32 ngoài thiết bị |
| 12–13/12 | `[S8]` | Phối hợp Duy xác nhận model có thể được nạp và toán tử được runtime nhận; hỗ trợ giảm kích thước/đổi cấu hình chỉ khi có đo kiểm | Kết quả runtime chỉ được đánh dấu đạt khi có log build/nạp/invoke; phân biệt kiểm tra converter với kiểm tra trên bo |
| 14/12 | `[S8]` | Cập nhật phần TinyML và đánh đổi trong báo cáo; nếu chưa đủ dữ liệu pruning/Pareto thì ghi rõ là chưa thực hiện/không dùng để kết luận | Bảng kích thước, độ chính xác và giới hạn tương thích có nguồn; không điền số ước lượng vào cột đo thật |

### 3.5. Vũ Văn Duy (`26410031`) - Firmware, phần cứng và demo

| Thời hạn | Mã việc | Công việc chi tiết | Bàn giao và tiêu chí hoàn thành |
| :--- | :--- | :--- | :--- |
| 09–10/12 | `[D8]` | Kiểm tra board ESP32-S3-CAM, camera OV3660, nguồn, dây nối, OLED/LED/buzzer và firmware hiện có; build sạch baseline trước khi thay model | Log build, cấu hình board/partition và ảnh setup; xác nhận firmware baseline phục hồi được |
| 10–11/12 | `[D8]` | Nhận model/header từ Sơn, tích hợp đúng decoder và preprocessing; chạy smoke test nạp model, cấp phát tensor và invoke | Log Serial có model/shape/AllocateTensors/inference; nếu lỗi, lưu nguyên log và báo Sơn/Trung, không trình bày là đã chạy thành công |
| 11–12/12 | `[D8]` | Tích hợp đầu ra cảnh báo OLED/LED/buzzer, mute và điều kiện xác nhận nhiều khung hình; kiểm tra với crop/biển tĩnh trong môi trường bàn | Video/ảnh và log các tình huống đúng/sai; ghi rõ việc phát hiện ROI tự động có hay không |
| 12–13/12 | `[D8]` | Đo FPS, latency, Tensor Arena, heap/PSRAM và dòng điện theo điều kiện cố định; chạy soak 30 phút nếu cấu hình ổn định | CSV có timestamp/cấu hình; ghi thiết bị đo, nguồn và thời lượng; không điền số đo thiếu bằng kết quả model mẫu |
| 13–14/12 | `[D8]` | Hoàn thiện giá đỡ/hộp bảo vệ cho demo bàn hoặc gắn tĩnh; cố định dây, kiểm tra nhiệt và khởi động lại sau lỗi | Ảnh/video lắp ráp và checklist an toàn; không chạy thử trên đường công cộng trong khuôn khổ demo |
| 14–15/12 | `[D8]` | Diễn tập demo từ lúc cấp nguồn đến kết quả cảnh báo; chuẩn bị firmware/model dự phòng và hướng dẫn nạp lại | Kịch bản thao tác ngắn, thời gian demo ổn định; lưu bản firmware đã kiểm tra và mô tả fallback |

### 3.6. Phối hợp và bàn giao liên thành viên

| Bàn giao | Người giao → người nhận | Hạn | Điều kiện nhận |
| :--- | :--- | :--- | :--- |
| Model ROI tham chiếu và metadata | Trung → Sơn, Duy | 10/12 | Có checksum, class order, input normalization, batch/shape và license/nguồn checkpoint nếu áp dụng |
| Tập camera độc lập (nếu thu được) | Khang → Trung, Hôn | 12/12 | Có manifest/nhãn, nguồn ảnh, số lượng theo lớp; không trộn vào split train/test cũ |
| Model INT8 và báo cáo conversion | Sơn → Duy, Trung | 12/12 | Có file, checksum, dtype/scale I/O, danh sách ops và kết quả so sánh validation |
| Log tích hợp/đo bo | Duy → Hôn, Sơn, Trung | 13/12 | Có firmware/model hash, thông tin bo, cấu hình, timestamp và tệp log gốc |
| Bảng số liệu và giới hạn cuối | Trung, Sơn, Duy, Khang → Hôn | 14/12 | Chỉ số có nguồn truy vết; trường thiếu dữ liệu đánh dấu N/A/chưa đo, không tự ước lượng |

## 4. Lịch thực hiện theo ngày

| Ngày | Công việc và mốc kiểm tra |
| :--- | :--- |
| Thứ Tư (09/12) | Cả nhóm dự buổi học cách trình bày báo cáo & slide và nhận link đăng ký đợt bảo vệ (`23/12`, `23/12`, `30/12`); `[K5]-1` đóng Issue #19; `[T9]-1` khởi chạy train ROI 11 lớp v2; `[S5]`/`[S6]` sửa JSON và chạy Pruning SSD; `[D8]-1` chuẩn bị USB tester & build sạch baseline. |
| Thứ Năm (10/12) | `[S8][D8]` xác minh trạng thái classifier INT8 và chạy smoke test trên bo. Nếu chưa có model chạy được, ưu tiên hoàn tất một cấu hình nhỏ, ghi log lỗi/phụ thuộc và báo nhóm ngay; `[T9]` xác định lựa chọn định vị khả thi. |
| Thứ Sáu (11/12) | `[D8]` tích hợp camera, classifier và OLED/LED/buzzer trên bàn; `[K5]` chuẩn bị tập kiểm tra camera có nhãn (nếu thu); `[T9]` đánh giá detector/định vị trên validation (tùy chọn). |
| Thứ Bảy (12/12) | Cổng quyết định định vị: kiểm tra recall/độ trễ/tài nguyên và khả năng tích hợp thực tế. Chỉ giữ detector cho demo nếu có bằng chứng validation và runtime; nếu không, khóa demo ở phạm vi phân loại crop/khung hình kiểm soát và nêu giới hạn rõ ràng. |
| Chủ Nhật (13/12) | `[D8]` chạy test tích hợp và soak 30 phút với cấu hình ổn định; chụp log dòng điện, RAM/PSRAM, arena, FPS và latency. `[H12]` hoàn thiện nội dung kết quả, giới hạn và phụ lục tái lập. |
| Thứ Hai (14/12) | Cả nhóm chạy diễn tập demo, kiểm tra dây/nguồn/camera/ngoại vi và khôi phục cấu hình; hoàn tất video 1–2 phút, slide và rà trích dẫn/số liệu báo cáo. |
| Thứ Ba (15/12) | Đóng băng nội dung và mã nguồn sau review; build/test trên bản sạch, xuất Word/PDF và slide; sao lưu weights/log theo quy định; lập phương án dự phòng cho ngày bảo vệ 23/12. |

## 5. Cổng quyết định phạm vi demo và phương án dự phòng

1. **Cổng tự định vị (chốt muộn nhất 12/12):** không dùng kết quả crop classifier làm bằng chứng tự nhận diện toàn khung hình. Không dùng màu segmentation hiện tại làm detector đã đạt yêu cầu. Detector mới chỉ được tích hợp nếu có đánh giá validation độc lập, đo được thời gian/tài nguyên trên thiết bị và không làm mất ổn định phần cảnh báo.
2. **Nếu chưa có định vị tự động đáng tin cậy:** demo classifier trên crop/biển được đặt trước camera trong môi trường bàn test có kiểm soát; nói rõ đây là minh họa phân loại, không phải nhận diện biển tự động khi xe đang chạy. Ghi giới hạn và công việc cần tiếp tục trong báo cáo.
3. **Nếu model INT8 chưa chạy được trên bo:** không thay bằng kết quả mô phỏng; giữ bản demo firmware đã build được, trình bày lỗi/phụ thuộc và báo cáo model/metrics offline tách biệt. Ưu tiên sửa compile/runtime và thu log trước khi tiếp tục thêm tính năng.
4. **Nếu không hoàn thành soak test hoặc hộp gắn xe:** demo tĩnh trên bàn, nguồn ổn định và có dây cố định; không thử nghiệm trên đường giao thông công cộng. Ghi chính xác thời lượng test và điều kiện môi trường.
5. **Nếu dữ liệu camera ít hoặc thiếu lớp:** công bố số mẫu và lớp được đánh giá; không mở rộng kết luận ra cả 10 lớp biển. Không đưa ảnh test vào huấn luyện hoặc chọn ngưỡng.

## 6. Danh mục kiểm tra trước khi phát hành

- [x] Lịch bảo vệ đã đăng ký: ngày `23/12/2026`; yêu cầu trình bày và ghi chú buổi 09/12 đã được ghi nhận trong hồ sơ nhóm.
- [x] Model được chọn (`ROI Classifier 11 lớp` FP32 & Full INT8) có file nguồn, checksum (`165/165` SHA-256), preprocessing `[-1, 1]`, class order (`11` lớp), shape `[1, 128, 128, 3] → [1, 11]` và metadata lưu cùng nhau (PR #21, PR #23).
- [ ] Kết quả FP32/INT8 và số đo bo được tách riêng, có cấu hình và ngày đo *(đã hoàn tất FP32/INT8 host ở PR #21/#23, tập sạch ROI/YOLO + 4 weather YOLO ở PR #29/#30 và SSD bo thật `[D6]`; còn chờ số đo bo ROI 11 lớp INT8 `[D8]-2`)*.
- [x] Unit tests Python hiện đạt `137 passed`; firmware mô phỏng Wokwi đã build thành công bằng ESP-IDF 5.3.1/PlatformIO sau PR #32 *(chờ tiếp log nạp bo thật ROI 11 lớp INT8 `[D8]-2` và `CSV,alert`; build bo thật chưa thể thay bằng build mô phỏng)*.
- [ ] Soak test, dòng điện, FPS, latency, RAM/PSRAM và Tensor Arena chỉ được đánh dấu hoàn tất khi có log tương ứng *(SSD `[D6]` thiếu `mA`; ROI 11 lớp INT8 chờ `[D8]-2`)*.
- [ ] Demo phân biệt rõ phân loại crop với định vị biển toàn khung; có phương án dự phòng đã diễn tập *(đã soạn `06_reports_slides/kich_ban_demo_va_thuyet_trinh.md`)*.
- [ ] Báo cáo Word/PDF, slide, video, README và mã nguồn đồng bộ cùng số liệu; các lớp thiếu mẫu và kết quả chưa đạt được nêu minh bạch *(đã đồng bộ Word/Slide/truy vết đến PR #20–#24, #27, #29, #30; đã ghi kết quả bo ROI 12/12; PR #32 cập nhật firmware/logger và cần log xác nhận sau merge, quay ảnh/video demo và chốt số liệu cuối)*.
- [ ] Bản phát hành được review bởi ít nhất một thành viên khác; lưu một bản sao dự phòng của mã nguồn và artefact nặng ngoài Git.
