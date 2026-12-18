# Kịch bản thuyết trình đồ án CE340 — 10 phút

**Nhóm 007 — ngày đối chiếu số liệu: 18/12/2026.** Thời gian dưới đây dành cho phần thuyết trình từ slide 1 đến slide 14, bao gồm chuyển người và chuyển slide. Không bao gồm hỏi đáp hoặc video/demo riêng. **Slide 15–18** (10 lớp QCVN 41:2019 & phân công nhóm, kiểm tra ngoài `jbfbz`, confusion matrix FP32/INT8 và phân rã kích thước file INT8 `0,99 MB`) là các slide phụ lục Q&A, chỉ mở khi cần trả lời câu hỏi; không đọc trong 10 phút.

Đây là thời lượng phân bổ, không phải kết quả bấm giờ thực tế. Nhóm cần diễn tập, canh nhịp và cắt bớt lời nếu vượt giờ. Không tự cộng thêm video 1–2 phút vào khung 10 phút.

| Slide | Người trình bày | Thời gian | Mốc kết thúc |
|---|---|---:|---:|
| 1 | Trần Hoàng Hôn | 20 giây | 0:20 |
| 2 | Trần Hoàng Hôn | 15 giây | 0:35 |
| 3 | Trần Hoàng Hôn | 50 giây | 1:25 |
| 4 | Hoàng Cao Sơn | 35 giây | 2:00 |
| 5 | Hoàng Cao Sơn | 45 giây | 2:45 |
| 6 | Vũ Văn Duy | 45 giây | 3:30 |
| 7 | Vũ Văn Duy | 40 giây | 4:10 |
| 8 | Vũ Văn Duy | 50 giây | 5:00 |
| 9 | Nguyễn Duy Khang | 65 giây | 6:05 |
| 10 | Phạm Thành Trung | 65 giây | 7:10 |
| 11 | Hoàng Cao Sơn và Vũ Văn Duy | 70 giây | 8:20 |
| 12 | Trần Hoàng Hôn | 70 giây | 9:30 |
| 13 | Trần Hoàng Hôn | 10 giây | 9:40 |
| 14 | Trần Hoàng Hôn | 20 giây | 10:00 |
| 15 | Phụ lục 10 lớp & phân công | 0 giây | Khi cần |
| 16 | Phụ lục Q&A dữ liệu ngoài (`jbfbz`) | 0 giây | Khi cần |
| 17 | Phụ lục Q&A confusion matrix FP32 vs INT8 | 0 giây | Khi cần |
| 18 | Phụ lục Q&A phân rã kích thước INT8 (`0,99 MB`) | 0 giây | Khi cần |

## Slide 1 — Giới thiệu (0:00–0:20)

Kính chào thầy Phan Đình Duy và các bạn. Nhóm 007 xin trình bày đồ án nhận diện biển báo giao thông Việt Nam cho xe máy, ứng dụng Edge AI và TinyML. Nhóm tập trung xây dựng dữ liệu, huấn luyện mô hình và kiểm thử trên ESP32-S3.

## Slide 2 — Nội dung (0:20–0:35)

Bài trình bày gồm bối cảnh và mục tiêu, cơ sở TinyML, thiết kế hệ thống, kết quả thực nghiệm, cuối cùng là hạn chế và hướng phát triển.

## Slide 3 — Bài toán và mục tiêu (0:35–1:25)

Khi di chuyển bằng xe máy, người lái có thể bỏ sót biển báo do mưa, thiếu sáng hoặc vật che khuất. Nhóm hướng tới một thiết bị xử lý tại chỗ, chi phí thấp, không phụ thuộc kết nối mạng.

Đề cương ban đầu đặt mục tiêu 12 lớp biển. Tuy nhiên, do hai lớp chưa đủ dữ liệu đánh giá độc lập, phiên bản hiện tại chỉ xét 10 lớp biển và thêm một lớp nền cho mô hình phân loại. Các mục tiêu về tốc độ, độ chính xác và chi phí là chỉ tiêu thiết kế; không mặc định tất cả đã đạt. Sau đây Sơn sẽ trình bày cơ sở kỹ thuật.

## Slide 4 — Nghiên cứu liên quan (1:25–2:00)

Các nghiên cứu liên quan cho thấy mô hình nhận diện biển báo có thể đạt kết quả tốt trên những nền tảng như GPU, Jetson hoặc FPGA. Tuy nhiên, các kết quả đó không thể chuyển trực tiếp thành hiệu năng trên một vi điều khiển có bộ nhớ hạn chế.

Dòng cuối là kết quả của nhóm: mô hình 0,99 MB chạy trên ESP32-S3 giá khoảng 450 nghìn, đạt 3,3 khung mỗi giây, Top-1 77,74% trên crop test. Bài toán của nhóm là phân loại vùng đã cắt sẵn, còn các bài kia phát hiện trên toàn ảnh, nên con số không so trực tiếp được; bảng này để thấy khoảng cách về phần cứng và chi phí.

## Slide 5 — TinyML và tối ưu mô hình (2:00–2:45)

Lượng tử hóa sau huấn luyện đổi số thực 32 bit thành số nguyên 8 bit theo công thức r = S nhân (q trừ Z). Trọng số dùng scale riêng cho từng kênh; kích hoạt dùng một scale cho mỗi tensor, đo bằng 150 ảnh hiệu chuẩn lấy từ tập train. Kỳ vọng là trọng số nhỏ khoảng 4 lần và chạy nhanh hơn vì ESP-NN chỉ tăng tốc phép tính int8; đổi lại có sai số làm tròn nên phải đo lại độ chính xác.

Về cắt tỉa: cắt từng trọng số không giúp gì trên ESP-NN vì không có kernel cho ma trận thưa; cắt nguyên kênh mới có lợi, nhưng phải thu hẹp kênh thật và huấn luyện lại. Kết quả nhóm thử ở phần 4.3. Xin chuyển sang Duy.

## Slide 6 — Kiến trúc tổng thể (2:45–3:30)

Nhóm thiết kế theo hai nhánh. Nhánh thứ nhất dùng YOLO trên GPU làm đối chứng cho bài toán phát hiện biển trong ảnh. Nhánh thứ hai dùng bộ phân loại vùng quan tâm, gọi tắt là ROI, để thử triển khai trên ESP32-S3.

Hai kết quả này không tương đương: detector phải tìm và phân loại biển trong toàn ảnh, còn classifier nhận đầu vào là vùng đã được chọn. Ở bản demo, vùng biển được kiểm soát trên bàn; nhóm chưa chứng minh thiết bị tự tìm biển đáng tin cậy ngoài đường.

## Slide 7 — Phần cứng (3:30–4:10)

Nguyên mẫu sử dụng bo ESP32-S3 có camera, màn hình OLED, đèn, còi và nút tắt âm. Camera cung cấp hình ảnh; màn hình và còi dùng để thông báo kết quả.

Khi thiết kế, nhóm chú ý tránh xung đột chân với PSRAM, cấp nguồn ổn định và sử dụng transistor điều khiển còi. Phương án gắn trên ghi-đông là thiết kế dự kiến, chưa phải bằng chứng thiết bị đã được kiểm thử khi xe lưu thông.

## Slide 8 — Phần mềm và thời tiết (4:10–5:00)

Ở nhánh nhúng, một tác vụ nhận ảnh và chạy suy luận; tác vụ còn lại xử lý giao diện cảnh báo thông qua hàng đợi. Chính sách cảnh báo yêu cầu kết quả lặp lại qua nhiều khung hình, nhằm hạn chế báo nhầm nhất thời. Hệ thống cũng có kiểm tra chất lượng khung hình khi camera bị che hoặc thiếu sáng.

Để khảo sát độ bền mô hình, nhóm tạo bốn điều kiện mô phỏng: mưa, mờ do chuyển động, che khuất và ban đêm. Đây là dữ liệu biến đổi tổng hợp, không thay thế kiểm thử thực địa.

## Slide 9 — Dữ liệu và rò rỉ cảnh (5:00–6:05)

Bộ dữ liệu phiên bản ba gồm 3.275 ảnh và 4.177 biển, từ hai nguồn ảnh Việt Nam. Nhóm chia tập huấn luyện, kiểm định và kiểm thử; dữ liệu ROI có 11 lớp gồm 10 lớp biển và một lớp nền.

Một phát hiện quan trọng là không trùng ảnh từng pixel chưa đủ để bảo đảm các cảnh độc lập. Sau khi rà soát các nhóm cảnh, nhóm phát hiện rò rỉ giữa các tập và tạo thêm tập sạch để phân tích. Tập này chỉ giữ khoảng 32% ảnh validation và 46% ảnh test; nhiều lớp có rất ít cảnh độc lập.

Do đó, điểm trên tập đầy đủ có thể lạc quan, còn tập sạch giúp đánh giá bổ sung nhưng chưa đủ đại diện cho tất cả các lớp. Xin chuyển sang Trung.

## Slide 10 — Kết quả mô hình AI (6:05–7:10)

Bản demo dùng MobileNetV2 phân loại vùng ảnh cho trước, không tự tìm biển toàn cảnh. Trên test crop đầy đủ, FP32 đạt Top-1 81,89%, Macro-F1 77,37%; sau INT8 là 77,74% và 72,56%. Trên test sạch 235 crop, chỉ có bảy lớp, Top-1 FP32 còn 71,06%, INT8 là 68,09%. Nhóm chủ động phát hiện cảnh gần trùng giữa các split và báo cáo lại, nhưng tập sạch thiếu lớp nên chưa đại diện toàn bộ bài toán. YOLO VR-TSD là đối chứng toàn ảnh trên máy tính: mAP@0.5 test 73,69%, chưa chạy trên bo. Nguồn pretrain ngoài chưa kiểm tra giao nhau với dữ liệu nhóm. Không so mAP detector với Top-1 classifier. Tiếp theo là phần nén và đo trên thiết bị.

## Slide 11 — TinyML và đo bo (7:10–8:20)

**Sơn:** Bảng bên trái so sánh cùng một mô hình trước và sau lượng tử. File giảm từ 2,75 xuống 0,99 MB; riêng phần trọng số nhỏ 3,85 lần, phần còn lại là tham số lượng tử theo từng kênh. Top-1 giảm 1,96 điểm trên val, đạt chỉ tiêu 3 điểm, nhưng giảm 4,15 điểm trên test, chưa đạt; phần mất chủ yếu là biển đi chậm bị đoán thành nền, hướng sửa là QAT. Về cắt tỉa: che 20 đến 40% kênh trên SSD mà không huấn luyện lại thì mô hình sụp, nên cắt tỉa chưa thành công và không dùng trong bản cuối.

**Duy:** Với phép đo ngày 12 tháng 12, bản ROI INT8 chạy trên ESP32-S3 đạt khoảng 301,7 mili giây, tương đương 3,3 khung mỗi giây trong cấu hình benchmark B. Số này chưa đạt mục tiêu dưới 150 mili giây và ít nhất 5 khung mỗi giây. Bộ đo ghi thời gian lấy khung gần bằng không; vì vậy không dùng con số này để khẳng định độ trễ từ lúc phơi sáng đến cảnh báo.

Lượt chạy liên tục 30 phút ghi không lỗi và không reset, nhưng thiếu hai mốc log so với yêu cầu; dòng điện chưa được đo. Đây là các giới hạn cần tiếp tục xác minh.

## Slide 12 — Kết luận và hướng phát triển (8:20–9:30)

Nhóm đã xây dựng chuỗi công việc từ dữ liệu, thử nghiệm mô hình, lượng tử hóa đến kiểm thử trên bo. Kết quả quan trọng không chỉ là các chỉ số, mà còn là việc phát hiện rò rỉ cảnh và nhận biết giới hạn của phép thử.

Nguyên mẫu hiện chỉ phân loại vùng quan tâm có kiểm soát, chưa chứng minh tự định vị biển ngoài đường, chưa đạt chỉ tiêu tốc độ và chưa có số đo dòng điện. Trong giai đoạn tiếp theo, nhóm đề xuất gom cảnh trước khi chia tập, bổ sung hai lớp còn thiếu, cải thiện bộ tìm vùng và huấn luyện mô hình nhỏ hơn; sau đó phải đo lại cả độ chính xác lẫn tốc độ trên thiết bị.

Nhóm không xem nguyên mẫu này là thiết bị hỗ trợ lái đã sẵn sàng sử dụng ngoài giao thông.

## Slide 13 — Tài liệu tham khảo (9:30–9:40)

Tài liệu tham khảo theo chuẩn IEEE, đánh số theo thứ tự trích dẫn trong quyển: bốn nghiên cứu nhận diện biển báo, YOLO và MobileNetV2, thư viện ESP-NN và datasheet ESP32-S3, TensorFlow Lite Micro, và quy chuẩn biển báo QCVN 41:2019.

## Slide 14 — Kết thúc (9:40–10:00)

Nhóm xin cảm ơn thầy và các bạn đã theo dõi. Phần trình bày đến đây kết thúc; nhóm xin tiếp nhận câu hỏi. Slide 15–18 là các phụ lục về danh sách lớp, phân công, dữ liệu ngoài và phân tích chi tiết INT8, sẽ mở khi cần.

## Slide 15–18 — Phụ lục Q&A, không trình bày trong 10 phút

- **Slide 15:** Dùng danh sách 10 lớp QCVN 41:2019 và bảng phân công để trả lời câu hỏi.
- **Slide 16:** Dùng kết quả kiểm tra ROI INT8 đóng băng trên tập ngoài `jbfbz` (`278` ảnh sạch / `352` crop, 3/10 lớp) để trả lời câu hỏi về khái quát hóa ngoài nguồn và rủi ro `P.124b` / chữ số tốc độ. Không mở tự động sau slide hỏi đáp nếu không cần.
- **Slide 17:** Confusion matrix FP32 vs Full INT8 trên `602` crop test (`roi_int8_evidence.py`) để giải thích phần suy giảm tập trung ở `W.245` (`44/51 → 26/51`) và lỗi `50 → 40` có sẵn từ FP32.
- **Slide 18:** Phân rã kích thước file INT8 `1.038.768 B` (`0,99 MB`): trọng số int8 + bias int32 nhỏ `3,85×` so với FP32, phần tăng thêm chủ yếu là tham số lượng tử per-channel (`218 KB`).

## Nguồn đối chiếu

- [Báo cáo đồ án](./Báo%20cáo%20Đồ%20án%20CE340%20Nhóm%20007.docx) và [bộ slide](./Slide%20Báo%20cáo%20Đồ%20án%20CE340%20Nhóm%20007.pptx).
- [Đánh giá ROI trên tập sạch](./issue25_roi_clean_split_check.md): chỉ số phân loại và giới hạn số lớp.
- [Biên bản đo ROI ngày 12/12](../05_firmware_esp32s3/mock_inference_test/results/d8_2026-12-12_roi11.md) và [bảng chấm điều kiện đo](../05_firmware_esp32s3/mock_inference_test/results/d8_roi11_gate.md): tốc độ, soak và các mục chưa đạt/chưa đo.
- [Ghi chú vấn đáp dữ liệu](./ghi_chu_van_dap_du_lieu.md) và [kết quả kiểm tra ngoài jbfbz](../03_models_benchmark/comparison/external_jbfbz/README.md): nguồn Q&A cho Slide 9 và Slide 16.
- [Kịch bản demo và câu hỏi bảo vệ](./kich_ban_demo_va_thuyet_trinh.md): tài liệu hỗ trợ ngoài khung thuyết trình 10 phút.
