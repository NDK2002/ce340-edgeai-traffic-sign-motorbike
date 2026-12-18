# Báo cáo khảo sát đề tài và phân tích phương án thiết kế

Đồ án môn học **CE340.G12.LT.TTNT - Trí tuệ nhân tạo cho Hệ thống nhúng**  
Đề tài: **Hệ thống nhận diện biển báo giao thông đường bộ Việt Nam cho xe máy trong điều kiện thời tiết phức tạp dựa trên Edge AI & TinyML**

- Nhóm thực hiện: **Nhóm 007** (5 thành viên)
- Giảng viên hướng dẫn: ThS. Phan Đình Duy (Khoa Kỹ thuật Máy tính, UIT)
- Thời điểm lập: Tháng 11/2026 (Tuần 3, phục vụ xây dựng Đề cương chi tiết và Kế hoạch thực hiện)
- Danh sách thành viên:
  1. `26410046` - Trần Hoàng Hôn (Nhóm trưởng)
  2. `26410055` - Nguyễn Duy Khang
  3. `26410141` - Phạm Thành Trung
  4. `26410031` - Vũ Văn Duy
  5. `25730061` - Hoàng Cao Sơn

## I. Khảo sát các đề tài và sản phẩm liên quan

### 1. Trong phạm vi môn học CE340

Trong phần giới thiệu môn học (Slide 30, Chương 0), giảng viên có gợi ý hướng đề tài "Nghiên cứu và xây dựng hệ thống nhận dạng biển báo giao thông". Phần lớn các nhóm trong lớp tập trung vào các chủ đề như nhà thông minh, điểm danh khuôn mặt, phân loại nông sản hoặc phát hiện ổ gà. Hướng áp dụng nhận diện biển báo cho xe máy trong điều kiện thời tiết phức tạp (mưa, mờ rung, che khuất, thiếu sáng) kết hợp nén mô hình TinyML chạy trực tiếp trên vi điều khiển còn ít được khai thác.

### 2. Thực trạng sản phẩm thương mại

- Trên ô tô: các thiết bị camera hành trình có cảnh báo biển báo (như Vietmap, 70mai, Navicom hoặc hệ thống Mobileye) đã khá phổ biến, nhưng kích thước lớn, dùng nguồn 12V của ô tô và giá thành cao (khoảng 3 đến 8 triệu đồng).
- Trên xe máy tại Việt Nam: xe máy chiếm hơn 80% lưu lượng phương tiện nhưng các mẫu xe mới (VinFast, Honda, Yamaha) chủ yếu mới hỗ trợ kết nối Bluetooth hiển thị thông báo điện thoại hoặc bản đồ GPS, chưa có nhiều thiết bị nhúng nhỏ gọn, giá rẻ chuyên cảnh báo biển báo trực tiếp bằng camera.

### 3. Các nghiên cứu trước đây và điểm cần bổ sung

Nhiều đồ án và nghiên cứu trong nước sử dụng các tập dữ liệu biển báo Việt Nam (như Zalo AI Challenge, VTSDB) với YOLOv5, YOLOv8 hoặc Faster R-CNN, nhưng còn một số khoảng trống khi đưa vào bài toán xe máy thực tế:

1. Phần lớn dừng ở đánh giá mAP trên máy tính có GPU, chưa đo trực tiếp độ trễ, FPS và mức chiếm dụng bộ nhớ trên vi điều khiển có tài nguyên hạn chế như ESP32-S3.
2. Ít khảo sát chi tiết sự đánh đổi giữa dung lượng, độ trễ và độ chính xác khi cắt tỉa và lượng tử hóa từ FP32 xuống INT8.
3. Chưa đánh giá riêng các điều kiện đặc thù của xe máy đô thị như rung ghi-đông, mưa đọng trên kính camera và biển bị che khuất một phần bởi tán cây hoặc dây điện.

### 4. Bốn tài liệu tham khảo chính cho đề cương

Hai bài báo quốc tế:

1. Abderrahmane Smaali, Said Ben Alla, Abdellah Touhafi (2025). *"TSRACE-AI: Traffic Sign Recognition Accelerated with Co-Designed Edge AI Based on Hybrid FPGA Architecture for ADAS"*. *Information* (MDPI), Vol. 16, No. 8, Art. 703, DOI: `10.3390/info16080703`.
   Tham khảo kỹ thuật lượng tử hóa số nguyên 8-bit cho mạng CNN gọn nhẹ trên phần cứng biên (PYNQ-Z2), đạt độ chính xác 96,4% trên tập validation của GTSRB với độ trễ khoảng 1,17 ms mỗi ảnh.
2. Weizhen Song, Shahrel Azmin Suandi (2023). *"TSR-YOLO: A Chinese Traffic Sign Recognition Algorithm for Intelligent Vehicles in Complex Scenes"*. *Sensors* (MDPI), Vol. 23, No. 2, Art. 749, DOI: `10.3390/s23020749`.
   Tham khảo cách cải tiến mô hình nhẹ (YOLOv4-tiny kết hợp BECA và SPP) cho bài toán biển báo trong điều kiện ánh sáng thay đổi, thời tiết xấu và khoảng cách xa (mAP 92,77% trên CCTSDB2021).

Hai nghiên cứu trong nước (nhóm tác giả Việt Nam):

1. Phuong-Nam Tran, Nhat Truong Pham, Nam Van Hai Phan, Duc Tai Phan, Cuong Tuan Nguyen, Duc Ngoc Minh Dang (2024). *"Towards Real-Time Vietnamese Traffic Sign Recognition on Embedded Systems"*. *2024 15th International Conference on Information and Communication Technology Convergence (ICTC)*, IEEE, pp. 1-6, DOI: `10.1109/ICTC62082.2024.10827558`.
   Tham khảo cách xây dựng tập dữ liệu biển báo đường bộ Việt Nam VTSDB100 (100 lớp tại TP.HCM) và tối ưu YOLOv8n bằng TensorRT/lượng tử hóa để chạy thời gian thực lên đến 32 FPS trên Jetson Nano 2GB.
2. Pham Xuan Tung, Nguyen Luong Thien, Pham Van Bach Ngoc, Minh Hung Vu (2024). *"Research and Development of a Traffic Sign Recognition Module in Vietnam"*. *Engineering, Technology & Applied Science Research (ETASR)*, Vol. 14, No. 1, pp. 12740-12744, DOI: `10.48084/etasr.6658`.
   Tham khảo quy trình xây dựng tập ảnh biển báo thực tế tại Việt Nam, tinh chỉnh YOLOv5 gọn nhẹ và triển khai thử nghiệm trên thiết bị nhúng.

## II. So sánh phương án lắp đặt: Gắn trên xe máy và gắn mũ bảo hiểm

Khi gắn camera hỗ trợ người đi xe máy có hai phương án chính: gắn cố định trên ghi-đông/đầu xe (Phương án A) hoặc gắn trên mũ bảo hiểm (Phương án B).

| Tiêu chí | Phương án A: Gắn trên ghi-đông / đầu xe (lựa chọn) | Phương án B: Gắn trên mũ bảo hiểm (hướng mở rộng) |
| :--- | :--- | :--- |
| 1. Độ ổn định góc nhìn (FOV và ROI) | Ổn định: camera luôn hướng theo trục xe chạy, biển báo thường xuất hiện ở vùng trên bên phải khung hình nên có thể cắt ROI để giảm khối lượng tính toán. | Không ổn định: người lái thường quay đầu quan sát gương hoặc nhìn sang hai bên khiến khung hình thay đổi góc liên tục, dễ bỏ sót biển báo. |
| 2. Nguồn điện và khối lượng | Thuận tiện: có thể lấy nguồn 5V từ cổng USB xe máy, mạch hạ áp từ ắc-quy 12V hoặc pin sạc dự phòng đặt trong hộc xe mà không gây nặng tay lái. | Hạn chế: pin phải nhỏ để không làm nặng đầu; với mạch chạy camera và AI tiêu thụ khoảng 400 - 800 mA, pin nhỏ chỉ dùng được khoảng 30 - 45 phút. |
| 3. An toàn và quy chuẩn | An toàn hơn: tương tự giá đỡ điện thoại hoặc camera hành trình gắn xe máy, không tác động lên kết cấu mũ bảo hiểm. | Có rủi ro va chạm: gắn bo mạch cứng và pin lên vỏ mũ làm thay đổi kết cấu hấp thụ xung lực theo QCVN 2:2008/BKHCN. |
| 4. Giao diện cảnh báo (HMI) | Dễ triển khai: đặt màn hình OLED mini (0.96 - 1.3 inch), còi Buzzer và LED đỏ ngay cụm ghi-đông trong tầm mắt ngoại vi. | Phức tạp và tốn kém: cần thấu kính chiếu nổi HUD hoặc tích hợp tai nghe Bluetooth trong lớp mút mũ. |
| 5. Độ khả thi trong thời gian thực hiện đồ án (Tuần 3 - Tuần 8) | Phù hợp với quỹ thời gian 6 tuần: dễ đóng gói mạch vào hộp bảo vệ, gắn lên ghi-đông hoặc giá đỡ bàn test để đo đạc và quay video demo. | Dễ chậm tiến độ vì tốn nhiều thời gian gia công cơ khí mũ thay vì tập trung vào mô hình AI và tối ưu hóa nhúng. |

**Kết luận lựa chọn:** Nhóm chọn **Phương án A (gắn trên ghi-đông / đầu xe máy)** làm cấu hình triển khai chính trong đồ án CE340. Phương án B được ghi nhận như hướng mở rộng sau này.

## III. Kiến trúc phần cứng và nguyên lý hoạt động

Hệ thống gồm 3 khối chính kết nối nối tiếp:

1. **Khối thu nhận hình ảnh:** Camera góc rộng (OV2640 / OV3660) gắn phía trước xe, thu luồng ảnh liên tục ở độ phân giải QVGA/VGA.
2. **Khối xử lý Edge AI:** Bo mạch ESP32-S3-CAM N16R8 thực hiện kiểm tra chất lượng ảnh, cắt vùng quan tâm (ROI bên lề phải), resize về kích thước đầu vào mô hình và chạy suy luận bằng mô hình nén INT8 (MobileNetV2-SSD hoặc bộ phân loại trên ROI).
3. **Khối cảnh báo gắn ghi-đông:** Màn hình OLED SH1106 I2C 1.3 inch hiển thị biểu tượng biển báo, kết hợp còi Buzzer 5V và đèn LED đỏ chớp khi phát hiện biển cấm hoặc biển nguy hiểm trong nhiều khung hình liên tiếp. Mục tiêu thời gian xử lý một khung hình dưới 150 ms.

## IV. Phân công 5 thành viên

Để kịp tiến độ thực hiện (Tuần 3 - Tuần 8) và báo cáo đồ án ở Tuần 9 (16/12/2026), công việc được phân chia theo 5 mảng phụ trách:

| STT | Thành viên | MSSV | Mảng phụ trách | Công việc cụ thể |
| :---: | :--- | :---: | :--- | :--- |
| 1 | Trần Hoàng Hôn | `26410046` | Nhóm trưởng và ngoại vi | Thiết kế kiến trúc mạch gắn ghi-đông, viết driver ngoại vi (OLED I2C, Buzzer, LED), theo dõi tiến độ, kiểm tra tích hợp và tổng hợp báo cáo |
| 2 | Nguyễn Duy Khang | `26410055` | Dữ liệu và tăng cường ảnh | Thu thập, chuẩn hóa nhãn 12 lớp biển báo Việt Nam; xây dựng script `Albumentations` mô phỏng mưa, mờ chuyển động, che khuất và thiếu sáng |
| 3 | Phạm Thành Trung | `26410141` | Huấn luyện và đánh giá mô hình | Huấn luyện và so sánh 3 kiến trúc YOLOv8n, YOLOv5u nano, MobileNetV2-SSD; đánh giá Precision, Recall, F1-Score và mAP@0.5 |
| 4 | Vũ Văn Duy | `26410031` | Phần cứng và đo đạc thực nghiệm | Lắp mạch và nạp mô hình INT8 lên ESP32-S3-CAM; làm hộp bảo vệ gắn ghi-đông; đo độ trễ (ms), FPS, RAM/Flash và dòng điện tiêu thụ (mA) |
| 5 | Hoàng Cao Sơn | `25730061` | Tối ưu hóa TinyML | Thực hiện cắt tỉa (Pruning) và lượng tử hóa PTQ INT8 bằng TFLite/ONNX; phân tích đánh đổi giữa độ chính xác, kích thước và tốc độ |

## V. Tài liệu môn học tham chiếu

- Kế hoạch học tập CE340 (HK1 2026 - 2027, Khoa KTMT - UIT)
- Slide Chương 0: Giới thiệu môn học CE340 (ThS. Phan Đình Duy)
- Mẫu Đề cương chi tiết CITD CE340
- Biên bản họp nhóm Tuần 2 về việc chọn đề tài
