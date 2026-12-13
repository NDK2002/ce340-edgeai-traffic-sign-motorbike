# Hồ sơ Đồ án môn học CE340 - Trí tuệ nhân tạo cho Hệ thống nhúng

Đề tài: **Hệ thống nhận diện biển báo giao thông đường bộ Việt Nam cho xe máy trong điều kiện thời tiết phức tạp dựa trên Edge AI & TinyML**

- Nhóm thực hiện: **Nhóm 007** (5 thành viên)
- Lớp học phần: **CE340.G12.LT.TTNT**
- Đơn vị đào tạo: Khoa Kỹ thuật Máy tính, Trường Đại học Công nghệ Thông tin (ĐHQG-HCM)
- Giảng viên hướng dẫn: ThS. Phan Đình Duy (`duypd@uit.edu.vn`)
- Học kỳ: HK1, năm học 2026 - 2027
- Thời gian thực hiện: Tuần 3 đến Tuần 8 (`04/11 - 15/12/2026`); báo cáo đồ án (tính điểm cuối kỳ) ở **Tuần 9, ngày bảo vệ đã đăng ký `23/12/2026`**

## Tóm tắt đề tài

Đề tài hướng đến xây dựng hệ thống nhận diện biển báo giao thông Việt Nam dành cho xe máy, có khả năng hoạt động độc lập trong điều kiện thời tiết phức tạp. Nhóm thực hiện thu thập, xử lý và tăng cường dữ liệu hình ảnh; huấn luyện, so sánh các mô hình học sâu như YOLO, MobileNet và tối ưu bằng kỹ thuật TinyML, lượng tử hóa INT8 để triển khai trên thiết bị nhúng ESP32-S3. Kết quả mong đợi là thiết bị nhỏ gọn gắn trên xe máy, có khả năng nhận diện biển báo theo thời gian thực và cảnh báo bằng hình ảnh, âm thanh, góp phần nâng cao an toàn giao thông.

### Phạm vi dự kiến và thực nghiệm

Đề cương ban đầu dự kiến 12 lớp biển báo; phạm vi dữ liệu và firmware hiện tại là 10 lớp. Trong các nguồn đã khảo sát, R.301a chưa có mẫu phù hợp; W.209 có 18 bbox từ một cảnh, không đủ để đánh giá độc lập theo cảnh. Hai lớp này không thuộc phạm vi nhận diện và đánh giá của phiên bản 10 lớp. Hướng phát triển là bổ sung dữ liệu có nguồn gốc rõ ràng, kiểm tra nhãn và chia theo cảnh độc lập, sau đó huấn luyện và đánh giá lại trên đủ 12 lớp.

Kết quả classifier 13 đầu ra trên bộ ROI v1 là kết quả lịch sử trên crop, không phải kết quả của model 11 đầu ra theo phạm vi mới. Model **ROI Classifier 11 đầu ra** trên `ce340_roi_cls_v2` đã được huấn luyện FP32 (`[T9]-1`, PR #21: val `88,04%` / test `81,89%` Top-1) và nén Full INT8 (`[S8]`, PR #23: `0,99 MB`, `6/6` ops ESP-NN, val `86,40%` / test `77,57%`), hiện chờ nạp kiểm thử trên thiết bị ESP32-S3 (`[D8]-2`) trước khi kết luận về hiệu năng nhúng.

Khi so sánh phiên bản dự kiến 12 lớp với phiên bản 10 lớp, chỉ so sánh các chỉ số trên 10 lớp chung với tập đánh giá và điều kiện tương đương; nếu dữ liệu hoặc điều kiện khác nhau phải nêu rõ và không xem đó là so sánh trực tiếp. Về lớp 4 (`cam_xe_mo_to`), kết quả rà nhãn **Issue #19** (PR #24, đã đóng) xác nhận `549` bbox gồm `84` `P.104` (tối đa `4` biển vật lý) và `465` biển ghép cấm xe 2 và 3 bánh (nhãn nguồn `P.111`, không có `P.111a` đơn); do phần `P.104` độc lập chỉ còn `1` biển val (`14` crop) và `1` biển test (`10` crop), nhóm không báo cáo chỉ số riêng cho `P.104`. Đồng thời nhóm ghi nhận rò rỉ cảnh chéo split ở cả `vn_dashcam` và `roboflow_vn` (**Issue #25**, PR #29 đã xuất `clean_val.csv`/`clean_test.csv` giữ `32%` ảnh val / `46%` ảnh test; đối chiếu tập sạch ROI cho thấy Macro-F1 giảm `-7,48 pp` ở FP32 và `-7,19 pp` ở INT8 trên test sạch `7` lớp).

## Danh sách thành viên và phân công

| STT | Họ và tên        |    MSSV    | Vai trò                                    | Công việc chính                                                                                                                              |
| :-: | :--------------- | :--------: | :----------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------- |
|  1  | Trần Hoàng Hôn   | `26410046` | Trưởng nhóm, ngoại vi và kiểm tra tích hợp | Lập kế hoạch, kiểm tra chất lượng bàn giao, thiết kế mạch ngoại vi (OLED, Buzzer, LED) và tổng hợp báo cáo                                   |
|  2  | Nguyễn Duy Khang | `26410055` | Dữ liệu và tăng cường ảnh                  | Thu thập, chuẩn hóa nhãn dataset biển báo Việt Nam (QCVN 41:2019); xây dựng script tăng cường ảnh thời tiết (mưa, mờ, che khuất, thiếu sáng) |
|  3  | Phạm Thành Trung | `26410141` | Huấn luyện và đánh giá mô hình             | Huấn luyện các kiến trúc YOLOv8n, YOLOv5u nano, MobileNetV2-SSD; đo và so sánh Precision, Recall, F1, mAP@0.5                                |
|  4  | Vũ Văn Duy       | `26410031` | Phần cứng và firmware ESP32-S3             | Nạp mô hình INT8 lên kit ESP32-S3-CAM, lắp ráp mạch và hộp gắn ghi-đông, đo thực tế FPS, độ trễ và dòng tiêu thụ (mA)                        |
|  5  | Hoàng Cao Sơn    | `25730061` | Tối ưu hóa TinyML                          | Thực hiện cắt tỉa (Pruning) và lượng tử hóa số nguyên 8-bit (PTQ INT8) bằng TFLite/ONNX cho vi điều khiển                                    |

## Cấu trúc thư mục dự án

```text
ce340-edgeai-traffic-sign-motorbike/
  01_dataset/                                     Thu thập, chuẩn hóa nhãn và danh mục 10 lớp (classes.yaml)
  02_augmentation/                                Script Albumentations giả lập 4 điều kiện thời tiết
  03_models_benchmark/                            Huấn luyện và đánh giá baseline (YOLOv8n, YOLOv5u, MobileNetV2-SSD)
  04_tinyml_optimization/                         Cắt tỉa (Pruning), lượng tử hóa Full INT8 và phân tích Pareto
  05_firmware_esp32s3/                            Danh mục linh kiện (BOM), firmware cảnh báo (traffic_sign_alert), benchmark và driver ngoại vi
  06_reports_slides/                              Báo cáo tuần, phân tích tình huống xe máy, báo cáo đồ án và slide nghiệm thu
  Đề cương chi tiết Đồ án CE340.docx              Đề cương chi tiết nộp giảng viên (Word)
  Kế hoạch thực hiện Đồ án CE340 Nhóm 007.xlsx    Bảng tiến độ thực hiện (Tuần 3 - Tuần 8) và báo cáo (Tuần 9)
  Đề cương chi tiết Đồ án CE340.md                Bản Markdown đề cương chi tiết
  Khảo sát đề tài và phương án thiết kế CE340.md  Tài liệu khảo sát đề tài và so sánh phương án lắp đặt
  Kế hoạch thực hiện Tuần 4.md                    Kế hoạch và kết quả Tuần 4
  Kế hoạch thực hiện Tuần 5.md                    Kế hoạch và kết quả Tuần 5
  Kế hoạch thực hiện Tuần 6.md                    Kế hoạch và kết quả Tuần 6
  Kế hoạch thực hiện Tuần 7.md                    Kế hoạch và cập nhật tiến độ Tuần 7
  Kế hoạch thực hiện Tuần 8.md                    Kế hoạch đóng gói demo, báo cáo và slide
  ke_hoach_ca_nhan/ Kế hoạch công việc còn lại theo từng thành viên (08/12 - 23/12)
  requirements.txt                                Danh sách thư viện Python dùng chung
```

## Tiến độ thực hiện (Tuần 3 - Tuần 8) và báo cáo (Tuần 9)

|  Tuần  |   Thời gian   | Nội dung trọng tâm                                                                                                                                                   | Trạng thái                                                                                                                                                                                                                                                                              |
| :----: | :-----------: | :------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Tuần 3 | 04/11 - 10/11 | Chốt đề tài, nộp Đề cương chi tiết và bảng kế hoạch tiến độ                                                                                                          | Hoàn thành (đã nộp giảng viên)                                                                                                                                                                                                                                                          |
| Tuần 4 | 11/11 - 17/11 | Dựng khung dự án song song: danh mục 12 lớp, pipeline mẫu, driver ngoại vi và BOM phần cứng                                                                          | Hoàn thành                                                                                                                                                                                                                                                                              |
| Tuần 5 | 18/11 - 24/11 | Dataset thật >= 1.000 ảnh, script PTQ INT8, firmware cảnh báo và mô phỏng Wokwi, Báo cáo Tuần 5                                                                      | Hoàn thành (đã lập `Báo cáo Tuần 5 CE340.docx`)                                                                                                                                                                                                                                         |
| Tuần 6 | 25/11 - 01/12 | Kiểm tra bo mạch thật `[D5]`, Dataset v2 (3.295 ảnh), script Pruning/Pareto `[S6]`, bàn giao gói `Week6_T5_T6` và Báo cáo Tuần 6                                     | Hoàn thành (đã lập `Báo cáo Tuần 6 CE340.docx` và nhận gói weights thật trên Drive ngày 02/12)                                                                                                                                                                                          |
| Tuần 7 | 02/12 - 08/12 | Đo bo thật & soak test 30 phút (`[D6]`), Pruning/Pareto (`[S6]`), YOLO 640 (`[T7]`), Dataset v3 và ROI Classifier (`[K4][T8][S7][D7]`), Báo cáo Tuần 7 | Hoàn thành phần lớn (85%, cập nhật 10/12): `[T6-PR]`, `[K3]`, `[K4]`, PR #18 (Dataset v3 `3.275` ảnh; ROI v2 `5.977` crop 11 lớp), `[D6]` đo SSD INT8 & soak 30 phút (`767 ms` / `1,3 FPS`, `0` lỗi/reset, PR #17) và Báo cáo Tuần 7 đã hoàn tất. Các hạng mục chuyển tiếp sang Tuần 8 gồm `[S5]`/`[S6]` Pruning-Pareto, `[T9]-1` ROI 11 lớp FP32 + `YOLOv8n VR-TSD 640` clean, `[S8]` ROI 11 lớp Full INT8 và Issue #19 đều đã đóng qua PR #20–#24; chỉ còn chờ đo bo thật ROI 11 lớp INT8 (`[D8]-2`) và đo dòng `mA` (xem [Kế hoạch Tuần 7](./Kế%20hoạch%20thực%20hiện%20Tuần%207.md)). |
| Tuần 8 | 09/12 - 15/12 | Tự chốt phạm vi 10 lớp + demo ROI 11 lớp INT8; dự buổi học trình bày báo cáo & slide (09/12) và đăng ký đợt bảo vệ (`16/12`, `23/12`, `30/12`); hoàn tất đo bo, video demo, báo cáo và mã nguồn | Đang triển khai (mốc ~78% ghi nhận trong kế hoạch ngày 12/12, chưa tính lại): `[T9]-1` (PR #21) hoàn tất ROI 11 lớp FP32 (`val 88,04%` / `test 81,89%`) và `YOLOv8n VR-TSD 640` (`test 73,69%`); `[S5][S6][S8]` (PR #20/#22/#23) hoàn tất xác minh SSD, Pruning/Pareto và nén Full INT8 ROI 11 lớp (`0,99 MB`, `val 86,40%` / `test 77,57%`); `[K5]-1` (PR #24, đóng Issue #19) xác minh lớp 4 và **PR #29** xuất xong `clean_val.csv`/`clean_test.csv` cho **Issue #25 bước B**; commit `1817477` đã đẩy đủ 4 file CSV dự đoán từng crop FP32 & INT8; **PR #26 (`[K5]-3`)** đã merge; **PR #30** (`11/12`, đã merge & review) hoàn tất chấm tập sạch ROI FP32/INT8 (`test` sạch `7` lớp: FP32 `71,06% / 70,55%`, INT8 `68,09% / 66,32%`, khớp 100% đối chiếu `[H11]`) và tập sạch `YOLOv8n VR-TSD 640` (`83,07%` trên 6 lớp vs full cùng 6 lớp `90,13%`) cùng 4 kịch bản thời tiết test v3. Ngày 12/12, `[D8]-2` đã nạp model ROI 11 lớp INT8 thật lên ESP32-S3 và ghi nhận chạy ổn định 30 phút, 0 lỗi, không reset, PSRAM không giảm; kết quả còn `301,7 ms/khung`, `3,3 FPS`, chưa đạt mục tiêu latency/FPS, chưa đo dòng điện và cổng kỹ thuật cũ ghi thiếu 2 mốc Serial. Ngày 13/12, **PR #32** đã merge tối ưu firmware/nhòe và logger Serial; firmware mới cần build, nạp lại và xác nhận bằng log sau thay đổi. Còn lại `[D8]`: hoàn thiện log end-to-end `CSV,alert`, đo mA, replay/hoàn chỉnh soak, quay ảnh/video demo và đồng bộ Word/Slide `[H12]`. Xem [Kế hoạch thực hiện Tuần 8](./Kế%20hoạch%20thực%20hiện%20Tuần%208.md) và [Kế hoạch cá nhân](./ke_hoach_ca_nhan/README.md) |
| Tuần 9 |  23/12/2026   | Báo cáo và bảo vệ nghiệm thu đồ án (đã đăng ký đợt 23/12); nộp báo cáo Word/PDF, slide, video và mã nguồn; hoàn thiện minh chứng phần cứng còn thiếu | Sắp triển khai                                                                                                                                                                                                                                                                                 |
