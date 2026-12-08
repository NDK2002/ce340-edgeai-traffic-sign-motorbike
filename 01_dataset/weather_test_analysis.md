# PHÂN TÍCH CA KHÓ TRÊN 4 TẬP KIỂM THỬ THỜI TIẾT — CE340 ([K3])

- Phụ trách: Nguyễn Duy Khang (`26410055`) — cập nhật 06/12/2026
- Nguồn số liệu: gói bàn giao `Week6_T5_T6` của Phạm Thành Trung (`ce340_week6_real_handoff.zip` → `week6_real_outputs/test-baselines/`, `comparison/`; `ce340_week6_test_weather.zip`) và kết quả bổ sung PR #15 trong `03_models_benchmark/week6_detection/test_weather_yolov5u_nano_320ft.csv`.
- Mô hình phân tích ban đầu: `YOLOv8n` và `YOLOv5u nano` (160×160, 50 epoch); PR #15 đã bổ sung đủ 4 weather set cho `YOLOv5u-nano 320ft` (mAP@0.5 test clean 34,90%). `MobileNetV2-SSD` chỉ đạt 1,2% – 2,6% mAP@0.5 trên các tập, nên chênh lệch giữa các kịch bản nằm trong mức nhiễu và không được dùng để rút ra kết luận.

## 1. Tập kiểm thử thời tiết

Mỗi kịch bản gồm **329 ảnh / 423 biển**, sinh từ đúng split `test` của Dataset v2 bằng `02_augmentation/augment_weather.py` (Albumentations 2.0.8, seed 42, mỗi ảnh 1 bản). Tổng cộng 1.316 ảnh. Các tập này không dùng để huấn luyện hay chọn ngưỡng: ngưỡng confidence được giữ cố định theo validation (`0,236` cho YOLOv8n, `0,189` cho YOLOv5u nano).

| Kịch bản      | Biến đổi (tham số tỉ lệ theo cạnh ngắn của ảnh)                                              | Mô phỏng                                 |
| :------------ | :------------------------------------------------------------------------------------------- | :--------------------------------------- |
| `rain`        | `RandomRain` (drizzle/heavy, vệt dài 4% cạnh ngắn) + `Spatter` giọt nước đọng (xác suất 60%) | Mưa và nước đọng trên kính chắn/ống kính |
| `motion_blur` | `MotionBlur` kernel 2% – 4,5% cạnh ngắn                                                      | Rung xe, xe chạy nhanh                   |
| `occlusion`   | 1 mảng nhiễu che mỗi biển, mỗi chiều 30% – 60% bbox (diện tích che thực tế tối đa 33,1%)     | Cành cây, xe khác che một phần biển      |
| `night`       | Giảm sáng 20% – 35%, giảm tương phản tối đa 20%, gamma, nhiễu Gauss                          | Thiếu sáng, chiều tối                    |

## 2. Kết quả tổng quan

| Kịch bản    | YOLOv8n mAP@0.5 | Δ so với clean |     P |     R | YOLOv5u nano mAP@0.5 | Δ so với clean |     P |     R |
| :---------- | --------------: | -------------: | ----: | ----: | -------------------: | -------------: | ----: | ----: |
| clean       |          18,84% |              — | 0,358 | 0,193 |               16,86% |              — | 0,320 | 0,173 |
| motion_blur |          15,22% |         −19,2% | 0,284 | 0,142 |               14,90% |         −11,6% | 0,317 | 0,141 |
| occlusion   |          14,47% |         −23,2% | 0,308 | 0,133 |               12,68% |         −24,8% | 0,250 | 0,127 |
| rain        |           9,88% |         −47,6% | 0,265 | 0,087 |               11,85% |         −29,7% | 0,326 | 0,112 |
| night       |       **9,43%** |     **−49,9%** | 0,261 | 0,079 |            **7,62%** |     **−54,8%** | 0,250 | 0,062 |

(Δ là mức giảm tương đối của mAP@0.5 so với tập clean.)

## 2.1. Kết quả bổ sung: YOLOv5u-nano 320ft

PR #15 đã chạy checkpoint 320×320 trên cùng các test set, mỗi weather set gồm 329 ảnh; confidence `0,319` được chọn từ validation và giữ cố định. Các weather set là ảnh mô phỏng từ clean test.

| Kịch bản    | Precision | Recall |     F1 | mAP@0.5 | mAP@0.5:0.95 |
| :---------- | --------: | -----: | -----: | ------: | -----------: |
| clean       |    0,4247 | 0,3100 | 0,3452 |  34,90% |       22,74% |
| rain        |    0,3368 | 0,1307 | 0,1861 |  16,74% |       10,62% |
| motion_blur |    0,3722 | 0,1948 | 0,2427 |  21,15% |       10,22% |
| occlusion   |    0,3460 | 0,1902 | 0,2348 |  21,29% |       10,84% |
| night       |    0,4810 | 0,0904 | 0,1460 |  16,34% |       10,42% |

Nguồn: [`test_weather_yolov5u_nano_320ft.csv`](../03_models_benchmark/week6_detection/test_weather_yolov5u_nano_320ft.csv). Kết quả này mở rộng benchmark, nhưng không thay đổi kết luận về thời tiết thật vì dữ liệu vẫn là tổng hợp.

Thứ tự độ khó giống nhau ở cả 2 mô hình: **night > rain > occlusion > motion_blur**. Night làm mất khoảng một nửa mAP@0.5. Nếu chỉ xét 3 lớp mà mô hình đã nhận khá trên tập clean (`cam_re_trai`, `cam_xe_mo_to`, `toc_do_60`), mức giảm trung bình là:

| Kịch bản    | YOLOv8n | YOLOv5u nano |
| :---------- | ------: | -----------: |
| motion_blur |    −24% |         −13% |
| occlusion   |    −17% |         −21% |
| rain        |    −47% |         −31% |
| night       |    −55% |         −58% |

## 3. Cơ cấu lỗi: thời tiết làm mô hình bỏ sót, không làm tăng báo nhầm

Số biển trên 423 biển của tập test, đếm từ confusion matrix:

| Mô hình      | Kịch bản    | Đúng lớp | Bỏ sót (thành nền) | Nhầm lớp | Báo nhầm trên nền |
| :----------- | :---------- | -------: | -----------------: | -------: | ----------------: |
| YOLOv8n      | clean       |      101 |                310 |       12 |               109 |
|              | rain        |       47 |                361 |       15 |                68 |
|              | motion_blur |       70 |                344 |        9 |                78 |
|              | occlusion   |       72 |                347 |        4 |               116 |
|              | night       |       41 |                362 |       20 |                64 |
| YOLOv5u nano | clean       |       87 |                317 |       19 |                76 |
|              | rain        |       52 |                352 |       19 |                59 |
|              | motion_blur |       71 |                343 |        9 |                58 |
|              | occlusion   |       66 |                342 |       15 |                80 |
|              | night       |       38 |                360 |       25 |                59 |

- Ngay trên tập clean, **73% – 75% biển đã bị bỏ sót**. Thời tiết đẩy tỉ lệ này lên 81% – 86%. Lỗi chính là không phát hiện được biển, còn nhầm giữa các lớp chiếm rất ít (dưới 6%).
- Khi ảnh xấu đi, số lần báo nhầm trên nền **giảm** (trừ occlusion). Precision giảm ít hơn nhiều so với recall. Ví dụ ở night: precision giảm 22% – 27% trong khi recall giảm 59% – 64%; ở rain, precision của YOLOv5u nano gần như không đổi trong khi recall giảm 35%. Nghĩa là mô hình "im lặng" thay vì cảnh báo sai.
- Ý nghĩa với thiết bị gắn xe máy: dạng lỗi nguy hiểm nhất là **không cảnh báo khi trời mưa hoặc tối**, đúng lúc người lái cần hỗ trợ nhất. Vì vậy chỉ số cần theo dõi cho các tập thời tiết là **recall**, không chỉ mAP.

## 4. Ca khó theo từng kịch bản

### 4.1. Night: nhóm biển "vòng đỏ + mũi tên đen" bị nhầm sang `cam_quay_dau`

| Cặp nhầm (thật → dự đoán)      | YOLOv8n clean | YOLOv8n night | YOLOv5u clean | YOLOv5u night |
| :----------------------------- | ------------: | ------------: | ------------: | ------------: |
| `cam_re_phai` → `cam_quay_dau` |             0 |             6 |             6 |        **13** |
| `cam_re_trai` → `cam_quay_dau` |             0 |             4 |             0 |             1 |

- Khi tối và có nhiễu, chi tiết mũi tên (rẽ trái / rẽ phải / quay đầu) mất trước. Mô hình chỉ còn thấy "biển cấm tròn có ký hiệu đen" và dồn về một lớp. YOLOv5u nano nhầm gần một nửa số `cam_re_phai` (13/27) sang `cam_quay_dau`.
- `cam_re_trai` sụp mạnh nhất: mAP@0.5 giảm từ 41,3% xuống 10,7% (YOLOv8n) và từ 45,0% xuống 9,2% (YOLOv5u nano).
- `cam_di_nguoc_chieu` (biển nhỏ nhất, trung vị 1,9 px ở 160×160) về **0% recall** ở cả 2 mô hình.

### 4.2. Rain: vệt mưa phủ khắp khung hình làm mất biển nhỏ

- `cam_xe_mo_to` giảm từ 61,9% xuống 30,7% (YOLOv8n) và từ 49,6% xuống 24,6% (YOLOv5u nano). `cam_re_phai` về 0% recall ở YOLOv8n.
- `toc_do_40` trên YOLOv8n giảm từ 10,2% xuống 1,7%. Nhầm `toc_do_50 → toc_do_40` tăng từ 4 lên 7 lần.
- YOLOv5u nano giữ `cam_re_trai` tốt hơn YOLOv8n (41,2% so với 18,3%). Đây là một phần lý do YOLOv5u nano bền hơn trong mưa (−29,7% so với −47,6%).

### 4.3. Occlusion: ảnh hưởng vừa phải, nhưng báo nhầm tăng

- Mảng nhiễu che tối đa 1/3 biển, mức giảm khoảng 23% – 25%.
- Đây là kịch bản duy nhất làm tăng báo nhầm trên nền: từ 109 lên 116 (YOLOv8n) và từ 76 lên 80 (YOLOv5u nano), chủ yếu là `toc_do_60`. Mảng nhiễu màu ngẫu nhiên có thể tạo thêm vùng trông giống biển.

### 4.4. Motion blur: kịch bản nhẹ nhất

- mAP@0.5 giảm 12% – 19%, và số lần nhầm lớp còn thấp hơn tập clean.
- Nhận định: phần lớn biển đã chỉ còn 2 – 8 px sau khi resize về 160×160, nên độ nhòe thêm vào không làm mất nhiều thông tin hơn so với bản thân việc thu nhỏ ảnh.

### 4.5. Nhầm lẫn lặp lại ở hầu hết kịch bản

- **`toc_do_50 → toc_do_40`** xuất hiện ở hầu hết kịch bản, nhiều nhất 7 lần (rain, YOLOv8n): chữ số 5 và 4 chỉ còn vài pixel, không phân biệt được.
- **Báo nhầm `toc_do_60` trên nền** là loại báo nhầm nhiều nhất ở 9/10 cặp mô hình × kịch bản (19 – 42 lần). Giả thuyết: Dataset v2 bỏ nhãn biển 80 km/h, 30 km/h và các biển tròn viền đỏ khác (P.130, P.131a...). Mô hình phát hiện đúng là có một biển tốc độ, nhưng vì biển này không có nhãn nên bị tính là báo nhầm. Cần kiểm tra lại bằng ảnh dự đoán.

## 5. Các lớp đã thất bại từ tập clean nên không đánh giá được ảnh hưởng thời tiết

|  ID | Lớp                  | Số biển test | Trung vị bề rộng @160 | Tỉ lệ < 6 px | Recall clean YOLOv8n / YOLOv5u |
| --: | :------------------- | -----------: | --------------------: | -----------: | -----------------------------: |
|   0 | `cam_di_nguoc_chieu` |           70 |                1,9 px |         100% |                       13% / 7% |
|   1 | `cam_re_trai`        |           26 |                3,4 px |          77% |                      42% / 42% |
|   2 | `cam_re_phai`        |           27 |                9,4 px |          26% |                       15% / 7% |
|   3 | `cam_quay_dau`       |           22 |               11,9 px |           0% |                       0% / 14% |
|   4 | `cam_xe_mo_to`       |           54 |                4,2 px |          78% |                      57% / 46% |
|   6 | `vong_xuyen`         |           13 |                8,7 px |           0% |                        0% / 0% |
|   7 | `toc_do_40`          |           34 |                6,7 px |          24% |                      12% / 12% |
|   8 | `toc_do_50`          |           43 |                7,5 px |          42% |                        5% / 0% |
|   9 | `toc_do_60`          |           83 |                6,5 px |          39% |                      49% / 45% |
|  11 | `di_cham`            |           51 |                4,2 px |          76% |                        0% / 0% |

- `cam_quay_dau`, `vong_xuyen`, `toc_do_50` và `di_cham` có recall gần 0 ngay trên tập clean. Với các lớp này, con số trên tập thời tiết không phản ánh tác động của thời tiết.
- **Kích thước biển không giải thích hết thất bại:** `cam_quay_dau` (11,9 px) và `vong_xuyen` (8,7 px) là 2 lớp có biển lớn nhất nhưng vẫn đạt 0% – 14%. Trong khi đó `cam_xe_mo_to` chỉ 4,2 px lại đạt 46% – 57%. Rà soát bộ ROI crop (`[K4]`) cho thấy nhãn `cam_quay_dau` đúng, nhưng 45 biển ở val chỉ đến từ khoảng 2 cảnh và 22 biển ở test từ khoảng 4 cảnh, trong đó khoảng 9 biển bị ngược sáng. Nguyên nhân chính nhiều khả năng là **quá ít cảnh độc lập**, khiến test khác hẳn train, cộng với biển nhỏ ở các lớp 0, 1, 4 và 11.

## 6. Hạn chế của đánh giá

1. **Thời tiết là ảnh mô phỏng**, sinh từ ảnh chụp ban ngày. Đặc biệt `night` chỉ giảm sáng toàn ảnh: trời vẫn sáng và không có đèn pha, lóa đèn hay ánh phản quang. Ngoài thực tế, biển phản quang dưới đèn pha thường **sáng hơn** nền, nên kết quả `night` có thể bi quan hơn thực tế ở một số trường hợp và lạc quan hơn ở trường hợp lóa đèn.
2. **Số biển mỗi lớp ít** (13 – 83 biển), nên chỉ cần thêm hoặc bớt 1 biển phát hiện được là recall một lớp đã thay đổi 1% – 8%. Nhận xét theo lớp chỉ nên xem như xu hướng.
3. Đã có kết quả cho `yolov5u-nano-320ft` ở 320×320; vẫn cần chạy các mô hình 640×640 của `[T7]` để kiểm tra xu hướng khi biển lớn hơn. Các weather set hiện tại đều là biến đổi tổng hợp từ clean test.
4. Lớp 5 và lớp 10 không có biển ở split test nên không có trong phân tích.

## 7. Đề xuất cho Tuần 7

- **`[T7]` YOLO 640×640:** khi trộn 30% – 50% ảnh thời tiết vào tập train, nên ưu tiên tỉ trọng `night` và `rain` (2 kịch bản giảm mạnh nhất), dùng chính `augment_weather.py` **chỉ trên split train**. Báo cáo thêm **recall** của từng kịch bản bên cạnh mAP.
- **`[T8]` ROI Classifier:** nhầm lẫn ban đêm giữa `cam_re_trai`, `cam_re_phai` và `cam_quay_dau` là rủi ro trực tiếp cho kiến trúc P1, vì classifier chỉ nhìn vùng crop. Nên tăng cường độ sáng, tương phản và nhiễu khi train, và đánh giá riêng ma trận nhầm lẫn của 3 lớp này.
- **Báo nhầm `toc_do_60`:** lớp `12_background` của bộ ROI (`[K4]`) đã có biển 80 km/h và các biển tròn viền đỏ ngoài 12 lớp làm mẫu âm, giúp classifier học cách không báo nhầm các biển này.
- **`[T6-PR]` hoàn tất:** kết quả 320ft đã được bổ sung vào bảng benchmark; các bước tiếp theo là YOLO 640 (`[T7]`) và ROI Classifier (`[T8]`).
