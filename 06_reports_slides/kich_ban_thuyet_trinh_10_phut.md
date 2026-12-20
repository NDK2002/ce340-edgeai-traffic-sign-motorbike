# Kịch bản thuyết trình đồ án CE340 — 10 phút

**Nhóm 007 — ngày đối chiếu số liệu: 20/12/2026.** Thời gian dưới đây dành cho phần thuyết trình từ **Slide 1 đến Slide 15**, bao gồm chuyển người và chuyển slide (tổng **600 giây = 10:00**). Không bao gồm hỏi đáp hoặc video/demo riêng. **Slide 16–19** (10 lớp QCVN 41:2019 & phân công nhóm 20% mỗi thành viên, kiểm tra ngoài `jbfbz`, confusion matrix FP32/INT8 và phân rã kích thước file INT8 `0,99 MB`) là các slide phụ lục Q&A, chỉ mở khi cần trả lời câu hỏi; không đọc trong 10 phút.

Đây là thời lượng phân bổ, không phải kết quả bấm giờ thực tế. Nhóm cần diễn tập, canh nhịp và cắt bớt lời nếu vượt giờ. Không tự cộng thêm video 1–2 phút vào khung 10 phút.

| Slide | Nội dung chính | Người trình bày | Thời gian | Mốc kết thúc |
|---:|---|---|---:|---:|
| 1 | Giới thiệu | Trần Hoàng Hôn | 20 giây | 0:20 |
| 2 | Nội dung trình bày | Trần Hoàng Hôn | 15 giây | 0:35 |
| 3 | Bài toán và mục tiêu | Trần Hoàng Hôn | 45 giây | 1:20 |
| 4 | Nghiên cứu liên quan | Hoàng Cao Sơn | 35 giây | 1:55 |
| 5 | TinyML, PTQ INT8 và Pruning | Hoàng Cao Sơn | 45 giây | 2:40 |
| 6 | Kiến trúc tổng thể | Vũ Văn Duy | 40 giây | 3:20 |
| 7 | Thiết kế phần cứng | Vũ Văn Duy | 40 giây | 4:00 |
| 8 | Phần mềm 2 lõi và thời tiết | Vũ Văn Duy | 45 giây | 4:45 |
| 9 | Dữ liệu v3 và rò rỉ cảnh | Nguyễn Duy Khang | 55 giây | 5:40 |
| 10 | Kết quả mô hình AI (ROI & YOLO) | Phạm Thành Trung | 60 giây | 6:40 |
| 11 | Tối ưu TinyML và đo bo (`S8`) | Hoàng Cao Sơn và Vũ Văn Duy | 70 giây | 7:50 |
| 12 | Tối ưu bổ sung đo trên bo (16–19/12) | Hoàng Cao Sơn | 40 giây | 8:30 |
| 13 | Kết luận và hướng phát triển | Trần Hoàng Hôn | 60 giây | 9:30 |
| 14 | Tài liệu tham khảo | Trần Hoàng Hôn | 10 giây | 9:40 |
| 15 | Kết thúc (Hỏi & Đáp) | Trần Hoàng Hôn | 20 giây | 10:00 |
| 16 | Phụ lục 10 lớp QCVN & phân công (`20%`/TV) | Phụ lục Q&A | 0 giây | Khi cần |
| 17 | Phụ lục Q&A dữ liệu ngoài (`jbfbz`) | Phụ lục Q&A | 0 giây | Khi cần |
| 18 | Phụ lục Q&A confusion matrix FP32 vs INT8 | Phụ lục Q&A | 0 giây | Khi cần |
| 19 | Phụ lục Q&A phân rã kích thước INT8 (`0,99 MB`) | Phụ lục Q&A | 0 giây | Khi cần |

## Slide 1 — Giới thiệu (0:00–0:20 · Trần Hoàng Hôn · 20 giây)

Kính chào thầy Phan Đình Duy và các bạn. Nhóm 007 xin trình bày đồ án nhận diện biển báo giao thông Việt Nam cho xe máy, ứng dụng Edge AI và TinyML. Nhóm tập trung xây dựng dữ liệu, huấn luyện mô hình và kiểm thử thực tế trên ESP32-S3.

## Slide 2 — Nội dung (0:20–0:35 · Trần Hoàng Hôn · 15 giây)

Bài trình bày gồm bối cảnh và mục tiêu, cơ sở TinyML, thiết kế hệ thống, kết quả thực nghiệm trên mô hình và bo thật, cuối cùng là hạn chế và hướng phát triển.

## Slide 3 — Bài toán và mục tiêu (0:35–1:20 · Trần Hoàng Hôn · 45 giây)

Khi di chuyển bằng xe máy, người lái dễ bỏ sót biển báo do mưa, thiếu sáng hoặc vật che khuất. Nhóm hướng tới một thiết bị xử lý tại chỗ, chi phí thấp, không phụ thuộc kết nối mạng.

Đề cương ban đầu đặt mục tiêu 12 lớp biển. Do hai lớp chưa đủ dữ liệu đánh giá độc lập, phiên bản hiện tại xét 10 lớp biển và thêm một lớp nền cho mô hình phân loại. Các mục tiêu về tốc độ, độ chính xác và chi phí là chỉ tiêu thiết kế; không mặc định tất cả đã đạt. Sau đây Sơn sẽ trình bày cơ sở kỹ thuật.

## Slide 4 — Nghiên cứu liên quan (1:20–1:55 · Hoàng Cao Sơn · 35 giây)

Các nghiên cứu liên quan đạt kết quả tốt nhưng chạy trên FPGA, GPU hoặc Jetson, giá vài triệu đồng. Dòng cuối là kết quả bản demo của nhóm: mô hình 0,99 MB chạy trên ESP32-S3 giá khoảng 450 nghìn, đạt 3,3 khung mỗi giây, Top-1 77,74% trên crop test.

Lưu ý: bài toán của nhóm là phân loại vùng đã cắt sẵn, còn các bài kia phát hiện trên toàn ảnh, nên con số không so trực tiếp được; bảng này để thấy khoảng cách về phần cứng và chi phí.

## Slide 5 — TinyML và tối ưu mô hình (1:55–2:40 · Hoàng Cao Sơn · 45 giây)

Lượng tử hóa sau huấn luyện đổi số thực 32 bit thành số nguyên 8 bit theo công thức r = S nhân (q trừ Z). Trọng số dùng scale riêng cho từng kênh; kích hoạt dùng một scale cho mỗi tensor, đo bằng 150 ảnh hiệu chuẩn lấy từ tập train để tránh rò rỉ.

Kỳ vọng là trọng số nhỏ khoảng 4 lần và chạy nhanh hơn vì ESP-NN chỉ tăng tốc phép tính int8; đổi lại có sai số làm tròn nên phải đo lại độ chính xác.

Về cắt tỉa: cắt từng trọng số không giúp gì trên ESP-NN vì không có kernel cho ma trận thưa; cắt nguyên kênh mới có lợi nhưng phải thu hẹp kênh thật và huấn luyện lại. Xin chuyển sang Duy.

## Slide 6 — Kiến trúc tổng thể (2:40–3:20 · Vũ Văn Duy · 40 giây)

Nhóm thiết kế theo hai nhánh. Nhánh thứ nhất dùng YOLO trên GPU làm đối chứng cho bài toán phát hiện biển trong toàn ảnh. Nhánh thứ hai dùng bộ phân loại vùng quan tâm, gọi tắt là ROI, để triển khai trên ESP32-S3.

Hai kết quả này không tương đương: detector phải tìm và phân loại biển trong toàn ảnh, còn classifier nhận đầu vào là vùng đã chọn. Ở bản demo, vùng biển được kiểm soát trên bàn; nhóm chưa chứng minh thiết bị tự tìm biển đáng tin cậy ngoài đường.

## Slide 7 — Phần cứng (3:20–4:00 · Vũ Văn Duy · 40 giây)

Nguyên mẫu sử dụng bo ESP32-S3 có camera OV3660, màn hình OLED 1,3 inch, đèn LED, còi PWM và nút tắt âm. Camera cung cấp hình ảnh; màn hình và còi thông báo kết quả.

Khi thiết kế, nhóm chú ý né chân PSRAM, gắn tụ 470 µF lọc nguồn ổn định và dùng transistor S8050 điều khiển còi. Phương án gắn trên ghi-đông là thiết kế dự kiến, chưa phải bằng chứng thiết bị đã được kiểm thử khi xe lưu thông.

## Slide 8 — Phần mềm và thời tiết (4:00–4:45 · Vũ Văn Duy · 45 giây)

Ở nhánh nhúng, Core 1 nhận ảnh và chạy suy luận; Core 0 xử lý giao diện cảnh báo qua hàng đợi FreeRTOS. Chính sách cảnh báo yêu cầu trùng lớp ít nhất 3 khung liên tiếp để hạn chế báo nhầm nhất thời, kèm kiểm tra chất lượng khung hình khi camera bị che hoặc tối.

Để khảo sát độ bền mô hình, nhóm tạo bốn điều kiện mô phỏng bằng Albumentations: mưa, mờ rung, che khuất và ban đêm. Đây là dữ liệu tổng hợp, không thay thế kiểm thử thực địa.

## Slide 9 — Dữ liệu và rò rỉ cảnh (4:45–5:40 · Nguyễn Duy Khang · 55 giây)

Dataset v3 gồm 3.275 ảnh và 4.177 biển từ hai nguồn ảnh Việt Nam, chốt 10 lớp biển; dữ liệu ROI có 11 lớp gồm 10 biển và một lớp nền.

Một phát hiện quan trọng là không trùng ảnh từng pixel chưa đủ bảo đảm cảnh độc lập. Sau khi rà 107 nhóm cảnh bằng SIFT/FLANN, nhóm phát hiện rò rỉ giữa các tập và lập thêm tập sạch: chỉ giữ 32% ảnh val và 46% ảnh test; một số lớp rất ít cảnh độc lập.

Vì vậy điểm trên tập đầy đủ có thể lạc quan, còn tập sạch giúp đánh giá bổ sung nhưng chưa đại diện đủ mọi lớp. Xin chuyển sang Trung.

## Slide 10 — Kết quả mô hình AI (5:40–6:40 · Phạm Thành Trung · 60 giây)

Bản demo dùng MobileNetV2 phân loại vùng ảnh cho trước, không tự tìm biển toàn cảnh. Trên test crop đầy đủ 602 mẫu, FP32 đạt Top-1 81,89%, Macro-F1 77,37%; sau INT8 là 77,74% và 72,56%. Trên test sạch 235 crop gồm 7 lớp, Top-1 FP32 còn 71,06%, INT8 là 68,09%.

YOLO VR-TSD là đối chứng toàn ảnh trên máy tính: test 327 ảnh đạt mAP@0.5 73,69% và mAP@0.5:0.95 52,03%, chưa chạy trên bo; nguồn pretrain ngoài chưa kiểm tra giao nhau với dữ liệu nhóm. Không so mAP detector với Top-1 classifier. Tiếp theo là phần nén và đo trên bo.

*(Ghi chú Q&A — Macro-P / Macro-R ROI 11 lớp: Val FP32 `88,14% / 87,26%` → INT8 `85,37% / 83,74%`; Test FP32 `84,44% / 77,05%` → INT8 `81,56% / 72,47%`; Test sạch 7 lớp FP32 `92,41% / 64,01%` → INT8 `77,08% / 61,10%`.)*

## Slide 11 — TinyML và đo bo `S8` (6:40–7:50 · Hoàng Cao Sơn và Vũ Văn Duy · 70 giây)

**Sơn:** Bảng bên trái so sánh cùng mô hình S8 trước và sau lượng tử. File giảm từ 2,75 xuống 0,99 MB; riêng trọng số nhỏ 3,85 lần, phần còn lại là tham số lượng tử theo từng kênh. Top-1 giảm 1,96 điểm trên val, đạt chỉ tiêu 3 điểm, nhưng giảm 4,15 điểm trên test, chủ yếu do biển đi chậm W.245 bị đoán thành nền; hướng sửa là QAT. Về cắt tỉa: che 20 đến 40% kênh trên SSD không huấn luyện lại làm mô hình sụp, nên pruning chưa thành công và không dùng.

**Duy:** Đo cùng lượt trên ESP32-S3 cho thấy INT8 chạy 283,7 ms, nhanh hơn FP32 16,7 lần và giảm Tensor Arena từ 1.106 xuống 359,7 KB trên PSRAM. Cả pipeline benchmark B đạt 301,7 ms, tương đương 3,3 FPS, chưa đạt mục tiêu dưới 150 ms và ít nhất 5 FPS. Chạy liên tục 30 phút ghi 0 lỗi và 0 reset, nhưng thiếu 2 mốc log Serial và chưa đo dòng điện mA. Tiếp theo Sơn sẽ trình bày hai tối ưu bổ sung trên bo.

## Slide 12 — Tối ưu bổ sung đo trên bo (7:50–8:30 · Hoàng Cao Sơn · 40 giây)

Để cải thiện tốc độ trên bo, nhóm thử tiếp hai hướng tối ưu bổ sung từ ngày 18 đến 19 tháng 12. Thứ nhất, nâng cấp thư viện ESP-NN từ bản 1.5.0 lên 1.6.0 mà giữ nguyên mô hình S8: đầu ra khớp từng bit trên 13/13 khung hình, thời gian xử lý giảm từ 295,4 xuống 172,2 ms, đạt 5,6 FPS và soak 15 phút không lỗi.

Thứ hai, áp dụng chưng cất tri thức sang mô hình trò 64×64: tốc độ đạt 40,2 ms, tương đương 19,9 FPS, nằm gọn trong 182 KB SRAM nội, đạt 88,5% trên test sạch và 10/13 biển dừng hình. Tuy nhiên, trên playlist demo 3 vòng mô hình trò chỉ đạt 24/27 do sót biển đi chậm và báo nhầm biển 80, nên nhóm vẫn giữ S8 ổn định 27/27 cho bản demo chính. Xin chuyển sang Hôn tổng kết.

## Slide 13 — Kết luận và hướng phát triển (8:30–9:30 · Trần Hoàng Hôn · 60 giây)

Nhóm đã hoàn thiện chuỗi công việc từ dữ liệu, huấn luyện AI, nén TinyML đến kiểm thử trên bo thật. Bên cạnh bản demo S8 chạy ổn định 30 phút và đạt 27/27 trên playlist, các tối ưu bổ sung đã đưa tốc độ lên 5,6 FPS với ESP-NN 1.6.0 và 19,9 FPS, vừa 182 KB SRAM với mô hình trò 64×64.

Kết quả quan trọng không kém là phát hiện rò rỉ cảnh và nhìn rõ giới hạn: hệ thống hiện mới phân loại vùng ROI kiểm soát, clip tốc độ thật 1× còn 0/13 và chưa đo dòng mA. Giai đoạn tiếp theo nhóm sẽ dựng Dataset v4 gom cụm cảnh trước khi chia, bổ sung hai lớp còn thiếu, hoàn thiện kiểm thử mô hình 64×64 kèm bộ tìm vùng HSV/MSER và QAT. Nhóm không xem nguyên mẫu này là thiết bị hỗ trợ lái sẵn sàng dùng ngoài giao thông.

## Slide 14 — Tài liệu tham khảo (9:30–9:40 · Trần Hoàng Hôn · 10 giây)

Tài liệu tham khảo theo chuẩn IEEE, đánh số theo thứ tự trích dẫn trong quyển: bốn nghiên cứu nhận diện biển báo, YOLO và MobileNetV2, ESP-NN, ESP32-S3, TFLite Micro và quy chuẩn QCVN 41:2019.

## Slide 15 — Kết thúc / Hỏi & Đáp (9:40–10:00 · Trần Hoàng Hôn · 20 giây)

Nhóm 007 xin cảm ơn thầy Phan Đình Duy và các bạn đã lắng nghe. Phần trình bày đến đây kết thúc; nhóm xin sẵn sàng demo bo thật và tiếp nhận câu hỏi. Slide 16 đến 19 là các phụ lục về danh sách lớp, phân công, dữ liệu ngoài và phân tích chi tiết INT8, sẽ mở khi cần.

## Slide 16–19 — Phụ lục Q&A, không trình bày trong 10 phút

- **Slide 16:** Danh sách 10 lớp QCVN 41:2019 và bảng phân công Nhóm 007 (tỷ lệ đóng góp chia đều `20%` mỗi thành viên, khớp Bảng 1.2 Mục 1.5 của Báo cáo).
- **Slide 17:** Kết quả kiểm tra ROI INT8 đóng băng (`S8`) trên tập ngoài `jbfbz` (`278` ảnh sạch / `352` crop, `3/10` lớp: `82,3%` trên biển, báo nhầm `10,5%` nền chủ yếu `P.124b` `22/29`) để trả lời câu hỏi về khái quát hóa ngoài nguồn.
- **Slide 18:** Confusion matrix FP32 vs Full INT8 trên `602` crop test (`roi_int8_evidence.py`) giải thích phần suy giảm tập trung ở `W.245` (`44/51 → 26/51`) và lỗi `50 → 40` có sẵn từ FP32 (`31/43`).
- **Slide 19:** Phân rã kích thước file INT8 `1.038.768 B` (`0,99 MB`): trọng số int8 + bias int32 nhỏ `3,85×` so với FP32, phần tăng thêm chủ yếu là tham số lượng tử per-channel (`218 KB` cho `18.632` kênh).

## Nguồn đối chiếu

- [Báo cáo đồ án](./B%C3%A1o%20c%C3%A1o%20%C4%90%E1%BB%93%20%C3%A1n%20CE340%20Nh%C3%B3m%20007.docx), [bộ slide (19 trang)](./Slide%20B%C3%A1o%20c%C3%A1o%20%C4%90%E1%BB%93%20%C3%A1n%20CE340%20Nh%C3%B3m%20007.pptx) và [bảng truy vết số liệu](./bang_truy_vet_so_lieu.md).
- [Đánh giá ROI trên tập sạch](./issue25_roi_clean_split_check.md): chỉ số phân loại và giới hạn số lớp.
- [Biên bản đo ROI ngày 12/12](../05_firmware_esp32s3/mock_inference_test/results/d8_2026-12-12_roi11.md) và [đo cùng lượt FP32 vs INT8 18/12](../05_firmware_esp32s3/mock_inference_test/results/fp32_vs_int8_2026-12-18/README.md).
- [Tối ưu bổ sung ESP-NN 1.6.0 (18/12)](../05_firmware_esp32s3/traffic_sign_alert/results/espnn160_check_2026-12-18/README.md) và [Mô hình trò chưng cất tri thức 64×64 (19/12)](../05_firmware_esp32s3/traffic_sign_alert/results/mnv2_a035_kd_int8_64_board_2026-12-19/README.md).
- [Ghi chú vấn đáp dữ liệu](./ghi_chu_van_dap_du_lieu.md) và [kết quả kiểm tra ngoài jbfbz](../03_models_benchmark/comparison/external_jbfbz/README.md): nguồn Q&A cho Slide 9 và Slide 17.
- [Kịch bản demo và câu hỏi bảo vệ](./kich_ban_demo_va_thuyet_trinh.md): tài liệu hỗ trợ ngoài khung thuyết trình 10 phút.
