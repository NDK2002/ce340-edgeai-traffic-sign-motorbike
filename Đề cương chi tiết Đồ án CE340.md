# ĐỀ CƯƠNG CHI TIẾT ĐỒ ÁN MÔN HỌC CE340

Môn học: **Trí tuệ nhân tạo cho Hệ thống nhúng (CE340.G12.LT.TTNT)**
Học kỳ 1, năm học 2026 - 2027
Khoa Kỹ thuật Máy tính, Trường Đại học Công nghệ Thông tin, ĐHQG-HCM

## Thông tin chung

- Nhóm thực hiện: **Nhóm 007** (5 thành viên)
- Tên đề tài (Tiếng Việt): **Hệ thống nhận diện biển báo giao thông đường bộ Việt Nam cho xe máy trong điều kiện thời tiết phức tạp dựa trên Edge AI & TinyML**
- Tên đề tài (Tiếng Anh): _Traffic Sign Recognition System for Motorbikes in Vietnam under Adverse Weather Conditions Based on Edge AI and TinyML_
- Cán bộ hướng dẫn: ThS. Phan Đình Duy (`duypd@uit.edu.vn`)
- Thời gian thực hiện: Từ ngày 04/11/2026 đến ngày 15/12/2026 (thực hiện Tuần 3 - Tuần 8; báo cáo đồ án tính điểm cuối kỳ ở Tuần 9, ngày bảo vệ đã đăng ký 23/12/2026)

Tóm tắt đề tài: Đề tài hướng đến xây dựng hệ thống nhận diện biển báo giao thông Việt Nam dành cho xe máy, có khả năng hoạt động độc lập trong điều kiện thời tiết phức tạp. Nhóm thực hiện thu thập, xử lý và tăng cường dữ liệu hình ảnh; huấn luyện, so sánh các mô hình học sâu như YOLO, MobileNet và tối ưu bằng kỹ thuật TinyML, lượng tử hóa INT8 để triển khai trên thiết bị nhúng ESP32-S3. Kết quả mong đợi là thiết bị nhỏ gọn gắn trên xe máy, có khả năng nhận diện biển báo theo thời gian thực và cảnh báo bằng hình ảnh, âm thanh, góp phần nâng cao an toàn giao thông.

Danh sách thành viên Nhóm 007:

| STT | Họ và tên        |    MSSV    |  Lớp   | Vai trò trong đồ án                                                                                                    |
| :-: | :--------------- | :--------: | :----: | :--------------------------------------------------------------------------------------------------------------------- |
|  1  | Trần Hoàng Hôn   | `26410046` | CE2026 | Trưởng nhóm, quản lý tiến độ, kiểm tra tích hợp, thiết kế mạch và giao tiếp ngoại vi (OLED, Buzzer, LED)               |
|  2  | Nguyễn Duy Khang | `26410055` | CE2026 | Phụ trách dữ liệu: thu thập, gán nhãn biển báo Việt Nam và xây dựng script tăng cường ảnh thời tiết phức tạp           |
|  3  | Phạm Thành Trung | `26410141` | CE2026 | Phụ trách huấn luyện mô hình: train và so sánh YOLOv8n, YOLOv5u nano, MobileNetV2-SSD                                  |
|  4  | Vũ Văn Duy       | `26410031` | CE2026 | Phụ trách phần cứng và firmware: nạp mô hình lên ESP32-S3, thi công hộp gắn ghi-đông và đo hiệu năng (FPS, độ trễ, mA) |
|  5  | Hoàng Cao Sơn    | `25730061` | CE2026 | Phụ trách tối ưu hóa TinyML: cắt tỉa (Pruning) và lượng tử hóa 8-bit (Quantization INT8) bằng TFLite/ONNX              |

## I. Nội dung đề tài

### 1. Tổng quan đề tài và lý do thực hiện

Tại Việt Nam, xe máy chiếm hơn 80% tổng lưu lượng phương tiện giao thông đường bộ. Khi di chuyển trong đô thị đông đúc như TP.HCM hay Hà Nội, người lái thường xuyên gặp các tình huống khó quan sát biển báo: biển bị tán cây, dây điện hoặc biển quảng cáo che khuất một phần; trời mưa làm đọng nước và giảm độ tương phản; thiếu sáng vào ban đêm; cộng thêm độ rung của ghi-đông khi xe chạy. Những điều kiện này dễ dẫn tới việc vô tình đi vào đường cấm, vượt tốc độ cho phép hoặc gặp nguy hiểm tại giao lộ.

Trên ô tô, các hệ thống hỗ trợ lái xe (ADAS) và camera hành trình nhận diện biển báo như Vietmap, 70mai hay Mobileye đã khá phổ biến. Tuy nhiên với xe máy, hiện vẫn chưa có nhiều thiết bị nhúng nhỏ gọn, giá thành phù hợp hỗ trợ cảnh báo biển báo trực tiếp bằng thị giác máy tính; các dòng xe tay ga hoặc xe điện phổ thông chủ yếu mới dừng ở kết nối Bluetooth hiển thị thông báo điện thoại hoặc bản đồ GPS cơ bản.

#### Khảo sát các nghiên cứu liên quan

Hai bài báo quốc tế:

1. Abderrahmane Smaali, Said Ben Alla, Abdellah Touhafi (2025). _"TSRACE-AI: Traffic Sign Recognition Accelerated with Co-Designed Edge AI Based on Hybrid FPGA Architecture for ADAS"_. _Information_ (MDPI), Vol. 16, No. 8, Art. 703, DOI: `10.3390/info16080703`. Nghiên cứu áp dụng lượng tử hóa số nguyên 8-bit cho mạng CNN gọn nhẹ trên phần cứng biên (PYNQ-Z2), cho thấy lượng tử hóa 8-bit giảm đáng kể độ phức tạp tính toán và bộ nhớ nhưng vẫn đạt độ chính xác 96,4% trên tập validation của GTSRB với độ trễ khoảng 1,17 ms mỗi ảnh.
2. Weizhen Song, Shahrel Azmin Suandi (2023). _"TSR-YOLO: A Chinese Traffic Sign Recognition Algorithm for Intelligent Vehicles in Complex Scenes"_. _Sensors_ (MDPI), Vol. 23, No. 2, Art. 749, DOI: `10.3390/s23020749`. Nhóm tác giả cải tiến mạng nhẹ YOLOv4-tiny bằng mô-đun chú ý BECA và khối SPP dày nhằm nâng khả năng nhận diện biển báo trong điều kiện ánh sáng thay đổi, thời tiết xấu và khoảng cách xa, đạt mAP 92,77% trên tập CCTSDB2021.

Hai nghiên cứu trong nước (nhóm tác giả Việt Nam):

1. Phuong-Nam Tran, Nhat Truong Pham, Nam Van Hai Phan, Duc Tai Phan, Cuong Tuan Nguyen, Duc Ngoc Minh Dang (2024). _"Towards Real-Time Vietnamese Traffic Sign Recognition on Embedded Systems"_. _2024 15th International Conference on Information and Communication Technology Convergence (ICTC)_, IEEE, pp. 1-6, DOI: `10.1109/ICTC62082.2024.10827558`. Nghiên cứu mở rộng bộ dữ liệu biển báo Việt Nam VTSDB100 (100 lớp thu thập tại TP.HCM) và tối ưu YOLOv8n kết hợp TensorRT cùng lượng tử hóa để đạt tốc độ thời gian thực lên đến 32 FPS trên bo mạch nhúng Jetson Nano 2GB.
2. Pham Xuan Tung, Nguyen Luong Thien, Pham Van Bach Ngoc, Minh Hung Vu (2024). _"Research and Development of a Traffic Sign Recognition Module in Vietnam"_. _Engineering, Technology & Applied Science Research (ETASR)_, Vol. 14, No. 1, pp. 12740-12744, DOI: `10.48084/etasr.6658`. Nghiên cứu xây dựng tập ảnh biển báo thực tế tại Việt Nam dưới nhiều điều kiện ánh sáng và thời tiết, tinh chỉnh YOLOv5 rút gọn và triển khai thử nghiệm trên nền tảng nhúng NVIDIA Jetson.

#### Các vấn đề cần giải quyết

1. Thu thập, chuẩn hóa và tăng cường dữ liệu biển báo giao thông Việt Nam (theo QCVN 41:2019/BGTVT) tập trung vào 4 tình huống khó: che khuất một phần, mờ do chuyển động, mưa đọng trên ống kính và thiếu sáng ban đêm.
2. Huấn luyện và so sánh các kiến trúc phát hiện đối tượng gọn nhẹ (YOLOv8n, YOLOv5u nano, MobileNetV2-SSD) trên cùng bộ dữ liệu và quy ước đánh giá.
3. Áp dụng kỹ thuật tối ưu hóa TinyML gồm cắt tỉa cấu trúc (Structured Pruning) và lượng tử hóa số nguyên 8-bit (Post-Training Quantization INT8) để giảm dung lượng mô hình nạp vừa bộ nhớ vi điều khiển ESP32-S3.
4. Lắp ráp phần cứng gắn ghi-đông xe máy gồm camera, bo ESP32-S3, màn hình OLED I2C, đèn LED và còi Buzzer với mục tiêu độ trễ phản hồi mỗi khung hình dưới 150 ms.

#### Sơ đồ khối giải pháp

Luồng xử lý của hệ thống gồm 4 khối nối tiếp:

| Thứ tự | Khối xử lý         | Chức năng chính                                                                                                                                   |
| :----: | :----------------- | :------------------------------------------------------------------------------------------------------------------------------------------------ |
|   1    | Thu nhận hình ảnh  | Camera góc rộng (OV2640/OV3660) gắn phía trước xe, thu khung hình QVGA/VGA liên tục                                                               |
|   2    | Tiền xử lý         | Kiểm tra chất lượng khung hình, cắt vùng quan tâm (ROI bên lề phải) và resize về kích thước đầu vào của mô hình                                   |
|   3    | Suy luận Edge AI   | Bo mạch ESP32-S3 chạy mô hình lượng tử hóa INT8 qua `tflite-micro` / `ESP-NN` để nhận diện 12 lớp biển báo theo QCVN 41:2019                      |
|   4    | Cảnh báo người lái | Hiển thị biểu tượng và tên biển báo trên màn hình OLED mini gắn ghi-đông, đồng thời bật LED đỏ và còi Buzzer khi gặp biển cấm hoặc biển nguy hiểm |

### 2. Mục tiêu của đề tài

Mục tiêu chung là xây dựng một thiết bị nhúng nhỏ gọn gắn trên xe máy, xử lý hình ảnh trực tiếp tại thiết bị (offline, không phụ thuộc Internet) để nhận diện biển báo giao thông Việt Nam theo thời gian thực và phát cảnh báo kịp thời cho người lái.

Các mục tiêu cụ thể:

1. Về phần cứng: lắp ráp module gồm bo ESP32-S3-CAM, camera, màn hình OLED I2C, LED cảnh báo, còi Buzzer và nút tắt còi; đóng gói gọn gàng, cấp nguồn 5V từ cổng USB hoặc pin sạc dự phòng.
2. Về mô hình và tối ưu hóa: huấn luyện 3 kiến trúc phát hiện đối tượng nhẹ; áp dụng Pruning và Quantization INT8 để giảm kích thước mô hình >= 70% so với bản FP32, tương thích tập toán tử của `tflite-micro` / `ESP-NN`.
3. Về hiệu năng: hướng tới độ chính xác mAP@0.5 >= 85% trong điều kiện thường (và >= 75% ở điều kiện thời tiết khó), tốc độ xử lý >= 5 - 15 FPS tùy cấu hình khung hình/ROI, độ trễ suy luận một khung hình < 150 ms.
4. Về giao diện cảnh báo: hiển thị biểu tượng biển báo dễ quan sát trên OLED gắn ghi-đông và phát tín hiệu còi/LED khi phát hiện liên tiếp nhiều khung hình nhằm hạn chế báo nhầm.

### 3. Phương pháp thực hiện và tổ chức nhóm

Nhóm chia công việc song song theo 5 mảng (dữ liệu, tăng cường ảnh, huấn luyện, tối ưu hóa TinyML và phần cứng/firmware). Ngay từ Tuần 4, nhóm thống nhất trước cấu trúc danh mục 12 lớp (`classes.yaml`), định dạng dữ liệu vào/ra và bộ dữ liệu mẫu nhỏ để các thành viên phát triển và kiểm thử độc lập trước khi ghép dữ liệu và mô hình thật.

- Nghiên cứu tài liệu: tra cứu quy chuẩn QCVN 41:2019/BGTVT, datasheet vi điều khiển ESP32-S3 (Xtensa LX7 có tập lệnh vector tăng tốc AI), cảm biến camera OV2640/OV3660, tài liệu TensorFlow Lite for Microcontrollers (TFLM) và ONNX.
- Thực nghiệm dữ liệu và mô hình: tổng hợp dữ liệu biển báo Việt Nam kết hợp ảnh/video thực tế, gán nhãn chuẩn YOLO, tạo ảnh thời tiết bằng `Albumentations`, huấn luyện 3 mô hình baseline trên GPU rồi áp dụng Pruning và PTQ INT8.
- Kiểm thử và đo đạc: đánh giá mô hình bằng Precision, Recall, F1-Score, mAP@0.5 trên tập test thường và tập test thời tiết; trên phần cứng đo trực tiếp thời gian suy luận (ms), FPS, dung lượng SRAM/PSRAM, Flash, nhiệt độ chip và dòng tiêu thụ (mA).

### 4. Các nội dung chính của đề tài

1. Khảo sát và lập kế hoạch (Tuần 3): tổng quan tài liệu trong và ngoài nước, chốt 12 lớp biển báo theo QCVN 41:2019/BGTVT, thiết kế sơ đồ khối phần cứng và phần mềm, lập đề cương và bảng tiến độ Tuần 3 - Tuần 8.
2. Thu thập dữ liệu và tăng cường ảnh thời tiết (Tuần 4 - Tuần 5): gom nguồn dữ liệu công khai và ảnh dashcam tại Việt Nam, chuẩn hóa nhãn 12 lớp, chia Train/Val/Test (70/20/10) không rò rỉ khung hình cùng cảnh, và viết script `Albumentations` giả lập mưa, mờ rung, che khuất, thiếu sáng.
3. Huấn luyện và so sánh mô hình (Tuần 4 - Tuần 6): xây dựng script huấn luyện và đánh giá thống nhất cho YOLOv8n, YOLOv5u nano, MobileNetV2-SSD trên GPU; so sánh độ chính xác và độ phức tạp để chọn mô hình đưa sang bước nén.
4. Tối ưu hóa TinyML (Tuần 4 - Tuần 6): thực hiện lượng tử hóa Full INT8 bằng tập ảnh hiệu chuẩn đại diện (100 - 200 ảnh), khảo sát cắt tỉa cấu trúc (20% - 40%), lập bảng đối chiếu giữa độ chính xác, dung lượng và độ trễ, rồi xuất mảng C-array `.h` cho firmware.
5. Tích hợp phần cứng, thực nghiệm và báo cáo (Tuần 5 - Tuần 8): lập trình firmware ESP32-S3 đọc camera, chạy suy luận và điều khiển OLED/Buzzer/LED; lắp ráp hộp bảo vệ gắn ghi-đông; đo đạc chạy liên tục (soak test), quay video thử nghiệm và hoàn thiện báo cáo đồ án cùng slide bảo vệ.

### 5. Giới hạn của đề tài

- Phạm vi lớp biển báo: do quỹ thời gian thực nghiệm khoảng 6 tuần (Tuần 3 - Tuần 8), đề tài tập trung vào 12 loại biển báo phổ biến ảnh hưởng trực tiếp tới xe máy trong đô thị Việt Nam:
  - Nhóm biển cấm (P): Cấm đi ngược chiều (P.102), Cấm rẽ trái (P.123a), Cấm rẽ phải (P.123b), Cấm quay đầu (P.124a), Cấm xe mô tô (P.104 / P.111a).
  - Nhóm biển hiệu lệnh (R): Hướng đi thẳng phải theo (R.301a), Vòng xuyến (R.303).
  - Nhóm biển tốc độ tối đa (P.127): 40 km/h, 50 km/h, 60 km/h.
  - Nhóm biển nguy hiểm (W): Giao nhau có tín hiệu đèn (W.209), Đi chậm (W.245).
- Phạm vi môi trường: tập trung các tình huống biển bị che khuất dưới 40% diện tích, mờ chuyển động ở dải tốc độ đô thị 30 - 50 km/h, mưa nhẹ và ánh sáng yếu.
- Phạm vi phần cứng: xử lý hoàn toàn offline trên thiết bị biên, không gửi ảnh lên máy chủ qua 4G/Cloud.

### 6. Đối tượng nghiên cứu

- Phần cứng: vi điều khiển ESP32-S3-CAM N16R8 (16 MB Flash, 8 MB OPI PSRAM), camera OV2640/OV3660, màn hình OLED SH1106 I2C 1.3 inch, còi Buzzer 5V và LED cảnh báo.
- Phần mềm và thuật toán: kiến trúc YOLOv8n, YOLOv5u nano, MobileNetV2-SSD; kỹ thuật PTQ INT8 và Structured Pruning; các thư viện TensorFlow, TFLite Micro, ONNX, OpenCV, Albumentations và ESP-IDF / PlatformIO.

### 7. Kết quả dự kiến

- Phần cứng: mạch nhận diện biển báo gắn ghi-đông hoạt động ổn định với nguồn 5V, hiển thị biểu tượng trên OLED và phát cảnh báo âm thanh/ánh sáng khi phát hiện biển báo.
- Phần mềm và mô hình: bộ dữ liệu biển báo Việt Nam 12 lớp kèm script tăng cường thời tiết; mã nguồn huấn luyện, lượng tử hóa INT8 và cắt tỉa; firmware suy luận trên ESP32-S3 với dung lượng mô hình giảm >= 70% so với FP32 và độ trễ mỗi khung hình < 150 ms.
- Tài liệu: báo cáo đồ án theo quy chuẩn Khoa KTMT (khoảng 40 - 50 trang), slide thuyết trình, kho mã nguồn và video demo thực tế.

## II. Kế hoạch thực hiện (Tuần 3 - Tuần 8) và lịch báo cáo (Tuần 9)

|  Tuần  |     Thời gian      | Nội dung công việc                                                                                                                                                                                                                   | Phụ trách chính                                                               | Sản phẩm bàn giao                                                                                                | Tiến độ kế hoạch |
| :----: | :----------------: | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :---------------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------- | :--------------: |
| Tuần 3 | 04/11 - 10/11/2026 | Lập đề cương chi tiết, chốt 12 lớp biển báo, phân công nhiệm vụ và chuẩn bị môi trường làm việc.                                                                                                                                     | Trần Hoàng Hôn và cả nhóm                                                     | Đề cương chi tiết (Word), bảng tiến độ (Excel)                                                                   |     Khởi tạo     |
| Tuần 4 | 11/11 - 17/11/2026 | Thu thập dữ liệu biển báo Việt Nam; chuẩn bị script tăng cường thời tiết; chốt linh kiện ESP32-S3-CAM và sơ đồ nối dây; dựng khung train, script nén INT8 và firmware đo trên dữ liệu mẫu.                                           | Nguyễn Duy Khang, Vũ Văn Duy, Hoàng Cao Sơn, Phạm Thành Trung, Trần Hoàng Hôn | Quy ước 12 lớp (`classes.yaml`), BOM phần cứng, khung train/eval, script PTQ mẫu, firmware đo và driver ngoại vi |     Dự kiến      |
| Tuần 5 | 18/11 - 24/11/2026 | Chuẩn hóa dataset thật (>= 1.000 ảnh) và sinh ảnh thời tiết; huấn luyện các mô hình baseline; hoàn thiện script PTQ INT8 cho mô hình thật; nhận bo mạch và chuẩn bị firmware cảnh báo; nộp Báo cáo Tuần 5.                           | Nguyễn Duy Khang, Phạm Thành Trung, Hoàng Cao Sơn, Vũ Văn Duy, Trần Hoàng Hôn | Dataset thật 12 lớp, 20 ảnh kiểm chứng thời tiết, script PTQ thật, firmware demo và Báo cáo Tuần 5               |     Dự kiến      |
| Tuần 6 | 25/11 - 01/12/2026 | Kiểm tra phần cứng thật trên breadboard; mở rộng dataset v2; chuẩn bị script Structured Pruning (20% - 40%) và phân tích Pareto; nộp Báo cáo Tuần 6.                                                                                 | Vũ Văn Duy, Nguyễn Duy Khang, Hoàng Cao Sơn, Phạm Thành Trung, Trần Hoàng Hôn | Kết quả kiểm tra bo thật, dataset v2, script Pruning/Pareto, khung báo cáo đánh đổi và Báo cáo Tuần 6            |     Dự kiến      |
| Tuần 7 | 02/12 - 08/12/2026 | Chốt weights thật (`batch = 1`), chạy lượng tử hóa INT8 và Pruning; nạp mô hình thật lên ESP32-S3-CAM; đo soak test 30 phút (độ trễ ms, FPS, RAM/Flash, dòng điện mA) và nộp Báo cáo Tuần 7.                                         | Phạm Thành Trung, Hoàng Cao Sơn, Vũ Văn Duy, Trần Hoàng Hôn                   | Mô hình nén `.tflite`/`.h`, bảng đánh đổi mAP/Latency/Size, số liệu đo thực tế và Báo cáo Tuần 7                 |     Dự kiến      |
| Tuần 8 | 09/12 - 15/12/2026 | Tham gia buổi hướng dẫn trình bày báo cáo và slide (09/12); đóng hộp gắn ghi-đông thử nghiệm thực tế, quay video demo; kiểm tra sửa lỗi toàn hệ thống; hoàn thiện Báo cáo đồ án (Word/PDF), slide thuyết trình và đóng gói mã nguồn. | Cả nhóm (Trần Hoàng Hôn điều phối)                                            | Thiết bị gắn xe thử nghiệm, video demo, báo cáo đồ án, slide và mã nguồn hoàn chỉnh                              |     Dự kiến      |
| Tuần 9 |     23/12/2026     | Báo cáo và bảo vệ nghiệm thu đồ án trước lớp theo lịch đã đăng ký ngày 23/12/2026; nộp trọn bộ báo cáo, slide và mã nguồn.                                                                                                       | Cả nhóm 5 thành viên                                                          | Trình bày báo cáo và demo sản phẩm trước giảng viên                                                              |  Báo cáo đồ án   |

## Xác nhận của các bên

**CÁN BỘ HƯỚNG DẪN**
_(Ký và ghi rõ họ tên)_

**ThS. Phan Đình Duy**

_TP. Hồ Chí Minh, ngày 10 tháng 11 năm 2026_
**ĐẠI DIỆN NHÓM SINH VIÊN THỰC HIỆN**
_(Ký và ghi rõ họ tên)_

**Trần Hoàng Hôn** _(Trưởng nhóm)_
