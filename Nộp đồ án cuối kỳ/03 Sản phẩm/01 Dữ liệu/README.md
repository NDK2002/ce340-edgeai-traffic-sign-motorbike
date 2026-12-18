# 01 Dữ liệu — Đồ án CE340 Nhóm 007

Đề tài: **Hệ thống nhận diện biển báo giao thông đường bộ Việt Nam cho xe máy trong điều kiện thời tiết phức tạp dựa trên Edge AI & TinyML**.

## 1. Bộ dữ liệu ảnh (Google Drive)

- **Link tải:** https://drive.google.com/drive/folders/1m2MIf68qhML-2GBz6iUKXTUAyH4mT8eh?usp=drive_link

| Gói dữ liệu | Dung lượng | Nội dung | SHA256 |
| :--- | ---: | :--- | :--- |
| `ce340_dataset_v3.zip` | 582,47 MB | Dataset v3 (10 lớp QCVN 41:2019/BGTVT): 3.275 ảnh (2.293 train / 655 val / 327 test), 4.177 biển báo, 349 nhóm cảnh chia 70/20/10, định dạng YOLO. | `25e8789f32f6da9a4f68c9064da0def17f7c931568de325674762500b6cac368` |
| `ce340_roi_cls_v2.zip` | 30,86 MB | Bộ dữ liệu ROI Crop v2 (11 lớp: 10 lớp biển + `10_background`): 5.977 crop `128×128` (4.154 train / 1.221 val / 602 test), kèm `classes.txt`, `manifest.csv` và `roi_dataset_summary.md`. | `214a837786ab6a3aab3e4198e911c6eeb9fdcc8075154d7c457002264eb8b274` |
| `ce340_week6_test_weather.zip` | 221,84 MB | Bộ kiểm thử 4 kịch bản thời tiết tổng hợp (`rain`, `motion_blur`, `occlusion`, `night`), seed 42, kèm `SHA256SUMS.txt`. | `55ca3c0a23858b2e91b631b1eddabafdb27621b1bf5c86740a7a9269bc7d0e8f` |

### Gói trọng số mô hình chính (cùng thư mục Google Drive)

| Gói trọng số | Dung lượng | Nội dung | SHA256 |
| :--- | ---: | :--- | :--- |
| `ROI_MobileNetV2_11classes_v2.zip` | 6,16 MB | Trọng số FP32 ROI Classifier 11 lớp (`MobileNetV2 α=0,50`, `128×128`). | `7e67ff06c31e650242ba98a5e3054bb90aa4bd3ac0c5b868927c9408d82b63f9` |
| `ce340_week8_s8_roi11_int8_handoff.zip` | 1,92 MB | Gói nén Full INT8 ROI 11 lớp (`.tflite`/`.h` đã có sẵn trong `02 Mã nguồn/AI_TinyML/04_tinyml_optimization/`; trên Drive có bản cập nhật `ce340_week8_s8_roi11_int8_handoff_v2.zip` kèm FP32 `.tflite`). | `41df87e6c22612d6955e4be72968baed92ca8f259ce893f77aa4bde7e7ffcdf7` |
| `YOLOv8n_VRTSD_10classes_v3.zip` | 63,64 MB | Trọng số đối chứng `YOLOv8n VR-TSD 640×640` (10 lớp, `best.pt` & `best.onnx`). | `4bb350b1a6281ece7b26705c1377cd0cd7c591f01a822c5993c43a08c43a9377` |

## 2. Cấu trúc thư mục

| Tệp / Thư mục | Mô tả |
| :--- | :--- |
| `LINK_TAI_DU_LIEU.txt` | Liên kết Google Drive tải bộ dữ liệu ảnh, trọng số và mã kiểm toàn vẹn SHA256. |
| `classes.yaml` | Danh mục 10 lớp biển báo (`0..9`) theo QCVN 41:2019/BGTVT và lớp nền `10_background`. |
| `data.yaml` | Cấu hình Dataset v3 (10 lớp) cho Ultralytics YOLO (mặc định `path: /content/ce340_v3` cho Google Colab; khi giải nén cục bộ cần đổi `path` sang thư mục giải nén). |
| `sources.yaml` | Khai báo nguồn dữ liệu (`roboflow_vn`, `vn_dashcam`), ánh xạ nhãn và quy tắc gom nhóm cảnh. |
| `dataset_summary.md` | Thống kê phân bố ảnh, số biển báo và kích thước bbox theo split và theo lớp của Dataset v3. |
| `audit/` | Kết quả kiểm định dữ liệu: tập `val`/`test` sạch (`issue25/`), truy vết nhãn gốc lớp 4 `P.104`/`P.111` (`class4/`), bộ 63 mẫu demo bàn test kèm `contact_sheet.jpg` (`demo_bench/`), và thống kê chuỗi frame ROI (`roi_sequences/`). |
| `overrides/` | Nhãn tách biển tốc độ `P.127` (`40 / 50 / 60 km/h`). |
| `external_roi/jbfbz/` | Danh sách lớp (`classes.txt`) và manifest (`manifest.csv`) của tập kiểm tra độc lập bên ngoài `jbfbz`. |
| `weather_preview_samples/` | Ảnh minh họa 4 kịch bản thời tiết tổng hợp và ảnh tổng quan `_grid_overview.jpg`. |
