# 03_models_benchmark - Huấn luyện đa mô hình và Benchmark

## Cập nhật Tuần 8 — ROI 11 lớp và YOLOv8n VR-TSD

- **Chấm lại Issue #25 B (11/12):** [Kết quả tập sạch và 4 kịch bản thời tiết](comparison/issue25_clean_weather/README.md). Giữ nguyên checkpoint/ngưỡng: ROI FP32 test sạch Top-1 **71,06%**, INT8 **68,09%** (235 crop); YOLO test sạch mAP50 **83,07%** (149 ảnh, chỉ 6 lớp có mẫu, không tương đương mục tiêu đủ 10 lớp). Số tập đầy đủ bên dưới có rò rỉ cảnh đã được Khang xác minh, cần đọc cùng giới hạn trong báo cáo mới.

- [Kết quả, cách chạy lại và link bàn giao Drive](comparison/week8_vr_tsd/README.md).
- ROI mới: 10 loại biển + nền, test crop Top-1 **81,89%**, Macro-F1 **77,37%**.
- YOLOv8n VR-TSD fine-tune đủ 20 epoch trên Dataset v3, chọn epoch 17 theo validation mAP50; benchmark test mAP50 **73,69%**, macro Precision **85,23%**, Recall **59,60%**.
- Các checkpoint YOLO cũ đã được đánh giá lại cùng Dataset v3 và ảnh 640×640; xem [CSV so sánh](comparison/week8_vr_tsd/before_after_benchmark.csv).
- **Cập nhật TinyML (`[S8]`, PR #23):** ROI Classifier 11 lớp đã được nén Full INT8 (`0,99 MB`, `6/6` ops ESP-NN, val Top-1 **`86,08%`** (FP32 `88,04%`, `−1,96 pp`), test **`77,74%`** (FP32 `81,89%`, `−4,15 pp`), số chuẩn từ CSV dự đoán đóng băng — xem [`roi_int8_validation_report.md`](../04_tinyml_optimization/roi_int8_validation_report.md)); đã chạy trên bo ESP32-S3 ngày 12/12 (`[D8]-2`): Invoke `283,6 ms`, pipeline B `301,7 ms` / `3,3 FPS`, arena `396,6 KB` (PSRAM). `YOLOv8n VR-TSD` (`640×640`, [4,046 G MACs phần Conv](comparison/week8_vr_tsd/onnx_compute_profile.json)) được giữ làm mốc đối chứng trên phần cứng GPU/Edge mạnh (không khả thi real-time trên ESP32-S3). Không so Top-1 crop với mAP detector. Các gói weights/calibration lưu Drive, Git chỉ chứa code và báo cáo nhẹ.

## Cấu trúc và quy trình hiện có

- Phụ trách chính: Phạm Thành Trung (`[T1]`, `[T2]`)
- Thư mục mã nguồn & kiểm thử:
  - `detection/`: 12 script pipeline Detection Tuần 4–6 (`train_baseline.py`, `evaluate_benchmark.py`, `mobilenetv2_ssd.py`, `run_real_training.py`, `compare_fp32_int8.py`, `package_week6_delivery.py`, ...).
  - `roi/`: 11 script pipeline ROI Classifier Tuần 7–8 (`train_roi_classifier.py`, `augment_roi_backgrounds.py`, `package_roi_handoff.py`, `evaluate_roi_proposals.py`, ...).
  - `tests/`: unit tests (`python -m pytest 03_models_benchmark/tests -q`).
- Các thư mục dữ liệu, kết quả & minh chứng:
  - `week6_detection/`: notebook Colab (`week6_real_training.ipynb`) và bảng tổng hợp detection Tuần 6 (`benchmark_real_summary.csv`, `test_weather_yolov5u_nano_320ft.csv`).
  - `comparison/` và `confusion_matrices/`: ma trận nhầm lẫn và bảng đối chứng FP32 vs INT8 Tuần 6.
  - `roi_classifier/`: báo cáo, metrics và thống kê tham chiếu của ROI Classifier (`roi_classifier_report.md`, `roi_classifier_metrics.json`, ...).
  - `roi_data_audit/`: kiểm tra chất lượng ảnh và contact sheet review bộ ROI (`roi_data_audit/README.md`, `roi_label_audit.jpg`, ...).
  - `roi_localization/`: kết quả đo ROI proposal màu và thống kê bộ dữ liệu localizer 1 lớp.
  - `roi_experiments/`: lưu các thử nghiệm ROI không áp dụng (`speed_curriculum/` và `hard_background/`).
- Các file chính (trong `detection/`):
  - `detection/train_baseline.py`: huấn luyện YOLOv8n, YOLOv5 nano hoặc MobileNetV2-SSD; cho phép chọn `--imgsz 160`, `192` hoặc `320`.
  - `detection/evaluate_benchmark.py`: đo macro Precision/Recall/F1, mAP@0.5, mAP@0.5:0.95 và confusion matrix cho checkpoint PyTorch/Keras.
  - `detection/mobilenetv2_ssd.py`: model SSD nhiều tầng, đọc nhãn YOLO và lưu cả `.keras` lẫn TensorFlow SavedModel.
  - Checkpoint và run artifacts lớn lưu trên Google Drive; `.pt`, `.onnx` và `.keras` đã được chặn trong `.gitignore`.

## Trạng thái kiến trúc

`yolov8n` và `yolov5-tiny` chạy qua Ultralytics. Lựa chọn `yolov5-tiny` dùng checkpoint `yolov5nu.pt` (YOLOv5u nano), biến thể được Ultralytics duy trì; checkpoint từ repo YOLOv5 đời cũ không tương thích trực tiếp với Ultralytics hiện tại. Có thể truyền checkpoint khác bằng `--weights` nếu tương thích với phiên bản đang cài.

`mobilenetv2-ssd` dùng backbone MobileNetV2 pretrained ImageNet, các SSD head/anchor nhiều tầng và loss classification + box regression. Trọng số head detection được khởi tạo mới, vì vậy kết quả mock chỉ xác nhận code chạy; phải huấn luyện với dữ liệu thật để có model nhận diện biển báo hữu ích.

Model Keras được lưu bằng legacy Keras 2 API (`tf-keras` cùng TensorFlow `2.17.x`) để tương thích với TFMOT. Pipeline đặt `TF_USE_LEGACY_KERAS=1` trước khi nạp TensorFlow; các script tối ưu hóa khác cũng cần giữ biến môi trường này.

Benchmark dùng cùng quy ước cho cả ba model: macro P/R/F1 trên các lớp có ground truth, ngưỡng confidence tối đa macro-F1 khi chạy validation, và AP nội suy 101 điểm cho mAP. Khi so sánh ở một ngưỡng vận hành cố định, truyền cùng `--conf` cho mỗi model. Khi chạy test cuối, dùng ngưỡng đã chốt trên validation; không tự chọn threshold trên test.

## Chạy smoke-test trên mock

Chạy từ thư mục gốc repo. Bộ mock chỉ có 5 ảnh và dùng cùng split cho train/val/test; đây là smoke-test kiểm tra pipeline, không phải số liệu đánh giá mô hình.

```powershell
pip install -r requirements.txt
python 03_models_benchmark/detection/train_baseline.py `
  --model yolov8n `
  --data 01_dataset/mock_assets/data_mock.yaml `
  --imgsz 160 --epochs 2 --batch 2 --device cpu `
  --project 03_models_benchmark/runs --name mock-yolov8n --export onnx
```

Sau khi train, dùng đường dẫn `best.pt` được in ra để benchmark:

```powershell
python 03_models_benchmark/detection/evaluate_benchmark.py `
  --weights 03_models_benchmark/runs/mock-yolov8n/weights/best.pt `
  --data 01_dataset/mock_assets/data_mock.yaml `
  --imgsz 160 --device cpu
```

Chạy nhánh TensorFlow/Keras trên mock:

```powershell
python 03_models_benchmark/detection/train_baseline.py `
  --model mobilenetv2-ssd `
  --data 01_dataset/mock_assets/data_mock.yaml `
  --imgsz 160 --epochs 2 --batch 2 --freeze-backbone `
  --project 03_models_benchmark/runs --name example-mobilenetv2-ssd

python 03_models_benchmark/detection/evaluate_benchmark.py `
  --weights 03_models_benchmark/runs/example-mobilenetv2-ssd/mobilenetv2_ssd.keras `
  --data 01_dataset/mock_assets/data_mock.yaml --imgsz 160
```

Sau khi lấy ngưỡng từ validation, chạy đánh giá cuối trên test bằng ngưỡng đó:

```powershell
python 03_models_benchmark/detection/evaluate_benchmark.py `
  --weights path/to/best.pt `
  --data 01_dataset/data.yaml --split test --conf 0.25 --imgsz 160
```

Thay `0.25` bằng ngưỡng `confidence` đã lưu trong kết quả validation của đúng model.

Kết quả benchmark gồm `benchmark_metrics.json`, `benchmark_summary.csv` và ảnh confusion matrix trong `03_models_benchmark/runs/`. Mock handoff đã gom ONNX, Keras/SavedModel, cấu hình train, metric và confusion matrix tại `03_models_benchmark/mock_outputs/` (bị Git ignore cùng artifacts lớn). Với dataset thật, thay `--data` bằng `01_dataset/data.yaml`, chọn GPU bằng `--device 0`, tăng epoch/batch theo bộ nhớ GPU và ghi checkpoint vào thư mục Google Drive được mount trong Colab.

## Export và handoff TinyML

`--export onnx` xuất ONNX để nhánh PyTorch của Sơn tiếp tục xử lý. Model MobileNetV2-SSD được lưu thành `.keras` và SavedModel để Sơn dùng cho nhánh TensorFlow/`tfmot`. `--export saved_model` của YOLO chỉ là artifact chuyển định dạng từ model PyTorch.

API train, validation và export dựa trên [tài liệu Python của Ultralytics](https://docs.ultralytics.com/usage/python/) và [tài liệu YOLOv5 của Ultralytics](https://docs.ultralytics.com/models/yolov5/).

## Tuần 6: weights thật và đối chứng FP32/INT8

Dùng `data.yaml` nằm **trong dataset đã giải nén**, ví dụ `01_dataset/processed/data.yaml`; file ở gốc `01_dataset/data.yaml` trỏ tới `/content/ce340_v2` trên Colab. Dataset v2 có 2.307/659/329 ảnh train/val/test; lớp 5 chưa có mẫu và lớp 10 chưa có val/test. Điểm mAP hiện chỉ đại diện các lớp có ground truth; số lớp thiếu được lưu trong JSON. Giữ nguyên ánh xạ dataset v2 đã merge, ghi rõ P.111 đang chờ nhóm quyết định; không tự đổi nhãn giữa các lượt so sánh.

Chạy trọn `[T5]` (audit ảnh/nhãn, phát hiện ảnh trùng pixel giữa split, train, validation và ZIP batch 1):

```powershell
python 03_models_benchmark/detection/run_real_training.py `
  --data 01_dataset/processed/data.yaml --model yolov8n `
  --imgsz 160 --epochs 50 --batch 16 --device 0 `
  --project 03_models_benchmark/runs/week6 --name real-yolov8n-160

python 03_models_benchmark/detection/run_real_training.py `
  --data 01_dataset/processed/data.yaml --model mobilenetv2-ssd `
  --alpha 0.35 --imgsz 160 --epochs 30 --batch 16 `
  --project 03_models_benchmark/runs/week6 --name real-ssd035-160
```

Chọn tên run mới mỗi lần. Trên Colab, đặt `--project` trên Drive đã mount để checkpoint sống qua lần ngắt runtime; ảnh dataset vẫn đọc từ `/content`. Script không tự khởi tạo hoặc đăng nhập Colab. MobileNet lưu `last.keras` mỗi epoch, `mobilenetv2_ssd.keras` theo validation loss tốt nhất và snapshot mỗi 5 epoch; `--weights` mở một lượt warm start với optimizer mới. YOLO hỗ trợ `--resume --weights path/to/last.pt` để khôi phục epoch/optimizer; mặc định `workers=0` để ổn định RAM Windows. Tắt lật ngang/dọc YOLO vì lật ảnh làm đổi nghĩa biển rẽ trái/phải.

`detection/export_handoff.py` nhận checkpoint có sẵn, xuất ONNX hoặc Keras/SavedModel có batch cố định 1, kiểm tra shape và đối chiếu số với checkpoint gốc, tạo ZIP cùng manifest SHA-256:

```powershell
python 03_models_benchmark/detection/export_handoff.py `
  --weights path/to/mobilenetv2_ssd.keras --imgsz 160 `
  --output 03_models_benchmark/runs/week6/handoff-ssd `
  --evidence path/to/training_log.json path/to/benchmark_metrics.json
```

Gửi ZIP và số liệu validation cho Sơn trước; `manifest.json` ghi rõ tiền xử lý, tensor I/O và trạng thái chưa kiểm tra trên TFLM thật. Handoff tự động lưu `handoff_status.json` cho biết có đạt mục tiêu validation mAP@0.5 75% hay chưa, không tự đánh dấu đạt. Kiểm tra ảnh trùng không chứng minh mọi clip đã chia nhóm đúng; provenance nhóm/video vẫn cần giữ từ Khang.

`detection/prepare_calibration.py --data <data.yaml> --output <thư-mục-mới> --samples 150` chọn ảnh **chỉ từ train**, ưu tiên phủ các lớp có mẫu rồi lấy ngẫu nhiên với seed 42; kèm manifest SHA-256 để Sơn tái tạo đúng tập hiệu chuẩn. Notebook [`week6_detection/week6_real_training.ipynb`](week6_detection/week6_real_training.ipynb) nhận `week6_training_code.zip` và dataset từ Drive để chạy cùng bộ mã trên Colab; chưa tự đăng nhập hoặc khởi chạy Colab từ máy này.

Chạy `[T6]` sau khi có SSD INT8 và tập thời tiết độc lập từ Khang:

Có thể tái tạo tập thời tiết bằng chính `02_augmentation/augment_weather.py` qua wrapper dưới đây. Wrapper chỉ đọc split test đã audit, tạo 329 ảnh cho mỗi kịch bản, kèm SHA-256 ảnh nguồn/ảnh sinh/nhãn và preview để kiểm tra:

```powershell
python 03_models_benchmark/detection/prepare_weather_test.py `
  --data 01_dataset/processed/data.yaml `
  --audit path/to/dataset_audit.json `
  --output 01_dataset/processed/test_weather
```

```powershell
python 03_models_benchmark/detection/compare_fp32_int8.py `
  --fp32 path/to/mobilenetv2_ssd.keras `
  --int8 path/to/traffic_sign_model_int8.tflite `
  --validation-metrics path/to/validation/benchmark_metrics.json `
  --data 01_dataset/processed/data.yaml `
  --weather rain=path/to/rain/data.yaml `
  --weather motion_blur=path/to/motion_blur/data.yaml `
  --weather occlusion=path/to/occlusion/data.yaml `
  --weather night=path/to/night/data.yaml `
  --output 03_models_benchmark/runs/week6/comparison
```

Weather YAML giữ cùng `names`, có `test` trỏ đến ảnh đã tăng cường **từ clean test** và nhãn tương ứng (cấu trúc `images/` ↔ `labels/`), `source_split: test` và `source_manifest` là đường dẫn JSON do wrapper sinh. Evaluator kiểm tra ảnh nguồn thuộc clean test và SHA-256 ảnh/nhãn weather trước khi chấm. Đây là thời tiết mô phỏng, không chứng minh hiệu năng ngoài đường trong mưa/đêm thật. So sánh dùng đúng checkpoint FP32 theo SHA-256 và ngưỡng chốt trên validation; không tune lại trên test hay INT8. CSV ghi suy giảm mAP theo điểm phần trăm. Chưa có weather thì bỏ `--weather`; đầu ra ghi phần thời tiết còn thiếu. TFLite evaluator hiện nhận đúng hợp đồng SSD hai output, kiểm tra scale/zero-point và giải lượng tử; không dùng detection mAP cho classifier ROI.

File JSON bên cạnh INT8 phải có `source_model_sha256` và `quantized_sha256` (do `quantize_real_model.py` ghi) để chứng minh đúng cặp model; dùng `--int8-metadata` nếu JSON nằm chỗ khác. Kiểu làm tròn input int8 của evaluator khớp `lroundf(x/scale) + zero_point` trong firmware.

Evaluator mới dùng cùng phép tính AP nội suy 101 điểm, P/R/F1 từ TP/FP thực tế cho YOLO và SSD; confusion matrix dùng cùng ngưỡng confidence và IoU 0.5. Số liệu mock trong báo cáo Tuần 4 là lịch sử của evaluator cũ, không dùng thay số liệu thật. `latency_ms_host_pipeline` là thời gian máy chủ, không phải FPS/latency ESP32; Duy vẫn phải đo model thật trên bo.

Kiểm tra phần xử lý dữ liệu, metrics và I/O bằng `python -m pytest 03_models_benchmark/tests -q`.

## ROI Classifier Tuần 7 (T8)

> **Cập nhật 06/12 (chốt 10 lớp biển):** các số liệu và gói bàn giao dưới đây là model **13 lớp** train trên `ce340_roi_cls_v1`. Firmware hiện chỉ nhận classifier `[1, 11]` (10 lớp biển + nền), nên cần train lại trên `ce340_roi_cls_v2`. Các script ROI trong `roi/` (`train_roi_classifier.py`, `calibrate_roi_confidence.py`, `calibrate_roi_temperature.py`, `mine_roi_hard_negatives.py`, `augment_roi_backgrounds.py`, `build_roi_speed_curriculum.py`, `package_roi_handoff.py`) tự đọc số lớp và ID nền từ `classes.txt`, nên chạy được với cả hai bộ; mặc định `--dataset` là `ce340_roi_cls_v2`. Checkpoint 13 lớp không dùng được để `--warm-start` cho bản 11 lớp (script báo lỗi vì khác số đầu ra).

Kết quả và giới hạn: [roi_classifier_report.md](roi_classifier/roi_classifier_report.md), [kiểm tra gói bàn giao](roi_classifier/roi_verification_report.json). **Lịch sử v1 (13 đầu ra, không phải S8 đang demo):** bản ghép nền `roi_classifier_context_balanced` đạt val **86,75% Top-1 / 83,35% Macro-F1**, test **80,00% / 77,76%**; chưa đạt đầy đủ mục tiêu 85%. Chỉ đánh giá trên crop, 11 lớp có mẫu val/test (gồm nền). Đây không phải gói Drive `week7_roi_optimized_handoff.zip` (gói đó đạt val 85,30% / test 75,83%). Nguồn phân biệt checkpoint: [đối chiếu v1](comparison/final_trung_review_20261218/roi_v1_provenance.json). Bản lịch sử này chưa INT8/chưa đo trên bo. So với bản fine-tune trước, raw background→sign tăng từ 15% lên 18%; cần đo lại sau ngưỡng và lọc theo thời gian trên thiết bị.

Để lặp lại lần fine-tune tối ưu từ checkpoint baseline đã train (chọn thư mục output mới):

```sh
python 03_models_benchmark/roi/train_roi_classifier.py --alpha 0.5 --imgsz 128 --warm-start runs/roi_classifier_a050_128/best.keras --head-epochs 0 --fine-tune-epochs 16 --fine-tune-layers 90 --fine-tune-lr 0.00003 --camera-augmentation --output runs/roi_classifier_repeat --threads 4
```

Checkpoint được chọn theo Macro-F1 validation; EarlyStopping và learning rate cũng theo chỉ số đó. Giữ BatchNormalization ở inference theo [hướng dẫn TensorFlow](https://www.tensorflow.org/guide/keras/transfer_learning). Biến đổi ảnh train không lật biển trái/phải. Test là benchmark đã được quan sát từ các thử nghiệm trước, không phải holdout mới.

Lần tối ưu tiếp thêm 2.764 ảnh ghép từ foreground/nền train và giảm mức cân bằng loss (`class-weight-power=0.25`). Không thêm ảnh camera thật; 1.838 ảnh val/test giữ nguyên. [Rà dữ liệu và lệch bối cảnh](roi_data_audit/README.md), [thống kê tăng cường](roi_classifier/roi_context_augmentation_summary.json). Có thể lặp lại với các thư mục output mới:

```sh
python 03_models_benchmark/roi/augment_roi_backgrounds.py --output 01_dataset/processed/roi_context_repeat
python 03_models_benchmark/roi/train_roi_classifier.py --dataset 01_dataset/processed/roi_context_repeat --alpha 0.5 --imgsz 128 --warm-start runs/roi_classifier_a050_128_deep/best.keras --head-epochs 0 --fine-tune-epochs 14 --fine-tune-layers 90 --fine-tune-lr 0.00002 --class-weight-power 0.25 --output runs/roi_context_repeat --threads 4
```

Gói mới tại `runs/week7_roi_context_handoff_20261206/week7_roi_optimized_handoff.zip`: Keras và SavedModel batch 1, input `[-1,1]`, 13 xác suất, 150 crop calibration **chỉ từ train**, mapping lớp, CSV, báo cáo, source và SHA256. Đã bỏ optimizer khỏi artifact inference; việc giảm dung lượng này **không phải INT8**. Dùng SavedModel khi chuyển qua script quantization legacy Keras của Sơn. Dataset và weights không đưa vào Git.

Thử nghiệm tiếp về tốc độ/confidence: [roi_speed_optimization_report.md](roi_experiments/speed_curriculum/roi_speed_optimization_report.md). Ứng viên thêm chữ số tổng hợp đạt raw test **80,33% Top-1 / 79,39% Macro-F1**, nhưng tại ngưỡng 0,6 đạt **78,83% / 76,80%**, thấp hơn tham chiếu sau cùng ngưỡng (**80,50% / 77,66%**). Ngưỡng mới giảm nhầm nền nhưng tăng bỏ sót; chưa áp dụng vào firmware và chưa thay các báo cáo tham chiếu. Gói thử nghiệm riêng: `runs/week7_roi_speed_candidate_20261206/week7_roi_speed_candidate.zip`. Đây vẫn là MobileNetV2 cùng kiến trúc; chưa đạt target 85%, chưa INT8/chưa có ảnh OV3660 để xác nhận.

Lượt bổ sung nền khó: [roi_hard_background_report.md](roi_experiments/hard_background/roi_hard_background_report.md). Đã rà 400 crop lỗi từ ảnh train, giữ 382 crop; hai cách train chưa vượt Macro-F1 validation **82,71% sau ngưỡng 0,6** nên weights tham chiếu được giữ nguyên. Hiệu chỉnh temperature giảm nhầm nền nhưng tăng bỏ sót trên test; không áp dụng. Bộ crop bổ sung và mã review ở `runs/roi_hard_background_experiment_20261206/roi_hard_background_review.zip`, không kèm model thay thế. Dùng `--selection-confidence 0.6` nếu chọn checkpoint theo pipeline này; không so trực tiếp cột `val_macro_f1` của run đó với run chọn bằng raw argmax.

Tự tìm vùng biển là việc riêng với phân loại crop. Xem [phương án định vị, phép đo và chế độ firmware thử nghiệm](../05_firmware_esp32s3/traffic_sign_alert/roi_localization_plan.md). Cách tìm bằng màu mới đạt 11,50% crop phù hợp trên validation nên **không chọn làm giải pháp nhận diện ngoài đường**. Đã chuẩn bị dataset một lớp để thử detector nhỏ; chưa train detector đó.

## Báo cáo và đóng gói kết quả Tuần 6

Kết quả chạy thật, các điểm yếu của dataset, đối chứng INT8 và giới hạn chưa kiểm tra trên bo được ghi ở [`06_reports_slides/week6_ai_real_report.md`](../06_reports_slides/week6_ai_real_report.md). Bản minh chứng gọn được theo dõi bằng Git: [`week6_detection/benchmark_real_summary.csv`](week6_detection/benchmark_real_summary.csv), [`comparison/benchmark_comparison_report.csv`](comparison/benchmark_comparison_report.csv), [`week6_detection/test_weather_yolov5u_nano_320ft.csv`](week6_detection/test_weather_yolov5u_nano_320ft.csv), confusion matrices trong `comparison/` và `confusion_matrices/week6/yolov5u_nano_320ft/`, cùng metadata [`traffic_sign_model_int8.json`](../04_tinyml_optimization/traffic_sign_model_int8.json). Weights, dataset, `.tflite` và file header `.h` vẫn được bàn giao qua Drive, không qua Git.

Sau khi có đủ đầu ra trong `runs/week6/`, đóng gói mã nguồn/notebook, checkpoints batch 1, metrics, confusion matrices và model INT8 bằng:

```powershell
python 03_models_benchmark/detection/package_week6_delivery.py
```

Mặc định ZIP được tạo trong `03_models_benchmark/runs/week6/delivery/`, thư mục này bị Git ignore cùng model và run artifacts. `ce340_week6_real_handoff.zip` là gói weights + bằng chứng; `ce340_week6_test_weather.zip` là tập thời tiết độc lập để chuyển riêng. `delivery_checksums.txt` ghi SHA-256 của từng gói. ZIP yêu cầu thư mục đầu ra mới/trống để tránh ghi đè bản đã tạo.

