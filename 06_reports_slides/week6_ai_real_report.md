# Báo cáo nhánh AI Tuần 6 — T5/T6

- **Phụ trách:** Phạm Thành Trung (`ptrungdev`)
- **Ngày chạy:** 01–05/12/2026
- **Trạng thái:** đã huấn luyện và đánh giá mô hình thật; chưa đạt ngưỡng mAP@0.5 75%; chưa đo trên ESP32-S3.

## 1. Dữ liệu và cách đánh giá

Dùng Dataset v2 đã merge, gồm 2.307 ảnh train, 659 ảnh validation và 329 ảnh test (4.195 biển báo, 12 lớp). Audit kiểm tra nhãn và không phát hiện ảnh trùng pixel xuyên giữa các split. Lớp `huong_di_thang` không có mẫu ở bất kỳ split nào; `giao_nhau_den_tin_hieu` có 18 mẫu train nhưng không có mẫu validation/test. Vì vậy các metric macro bên dưới chỉ tính lớp có ground truth; không thể diễn giải là độ chính xác đủ cả 12 lớp.

Các baseline YOLO chạy 50 epoch ở 160×160, seed 42, batch 16; MobileNetV2-SSD chạy 30 epoch, alpha 0,35, batch 16 và chọn checkpoint theo validation loss. Sau đó fine-tune YOLOv5u nano ở 320×320, batch 8, đủ 50 epoch: khởi tạo từ checkpoint 160×160 và resume optimizer sau epoch 41 khi dung lượng máy được giải phóng. Tất cả lượt YOLO tắt lật ngang/dọc vì đảo ảnh có thể đổi nghĩa biển rẽ trái/phải. Mọi ngưỡng confidence được chọn trên validation, không tinh chỉnh trên test. P/R/F1 là macro trên lớp có dữ liệu; mAP là AP nội suy 101 điểm, IoU 0,50 và trung bình IoU 0,50–0,95.

## 2. Kết quả validation — T5

| Mô hình | P | R | F1 | mAP@0.5 | mAP@0.5:0.95 | Ngưỡng conf |
|---|---:|---:|---:|---:|---:|---:|
| MobileNetV2-SSD α=0,35 | 0,2186 | 0,1646 | 0,1701 | 0,1152 | 0,0422 | 0,144 |
| YOLOv8n | 0,5545 | 0,3510 | 0,3962 | 0,3573 | 0,2333 | 0,236 |
| YOLOv5u nano | 0,5837 | 0,3566 | 0,4202 | 0,3839 | 0,2437 | 0,189 |
| YOLOv5u nano fine-tune 320×320 | 0,6513 | 0,4612 | 0,5196 | **0,4906** | **0,3794** | 0,319 |

Mục tiêu 0,75 chưa đạt. Checkpoint fine-tune 320×320 tốt nhất trên validation; tuy nhiên điểm validation không đại diện cho chất lượng test và model chưa tương thích decoder ESP32 hiện tại. SSD là nhánh có định dạng phù hợp với pipeline lượng tử hóa/decoder hiện tại, song validation mAP thấp; chỉ nên dùng để mở khóa kiểm tra tích hợp và đo phần cứng, chưa đủ cơ sở tuyên bố nhận diện đạt yêu cầu. YOLO được xuất kèm cho benchmark và tối ưu phía host.

Trên test độc lập 329 ảnh, checkpoint 320×320 với ngưỡng confidence 0,319 đã chọn từ validation đạt P=0,4247, R=0,3100, F1=0,3452, mAP@0.5=0,3490 và mAP@0.5:0.95=0,2274. Khoảng cách so với validation cho thấy còn tổng quát hóa kém; không dùng test để chọn checkpoint hoặc ngưỡng.

## 3. Đối chứng FP32/INT8 — T6

MobileNetV2-SSD α=0,35 được lượng tử hóa hoàn toàn INT8 bằng 150 ảnh hiệu chuẩn lấy từ train. Batch cố định 1; input `[1,160,160,3]`, output SSD `[1,3752,4]` và `[1,3752,13]`, tất cả I/O INT8. Kích thước `.keras`: 7.109.396 byte; `.tflite`: 1.935.136 byte, giảm 72,78%. Bộ tên toán tử khớp allowlist hiện tại; đây chưa phải xác nhận kernel/Tensor Arena chạy được trên TFLite Micro/ESP-NN.

| Tập test | FP32 mAP@0.5 | INT8 mAP@0.5 | Chênh lệch INT8 so với FP32 |
|---|---:|---:|---:|
| Clean | 2,2910% | 2,2514% | −0,0396 điểm % |
| Mưa mô phỏng | 1,3595% | 1,5110% | +0,1515 điểm % |
| Nhòe chuyển động mô phỏng | 1,3598% | 1,5551% | +0,1953 điểm % |
| Che khuất mô phỏng | 1,1879% | 1,2797% | +0,0918 điểm % |
| Đêm mô phỏng | 2,4742% | 2,6324% | +0,1583 điểm % |

Các tập thời tiết gồm 329 ảnh mỗi kịch bản, sinh từ ảnh clean test; không dùng dữ liệu này để huấn luyện hoặc chọn threshold. Việc INT8 cao hơn FP32 ở vài kịch bản không chứng minh lượng tử hóa cải thiện độ chính xác: metric của SSD rất thấp và chênh lệch nhỏ. Kết quả hiện chỉ cho thấy sai khác lượng tử hóa trong pipeline host.

### YOLOv5u nano fine-tune 320×320 trên các tập weather

Sau khi nhận góp ý bàn giao, checkpoint tốt nhất 320×320 được chấm thêm trên đủ bốn weather set, vẫn dùng confidence 0,319 đã chọn từ validation. Mỗi set có 329 ảnh; không điều chỉnh threshold trên các tập này.

| Điều kiện test | P | R | F1 | mAP@0.5 | mAP@0.5:0.95 |
|---|---:|---:|---:|---:|---:|
| Mưa mô phỏng | 0,3368 | 0,1307 | 0,1861 | 16,74% | 10,62% |
| Nhòe chuyển động mô phỏng | 0,3722 | 0,1948 | 0,2427 | 21,15% | 10,22% |
| Che khuất mô phỏng | 0,3460 | 0,1902 | 0,2348 | 21,29% | 10,84% |
| Đêm mô phỏng | 0,4810 | 0,0904 | 0,1460 | 16,34% | 10,42% |

Kết quả chi tiết và confusion matrix được lưu ở [`test_weather_yolov5u_nano_320ft.csv`](../03_models_benchmark/week6_detection/test_weather_yolov5u_nano_320ft.csv) và [`confusion_matrices/week6/yolov5u_nano_320ft/`](../03_models_benchmark/confusion_matrices/week6/yolov5u_nano_320ft/). Các weather set là ảnh biến đổi tổng hợp từ clean test, không phải ghi hình thời tiết ngoài thực tế.

## 4. Hạn chế và bước tiếp theo

- Chưa đạt mục tiêu validation mAP@0.5 75%; các lớp 5 và 10 thiếu dữ liệu đánh giá, lớp 5 còn thiếu cả train.
- Weather là ảnh mô phỏng từ clean test, không đại diện kiểm tra ngoài trời mưa/đêm thật. YOLOv5u nano 320×320 đạt mAP@0.5 16,34–21,29% trên các kịch bản này, với confidence giữ cố định 0,319.
- Chưa nạp model thật lên ESP32-S3; chưa xác nhận toán tử TFLM/ESP-NN, Tensor Arena, FPS/RAM/dòng điện hoặc soak test 30 phút. Thời gian host không được báo cáo như FPS thiết bị.
- Data v2 giữ nguyên P.111 → lớp 4 `cam_xe_mo_to` theo bản đã merge; cần trưởng nhóm xác nhận trước khi đổi.
- Hướng kiến trúc P1 hai nhánh (GPU đánh giá detection, ESP32 xử lý classifier trên ROI) đã có trong quyết định Tuần 4. Với phép đo bo hiện có, phương án C (VGA crop ROI) giữ được chi tiết biển xa hơn B nhưng mới đạt khoảng 5,6 FPS với model giả; cần Duy đo lại model thật trước khi chốt vận hành.

## 5. Gói bàn giao

Gói `ce340_week6_real_handoff.zip` đã được nhóm tải và xác nhận đủ **295/295 SHA-256**, không lỗi hoặc thiếu file; gói chứa checkpoint/export batch=1 cho ba baseline và YOLOv5u nano fine-tune 320×320, SSD INT8/header, cấu hình/metric/confusion matrix, calibration subset và checksum. Gói `ce340_week6_test_weather.zip` có đủ bốn tập weather, mỗi tập 329 ảnh (1.316 ảnh tổng). Export YOLO 320×320 có input tĩnh `[1,3,320,320]`; kiểm tra parity số học ONNX đạt. Các artifact gọn để review trong PR gồm [`benchmark_real_summary.csv`](../03_models_benchmark/week6_detection/benchmark_real_summary.csv), [`comparison/benchmark_comparison_report.csv`](../03_models_benchmark/comparison/benchmark_comparison_report.csv), [`traffic_sign_model_int8.json`](../04_tinyml_optimization/traffic_sign_model_int8.json) và CSV/confusion matrix weather ở trên. Sơn vẫn cần xác nhận model/ops chạy trên TFLM; firmware hiện chưa có YOLO decoder, Duy cần đo FPS/RAM/dòng điện và soak test trên bo thật.

## 6. Nội dung cập nhật nhóm có thể gửi

> `[T5]/[T6]`: Đã train Dataset v2; fine-tune YOLOv5u nano 320×320 đủ 50 epoch, export ONNX tĩnh batch=1 (input `[1,3,320,320]`, parity đạt). Validation mAP@0.5=49,06%; test độc lập mAP@0.5=34,90% tại conf 0,319 chọn từ validation. Mục tiêu 75% chưa đạt. SSD FP32/INT8 đã được so sánh trên clean test và 4 weather set mô phỏng. Gói weights/benchmark local sẵn sàng; cần upload Drive rồi nhờ Sơn kiểm tra TFLM và Duy đo FPS/RAM/mA, soak test trên bo thật. YOLO chưa được firmware decode. Lớp 5 thiếu cả train; lớp 10 chưa có val/test.
>
> `[K3]`: Dataset v2 hiện giữ mapping P.111 → lớp 4 `cam_xe_mo_to` như bản đã merge; đề nghị giữ nguyên cho benchmark hiện tại và chỉ đổi sau khi nhóm đối chiếu ảnh nguồn/nhãn, để tránh âm thầm đổi Data Contract.
>
> Kiến trúc P1 (GPU đánh giá detection, ESP32 phân loại trên ROI) đã được ghi là thống nhất trong kế hoạch Tuần 4; đề nghị giữ quyết định đó. Checkpoint SSD hiện tại chỉ là nhánh fallback tương thích decoder để Sơn/Duy thử pipeline, chưa phải ROI classifier cuối và chưa đạt accuracy mục tiêu. Với B/C, ưu tiên thử tiếp C (VGA crop) vì biển ở 15 m còn khoảng 26 px so với 13 px ở B; số đo model giả là 5,6 FPS và 177,9 ms nên C chưa đạt ngưỡng latency <150 ms. Chốt vận hành sau khi Duy đo lại bằng model thật; B là fallback nếu C không đạt tốc độ.
