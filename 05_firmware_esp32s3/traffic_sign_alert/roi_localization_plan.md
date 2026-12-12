# Tìm và cắt biển cho ROI Classifier — phương án triển khai

## Trạng thái thật

- Firmware mặc định vẫn cắt cố định 160×160 ở góc trên phải của ảnh VGA. Đây không phải tự định vị biển.
- Đã bổ sung `src/roi_proposals.h` và môi trường **thử nghiệm** `esp32s3_auto_roi`: quét toàn khung theo màu đỏ/xanh/vàng, nối thành phần, lọc tỷ lệ, tạo crop vuông có lề, phân loại tối đa 3 crop/khung.
- Không thay đổi môi trường mặc định. **Không chọn cách tìm bằng màu làm phương án nhận diện ngoài đường**: phép đo validation bên dưới còn bỏ sót nhiều.
- Chưa build ESP-IDF hoặc chạy chế độ mới trên bo thật. Kết quả test C++ trên host không xác nhận FPS, RAM, dòng điện hoặc độ chính xác trên camera thật.

## Đo riêng bước tìm vùng biển

Đo bằng chính header C++ của firmware qua `host_tests/roi_proposals_runner.cpp`, với `03_models_benchmark/roi/evaluate_roi_proposals.py`. Ảnh toàn cảnh Dataset v2 resize 640×480 để mô phỏng kích thước VGA; đây không phải luồng camera thật và cách resize này có thể khác camera.

| Validation | Giá trị |
|---|---:|
| Ảnh toàn cảnh | 659 |
| Biển được gán nhãn | 852 |
| Recall proposal ở IoU ≥ 0,5, tối đa 3 vùng | 6,69% |
| Có crop dùng được trên toàn bộ biển | 11,50% |
| Có crop dùng được trên biển đủ cạnh 12 px ở ảnh nguồn (792 biển) | 12,37% |
| Crop góc phải cố định: có crop dùng được trên toàn bộ biển | 0,70% |

Định nghĩa **crop dùng được**: chứa ít nhất 80% diện tích bbox nhãn và diện tích crop không vượt 4 lần bbox nhãn. Đây là tiêu chí đề xuất để tránh tính một vùng nền rất lớn là đã cắt đúng biển. Mốc cố định 0,70% dùng cùng tiêu chí này; **không phải accuracy 0,70% của firmware**. Không lấy recall proposal hay accuracy ảnh crop để gọi là độ chính xác toàn hệ thống.

Nguyên nhân quan sát được: vùng màu của quần áo, xe, cây/biển quảng cáo chiếm các ứng viên đầu; biển nhỏ chỉ còn vài ô khi quét 160×120; vòng màu mờ/bị che dễ đứt. Kết quả lưu trong `03_models_benchmark/roi_localization/roi_proposal_metrics_val.json` và CSV theo từng biển (`roi_proposal_per_sign_val.csv`).

## Giải pháp đề xuất cho tự định vị biển

Luồng mục tiêu: **camera → detector nhỏ định vị biển → cắt vuông có lề → MobileNetV2 ROI INT8 → chống báo nhầm theo vị trí/lớp → OLED/còi**.

1. Huấn luyện một detector một lớp `traffic_sign` chỉ để tìm bbox, tận dụng nhãn Dataset v2 hiện có. Giữ nguyên train/val/test; không cần tự gán nhãn lại mọi ảnh.
2. Thử nghiệm kiến trúc dành cho ESP32 như **ESPDet-Pico** của Espressif. Đây là ứng viên cần kiểm chứng, chưa có weights biển báo hoặc tích hợp trong firmware này. Nguồn chính thức: [ESP-Detection](https://github.com/espressif/esp-detection). Số liệu hãng cho bài toán mèo không được dùng làm FPS/accuracy biển báo của nhóm.
3. Xuất/đo detector trước trên bo. ESP-Detection dùng **ESP-DL**, trong khi firmware hiện dùng **TFLite Micro**; cần nhánh tích hợp runtime và decoder riêng, không đổi tên `.espdl` thành `.h` TFLite. Không nạp trực tiếp YOLO ONNX vào decoder classifier/SSD hiện tại.
4. Sau khi detector đạt recall phù hợp trên validation, đánh giá classifier trên **crop detector tạo ra**, không chỉ crop từ nhãn. Có thể phải bổ sung crop lỗi và nền từ train để huấn luyện lại classifier; không đưa crop val/test vào train.
5. Đo tổng thời gian `camera + detector + crop + classifier + quyết định`, Tensor Arena/PSRAM, dòng mA và soak 30 phút. Hai model có thể vượt ngân sách độ trễ; nếu vậy so detector 10 lớp chạy một lần với luồng hai bước và chọn theo số đo.

Đã chuẩn bị dữ liệu định vị một lớp tại `01_dataset/processed/sign_localizer/` bằng `03_models_benchmark/roi/prepare_sign_proposal_dataset.py`: train 2.307 ảnh / 2.920 bbox, val 659 / 852, test 329 / 423. ID 0..11 được gộp thành `traffic_sign=0`; giữ ảnh âm tính. Đã kiểm tra SHA256 không có ảnh giống hệt qua các split, nhưng điều này không thay thế kiểm tra nhóm video của Dataset v2. **Chuẩn bị dataset không có nghĩa đã train detector.**

## Phân công cần nhóm chốt

- Trung: train/đánh giá detector định vị và classifier; cung cấp weights, chuẩn hóa, thứ tự lớp, báo cáo.
- Sơn: quantization đúng runtime, đối chiếu sai lệch sau nén, kích thước và toán tử.
- Duy: tích hợp camera/crop/runtime, đo hiệu năng, kiểm tra tọa độ và hướng camera, demo bo thật.
- Khang: rà nhãn, bổ sung mẫu đa dạng và các lớp 5/10 còn thiếu.

Đây là đề xuất phối hợp, chưa phải xác nhận trưởng nhóm đã giao thêm detector cho các thành viên.

## Cách chạy bản tìm bằng màu để nghiên cứu

Chỉ dùng để đo/so sánh, không tuyên bố đã giải quyết tự tìm biển.

```sh
g++ -std=c++11 -O2 -Wall -Wextra 05_firmware_esp32s3/traffic_sign_alert/host_tests/roi_proposals_runner.cpp -o runs/roi_proposals_runner
python 03_models_benchmark/roi/evaluate_roi_proposals.py --runner runs/roi_proposals_runner --split val
```

Windows có thể dùng đuôi `.exe`; MinGW cũ cần thư mục `bin` trong PATH. Header chạy được với C++11; các host test decoder cũ của repo cần thư viện chuẩn C++17 đầy đủ.

Sau khi Sơn cung cấp **classifier 11 lớp (10 lớp biển + nền), INT8, input [-1,1], batch 1** đúng thứ tự `ce340_roi_cls_v2/classes.txt`:

```sh
./05_firmware_esp32s3/pio.sh traffic_sign_alert run -e esp32s3_auto_roi -t clean
./05_firmware_esp32s3/pio.sh traffic_sign_alert run -e esp32s3_auto_roi
```

Chế độ này từ chối model SSD/mock và classifier sai số lớp (kể cả bản 13 lớp cũ train trên `ce340_roi_cls_v1`) thay vì âm thầm trở lại crop cố định. Workspace tìm vùng dùng 76.800 byte PSRAM; giữ framebuffer trong lúc xử lý tối đa 3 ứng viên nên phải đo lại độ trễ/camera buffer. Không có ứng viên thì không gọi classifier; frame lỗi/không có biển làm đứt chuỗi xác nhận. Ứng viên nhảy sang vị trí khác cũng làm đứt chuỗi. Dòng `CSV,status` tổng hợp số vùng đề xuất, số lần Invoke và thời gian trung bình/tối đa tìm ROI mỗi giây để tránh in một dòng mỗi frame; điểm đề xuất màu không phải xác suất loại biển.
