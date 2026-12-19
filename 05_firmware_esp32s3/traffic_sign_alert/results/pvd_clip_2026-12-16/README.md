# Clip demo Phạm Văn Đồng và ground truth – 16/12/2026

**Nguồn**

- Video: "Sài Gòn Sáng Mưa: Từ Cửa Ngõ Miền Tây Đến Đại Lộ Phạm Văn Đồng | 4K POV" (kênh Ride Sài Gòn, `qXJoRxYHg5Q`, 22:25). Nhóm chọn video này ở commit `b31c031`.
- Cách lấy: quay màn hình khi phát trên YouTube ở 720p, tốc độ 1x, không tải file gốc. Phát ở 2160p/1080p thì mạng không kịp tải.
- Bản quay gồm 2 phần ghép nối:
  - `rec_pvd_1x.mov`: 265 s, video 0:00–4:25.
  - `rec_pvd_1x_part2.mp4`: 1110 s, video từ 4:15 tới hết.
- Vùng cắt `1612x860`: bỏ viền đen và 44 px đầu khung (chỗ có nhãn "Claude is working here" của extension). Biển to nhất thường sát mép trên nên có thể bị cắt một phần.
- Video nằm ở `~/ce340-data/pvd/` trên máy Duy, không đưa lên Git. Đối chiếu bằng `SHA256SUMS.txt`.

**Cách dựng GT**

1. `tools/scan_signs.py`: YOLOv8n VR-TSD 10 lớp (`best.pt` của Trung, 09/12), 5 khung/giây, imgsz 1280, conf 0,25. Gom phát hiện liền nhau thành sự kiện.
2. `tools/review_sheet.py 0.5 30`: lọc sự kiện có score ≥ 0,5 và biển rộng ≥ 30 px, được 90 ứng viên (`candidates.csv`, `review_sheet.jpg`).
3. Duyệt bằng mắt, giữ 30 biển chắc chắn (`picks.csv`).
   - Đã bỏ: box nhầm vào tay lái, gương, mặt đường. Biển xanh mũi tên chéo (R.302) mà YOLO gọi là vòng xuyến. Biển che khuất một phần.
   - Các biển chưa phân biệt được giữa cấm rẽ trái và cấm quay đầu (C1, C6, C11, C12, C77) chưa đưa vào GT.
   - YOLO đọc nhầm 50 thành 40/60 ở C17, C21, C26, C27, C34. GT dùng nhãn theo mắt người.
4. `tools/compile_demo.py`: mỗi biển lấy đoạn từ 6 s trước đến 2 s sau lúc biển to nhất. Đầu mỗi đoạn giữ khung đứng yên 3 s. Sắp xếp để 2 biển cùng lớp cách nhau ≥ 11 s, tránh cooldown 10 s của firmware. Biển cùng lớp cách < 10 s trong cùng một đoạn bị bỏ khỏi GT chấm điểm (`gt_full_cooldown_skipped.csv`).

**Hai bản clip**

| Bản | Nội dung | Thời lượng | Mốc GT |
| :--- | :--- | ---: | ---: |
| `demo_right` | Chỉ biển nằm nửa phải khung (cx > 0,6), khớp ROI góc trên-phải, kèm 2 đoạn nền | 2:32 | 13 |
| `demo_full` | Cả 30 biển, kèm 2 đoạn nền | 3:42 | 27 (3 bị cooldown) |

- 15/30 biển nằm nửa trái (P.102 và biển 60 cho xe tải ở dải đường bên kia). ROI cố định góc trên-phải không thấy các biển này, đúng giới hạn "không tự định vị" đã ghi trong báo cáo.
- Biển to nhất trong clip chỉ rộng 31–98 px trên khung 1612 px (2–6%). Cần `--zoom` ở HUD hoặc đặt camera gần màn hình để biển chiếm đủ phần lớn trong ô ROI.
