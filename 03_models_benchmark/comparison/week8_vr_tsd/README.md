# T9 — ROI 11 lớp và YOLOv8n VR-TSD fine-tune

> **Issue #25 B, cập nhật 11/12:** các số tập đầy đủ bên dưới có rò rỉ cảnh với train. Đã chấm lại giữ checkpoint/ngưỡng và bổ sung 4 weather v3 tại [báo cáo tập sạch](../issue25_clean_weather/README.md). YOLO clean test mAP50 **83,07%** chỉ trên 6 lớp có mẫu; full trên cùng 6 lớp là **90,13%**. Không dùng 83,07% để kết luận đạt mục tiêu đủ 10 lớp.

Nhóm đã bỏ R.301a/W.209 và chốt 10 loại biển. ROI v2 có 11 đầu ra (thêm nền), thay bản 13 đầu ra trước đây. YOLO nhận toàn ảnh, tìm bbox và phân loại trực tiếp; ROI chỉ phân loại vùng đã cắt.

## Kết quả đã kiểm chứng

| Detector, cùng quy trình đánh giá tại 640×640 | Val mAP50 | Test mAP50 |
|---|---:|---:|
| VR-TSD gốc, 9 lớp hỗ trợ, lớp cấm xe mô tô tính AP=0 | 57,73% | 53,39% |
| **VR-TSD fine-tune v3, 10 lớp** | **71,13%** | **73,69%** |
| YOLOv8n 320ft cũ, ánh xạ lại và đánh giá tại 640 | 50,61% | 40,86% |
| YOLOv5u nano 320ft cũ, ánh xạ lại và đánh giá tại 640 | 58,43% | 44,84% |

Fine-tune đủ 20 epoch, tắt early stopping. Chọn **epoch 17** theo validation mAP50 cao nhất trong log Ultralytics (**73,489%**), không chọn theo test. Benchmark chung của repo đánh giá lại checkpoint này: test macro Precision **85,23%**, Recall **59,60%**, F1 **68,19%**, mAP50–95 **52,03%**. Confidence **0,531** chọn trên val rồi đóng băng trên test. Lớp cấm xe mô tô mới học đạt test AP50 **81,07%** (54 biển).

Điểm val trong log train khác benchmark chung do bộ tính AP, matching và xử lý dự đoán khác nhau. Bảng trên dùng cùng một pipeline `detection_metrics.py`, NMS IoU=0,7, score floor=0,001, rect=False, batch=1 cho cả bốn detector. Các checkpoint YOLO cũ được đánh giá lại tại 640, không phải số benchmark 320 đã báo trước đó.

**ROI MobileNetV2 α=0,5, 128×128, 11 lớp:** val Top-1 **88,04%** / Macro-F1 **87,17%**; test crop **81,89% / 77,37%**. Chi tiết ở [báo cáo ROI](../../roi_classifier/roi_classifier_report.md). Dữ liệu ROI: 4.154/1.221/602 crop train/val/test; thêm 2.728 crop ghép nền chỉ vào train, toàn bộ 1.823 crop val/test giữ nguyên SHA256. Khởi tạo ImageNet, không warm-start từ model 13 lớp.

YOLO chưa đạt mAP50 mục tiêu 75%; ROI chưa đạt mục tiêu Top-1 và Macro-F1 85%. Không so trực tiếp Top-1 crop với mAP detector.

## Bàn giao Drive

| Gói | Nội dung | Link |
|---|---|---|
| ROI v2 | `.keras`, SavedModel batch=1, classes.txt, 150 crop calibration train, metrics và SHA256SUMS | [ROI_MobileNetV2_11classes_v2.zip](https://drive.google.com/file/d/1AaCLrRjHFA2icAIv4efHr1bvHMJUrJ3h/view) |
| YOLOv8n VR-TSD v3 | Epoch 17 `.pt`, ONNX FP32 batch=1, 150 ảnh toàn cảnh calibration train, benchmark và SHA256SUMS | [YOLOv8n_VRTSD_10classes_v3.zip](https://drive.google.com/file/d/1aRcI1h-QOicHsBFApbDbEzNKIZxiM28E/view) |
| ESPDet-Pico cũ | Detector một lớp, val AP50≈36,96%, test 18,71%; dữ liệu cũ, chưa đo toàn pipeline ESPDet→ROI | [ESPDet-Pico handoff](https://drive.google.com/file/d/1nQQhg9VT0FNTeuPSH83b8atYwunDZSpA/view) |

Checksum của ZIP được ghi tại [handoff_manifest.json](handoff_manifest.json); checksum từng file nằm bên trong mỗi ZIP. Không commit weights, ảnh, SavedModel, ONNX, TFLite, header model hoặc ZIP lên Git.

ROI: RGB NHWC float32 **[1,128,128,3]**, chuẩn hóa **[-1,1]**, xác suất **[1,11]**, nền id=10. Đã nạp SavedModel và kiểm tra suy luận/shape.

YOLO: RGB NCHW **[1,3,640,640]**, letterbox và chia 255; ONNX đầu ra **[1,14,8400]** (4 tọa độ xywh theo pixel input + 10 class scores). Cần decode, NMS, đổi tọa độ về ảnh gốc. ONNX opset13 đã qua checker, chạy ONNX Runtime CPU và đối chiếu PyTorch trên một input smoke-test; chưa thay thế benchmark toàn tập của bản `.pt`.

**Cả hai gói đều chưa INT8 và chưa đo trên ESP32-S3.** Firmware ROI hiện tại không nhận trực tiếp layout YOLO. Nhờ Sơn kiểm tra runtime/lượng tử hóa, Duy tích hợp và đo RAM/FPS/độ trễ/soak thật trước khi chốt. Calibration ROI và YOLO khác nhau, không dùng thay thế.

Chưa xác minh trùng dữ liệu pretrain VR-TSD với nguồn nhóm; test đã được quan sát trong các thử nghiệm trước. Không gọi đây là đánh giá độc lập. Bốn kịch bản thời tiết và tập sạch đã được bổ sung ở [báo cáo đối chiếu](../issue25_clean_weather/README.md). Không báo cáo riêng P.104 do mẫu độc lập quá ít (Issue #19 đã đóng). Số đo CPU host không phải FPS trên bo.

## Chạy lại

Chạy từ root repo, Python 3.11; môi trường thực nghiệm: TensorFlow 2.17.1, PyTorch 2.15.0+cpu, Ultralytics 8.4.215, ONNX 1.17.0. Safe loader cần API `get_unsafe_globals_in_checkpoint` của PyTorch mới (2.6+). Giải nén **dataset v3 chính thức**, không dùng nhầm thư mục thử nghiệm cũ `train_v3_candidate` (12 lớp). SHA256 ZIP dataset nằm tại [dataset_audit_summary.json](dataset_audit_summary.json).

Trọng số khởi đầu từ [VR-TSD](https://github.com/LinhNhat07/VR-TSD-Vietnamese-Traffic-Sign-Recognition), đặt tại `runs/pretrained_sign_models/vr_tsd.pt`; SHA256 `a78013917ecb8bfcd3df42ba480a8df28a9ba939eb5c70cc2e2af9a88cf88247`.

```powershell
python 03_models_benchmark/roi/augment_roi_backgrounds.py --dataset ce340_roi_cls_v2 --output 01_dataset/processed/roi_context_v2
python 03_models_benchmark/roi/train_roi_classifier.py --dataset 01_dataset/processed/roi_context_v2 --alpha 0.5 --imgsz 128 --batch 32 --head-epochs 12 --fine-tune-epochs 16 --fine-tune-layers 90 --fine-tune-lr 0.00002 --class-weight-power 0.25 --camera-augmentation --threads 4 --no-zip --output runs/roi_v2_a050_128

python 03_models_benchmark/detection/finetune_vr_tsd.py --dataset 01_dataset/processed/dataset_v3_official --imgsz 640 --epochs 20 --batch 4 --patience 0
# Tiếp tục sau gián đoạn: thêm --resume, giữ nguyên dataset/imgsz/epochs/batch/output.
python 03_models_benchmark/detection/compare_vr_tsd_models.py --wait

# Sau khi train/benchmark xong, tạo 2 ZIP trong thư mục mới (không ghi đè gói cũ):
python 03_models_benchmark/detection/package_week8_drive.py
python -m pytest 03_models_benchmark/tests -q
```

Pipeline benchmark bản gốc trước train, chuyển đúng 9 class rows từ head VR-TSD 40 lớp sang head 10 lớp, thêm lớp cấm xe mô tô, rồi fine-tune. Kiểm tra runtime tại `on_train_start` bảo đảm trainer đã giữ trọng số chuyển lớp. Lưu mỗi epoch và chọn theo validation mAP50, tie-break mAP50–95 rồi epoch sớm hơn. `best_map50.pt` là bản bàn giao; `best.pt` mặc định của Ultralytics vẫn theo mAP50–95.

Các CSV/confusion matrix và [comparison_report.md](comparison_report.md) là bằng chứng cho số liệu trên. Nhánh ROI vẫn dùng được để bàn giao TinyML trong khi đánh giá khả năng triển khai YOLO trên bo.

## Bổ sung kiểm chứng trước bảo vệ 18/12

- [Profile ONNX](onnx_compute_profile.json): 4.046.208.000 MACs phần Conv (64 Conv), input cố định `[1,3,640,640]`, SHA256 đi kèm. Không bao gồm decoder/NMS và không phải FPS/latency đo trên ESP32. Số 4,35 G MACs trước đây không có nguồn được thay thế. Chạy lại bằng `python 03_models_benchmark/detection/profile_handoff_onnx.py --onnx PATH/best.onnx --output runs/onnx_profile.json`.
- Chưa xác minh giao nhau giữa nguồn pretrain VR-TSD bên ngoài với dữ liệu nhóm. Test đã được xem qua các thử nghiệm; không gọi đây là holdout mới. Test cao hơn val không tự chứng minh hay bác bỏ rò rỉ; chênh lệch thành phần và độ khó cũng có thể ảnh hưởng.
