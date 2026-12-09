# Fine-tune YOLOv8n VR-TSD và so sánh hướng triển khai

Trạng thái: `complete`. Dataset v3 chính thức: 10 lớp, 2293/655/327 ảnh train/val/test.

Checkpoint bàn giao: epoch **17**, `runs\vr_tsd_v3_finetune_640\train\weights\best_map50.pt`. Đã tắt dừng sớm và chạy đủ 20 epoch.

## Benchmark trước/sau cùng quy trình

Cùng kích thước ảnh, rect=False, NMS IoU=0,7, score floor=0,001, batch=1; AP nội suy 101 điểm theo metric chung của repo. P/R/F1 là macro trên lớp có nhãn. Confidence chọn bằng Macro-F1 trên val rồi đóng băng khi chạy test. Checkpoint bàn giao chọn theo validation mAP@0.5 cao nhất trong toàn bộ 20 epoch; nếu bằng điểm, ưu tiên mAP50–95 rồi epoch sớm hơn. best.pt mặc định của Ultralytics vẫn giữ riêng theo mAP50–95, không dùng test để chọn.

| Model | Split | mAP50 toàn 10 lớp | mAP50 9 lớp chung | P | R | F1 | Conf |
|---|---|---:|---:|---:|---:|---:|---:|
| vr_tsd_original | val | 57.73% | 64.15% | 63.03% | 57.98% | 57.24% | 0.309 |
| vr_tsd_original | test | 53.39% | 59.32% | 73.08% | 43.87% | 48.07% | 0.309 |
| vr_tsd_finetuned_v3 | val | 71.13% | 69.73% | 75.18% | 65.29% | 67.87% | 0.531 |
| vr_tsd_finetuned_v3 | test | 73.69% | 72.88% | 85.23% | 59.60% | 68.19% | 0.531 |
| existing_yolov8n_320ft | val | 50.61% | 48.86% | 65.54% | 45.86% | 50.15% | 0.448 |
| existing_yolov8n_320ft | test | 40.86% | 36.46% | 45.80% | 35.58% | 38.31% | 0.448 |
| existing_yolov5u_320ft | val | 58.43% | 55.49% | 70.75% | 53.82% | 58.48% | 0.506 |
| existing_yolov5u_320ft | test | 44.84% | 41.26% | 53.52% | 34.64% | 38.40% | 0.506 |

Bản gốc không có lớp cấm xe mô tô: AP lớp này tính bằng 0 khi đánh giá đủ 10 lớp. Chưa xác minh trùng lặp dữ liệu pretrain bên ngoài; không gọi đây là benchmark độc lập. Test đã được nhóm quan sát trước đây, không dùng để chọn model/ngưỡng.

## So sánh các hướng

| Hướng | Tự tìm vị trí biển | Nhận diện | Bằng chứng và giới hạn |
|---|---|---|---|
| YOLOv8n VR-TSD → fine-tune | Có, bbox toàn ảnh | Trực tiếp, không bắt buộc ROI | Benchmark v3 ở trên; chưa đo tương thích/RAM/FPS ESP32-S3 |
| YOLOv5u-nano 320ft cũ | Có | Trực tiếp | Test mAP50 34,90% trên Dataset v2 12 lớp; khác dữ liệu/quy trình nên không xếp hạng trực tiếp với bảng v3 |
| ESPDet-Pico → ROI | Detector tìm bbox rồi crop | ROI phân loại crop | Detector cũ test AP50 18,71%, recall 31,21% trên dữ liệu cũ; chưa benchmark toàn pipeline hoặc chạy bo; điểm ROI không đại diện pipeline này |
| ROI MobileNetV2 α=0,5 128 v2 | Không, cần crop vùng kiểm soát | 10 biển + nền | Test Top-1 81,89%, Macro-F1 77,37% trên 602 crop; chưa đo bo/INT8 |
| Proposal màu → ROI | Thử nghiệm | ROI phân loại crop | Proposal recall IoU≥0,5 chỉ 6,69% trên validation cũ; chưa đạt cho tự định vị |
| SSD035 INT8 | Có bbox về mặt kiến trúc | Trực tiếp | Bo thật khoảng 1,3 FPS, arena 657 KB PSRAM; soak30m ổn định, chưa đạt ≥5 FPS |

Không so trực tiếp Top-1 crop với mAP detector. Nén INT8/fine-tune không tự bảo đảm tốc độ trên ESP32-S3. Giữ nhánh bàn giao ROI cho Sơn/Duy; chỉ đổi luồng demo khi có kiểm chứng detector và toàn pipeline trên bo.

Weights/dataset/ZIP lưu local/Drive, không commit Git.
