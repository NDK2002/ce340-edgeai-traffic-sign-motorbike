# 01 Dữ liệu — Đồ án CE340 Nhóm 007

Đề tài: **Hệ thống nhận diện biển báo giao thông đường bộ Việt Nam cho xe máy trong điều kiện thời tiết phức tạp dựa trên Edge AI & TinyML**.

## 1. Bộ dữ liệu ảnh & trọng số mô hình (Google Drive công khai)

- **Thư mục gốc Google Drive:** https://drive.google.com/drive/folders/1k-8P05v1hL_P8UKHAhiTPTjO7y77EDRU?usp=sharing
  - Thư mục `datasets/`: https://drive.google.com/drive/folders/1m2MIf68qhML-2GBz6iUKXTUAyH4mT8eh?usp=drive_link
  - Thư mục `Week6_T5_T6/`: https://drive.google.com/drive/folders/1kUYQ2T-1vaDc9LNOEBvTEjOjhZbHbizw?usp=sharing
  - Thư mục `AI_Models_Handoff/`: https://drive.google.com/drive/folders/1WQGifF5AHKHzNTTPiLrHlmcyvpZEEf0f?usp=sharing

### Gói dữ liệu ảnh

| Gói dữ liệu | Vị trí trên Drive | Dung lượng | Nội dung | SHA256 |
| :--- | :--- | ---: | :--- | :--- |
| [`ce340_dataset_v3.zip`](https://drive.google.com/file/d/1Yubaql5jj8KVCv9UZUNxGvJw0WAgmtqY/view?usp=sharing) | `datasets/` | 582,47 MB | Dataset v3 (10 lớp QCVN 41:2019/BGTVT): 3.275 ảnh (2.293 train / 655 val / 327 test), 4.177 biển báo, 349 nhóm cảnh chia 70/20/10, định dạng YOLO. **Lưu ý:** khi báo cáo đánh giá chống rò rỉ cảnh, cần lọc theo `audit/issue25/clean_val.csv` và `clean_test.csv`. | `25e8789f32f6da9a4f68c9064da0def17f7c931568de325674762500b6cac368` |
| [`ce340_roi_cls_v2.zip`](https://drive.google.com/file/d/1t8cgqWS_rhh2HbnCgmBKse-fGyc-YCf3/view?usp=sharing) | `datasets/` | 30,86 MB | Bộ dữ liệu ROI Crop v2 (11 lớp: 10 lớp biển + lớp `10` `background`, thư mục `10_background`): 5.977 crop `128×128` (4.154 train / 1.221 val / 602 test), kèm `classes.txt`, `manifest.csv` và `roi_dataset_summary.md`. | `214a837786ab6a3aab3e4198e911c6eeb9fdcc8075154d7c457002264eb8b274` |
| [`ce340_week6_test_weather.zip`](https://drive.google.com/file/d/1cbJGYCTe_nuB-PVerzhM7a-zrT1dSVlH/view?usp=sharing) | `Week6_T5_T6/` | 221,84 MB | Bộ kiểm thử 4 kịch bản thời tiết tổng hợp (`rain`, `motion_blur`, `occlusion`, `night`), kèm `SHA256SUMS.txt` (sinh từ 329 ảnh test Dataset v2 để đối chiếu benchmark Tuần 6). | `55ca3c0a23858b2e91b631b1eddabafdb27621b1bf5c86740a7a9269bc7d0e8f` |

> **Lưu ý về kiểm định rò rỉ dữ liệu:** Quá trình rà soát sau khi đóng gói v3 (`audit/issue25/`) phát hiện rò rỉ cảnh giữa `train` và `val`/`test` (chủ yếu ở nguồn `vn_dashcam`: 30/37 nhóm val và 18/20 nhóm test). Toàn bộ danh sách ảnh/crop sạch đã được xuất sẵn tại `audit/issue25/clean_val.csv` và `audit/issue25/clean_test.csv` để đối chiếu công bằng.

### Gói trọng số mô hình chính (thư mục `AI_Models_Handoff/`)

| Gói trọng số | Dung lượng | Nội dung | SHA256 |
| :--- | ---: | :--- | :--- |
| [`ROI_MobileNetV2_11classes_v2.zip`](https://drive.google.com/file/d/1AaCLrRjHFA2icAIv4efHr1bvHMJUrJ3h/view?usp=sharing) | 6,16 MB | Trọng số FP32 ROI Classifier 11 lớp (`MobileNetV2 α=0,50`, `128×128`). | `7e67ff06c31e650242ba98a5e3054bb90aa4bd3ac0c5b868927c9408d82b63f9` |
| [`ce340_week8_s8_roi11_int8_handoff_v2.zip`](https://drive.google.com/file/d/1A60bGugdiQ51Kopm0oV2TXJFv8573CiE/view?usp=sharing) | *(trên Drive `AI_Models_Handoff/`)* | Gói triển khai ROI Classifier 11 lớp bản v2 gồm cả tệp FP32 `.tflite` và bản nén Full INT8 (`.tflite`/`.h`/JSON; bản `.tflite` INT8 và mảng C `.h` cũng đã đính kèm sẵn trong `02 Mã nguồn/AI_TinyML/04_tinyml_optimization/`). | *(xem `SHA256SUMS.txt` trong gói)* |
| [`YOLOv8n_VRTSD_10classes_v3.zip`](https://drive.google.com/file/d/1aRcI1h-QOicHsBFApbDbEzNKIZxiM28E/view?usp=sharing) | 63,64 MB | Trọng số đối chứng `YOLOv8n VR-TSD 640×640` (10 lớp, `best.pt` & `best.onnx`). | `4bb350b1a6281ece7b26705c1377cd0cd7c591f01a822c5993c43a08c43a9377` |

### Nguồn tập kiểm tra độc lập bên ngoài
- **Tập dữ liệu Roboflow Universe (v7, CC BY 4.0):** https://universe.roboflow.com/vietnamese-traffic-signs-detection-jbfbz/vietnamese-traffic-signs-detection/dataset/7 — xem quy tắc ánh xạ và lọc 352 crop sạch (`augmented == 0`) trong `external_roi/jbfbz/README.md`.

## 2. Cấu trúc thư mục

| Tệp / Thư mục | Mô tả |
| :--- | :--- |
| `LINK_TAI_DU_LIEU.txt` | Liên kết Google Drive tải bộ dữ liệu ảnh, trọng số và mã kiểm toàn vẹn SHA256. |
| `classes.yaml` | Danh mục 10 lớp biển báo (`0..9`) theo QCVN 41:2019/BGTVT, lớp nền `10` (`background`, thư mục `10_background`) và cấu hình kích thước đầu vào (`128×128` ROI TinyML / `640×640` YOLOv8n đối chứng). |
| `data.yaml` | Cấu hình Dataset v3 (10 lớp) cho Ultralytics YOLO (mặc định `path: .` để chạy trực tiếp sau khi giải nén cục bộ; trên Google Colab đổi thành `/content/ce340_v3`). |
| `sources.yaml` | Khai báo nguồn dữ liệu (`roboflow_vn`, `vn_dashcam`), ánh xạ nhãn và quy tắc gom nhóm cảnh. |
| `dataset_summary.md` | Thống kê phân bố ảnh, số biển báo, kích thước bbox theo split/lớp của Dataset v3 và cảnh báo liên kết tới kết quả kiểm định rò rỉ. |
| `audit/` | Kết quả kiểm định dữ liệu: tập `val`/`test` sạch (`issue25/`), kiểm tra nhãn gốc lớp 4 `P.104`/`P.111` (`class4/`), bộ 63 mẫu demo bàn test kèm `contact_sheet.jpg` và `README.md` (`demo_bench/`), và thống kê chuỗi frame ROI (`roi_sequences/`). |
| `overrides/` | Nhãn tách biển tốc độ `P.127` (`40 / 50 / 60 km/h`). |
| `external_roi/jbfbz/` | Danh sách lớp (`classes.txt`), manifest (`manifest.csv`) và tài liệu ánh xạ/lọc tập sạch (`README.md`) của tập kiểm tra độc lập bên ngoài. |
| `weather_preview_samples/` | 20 ảnh minh họa thực tế (5 ảnh sạch thuộc `clean_test.csv` × 4 kịch bản thời tiết tổng hợp từ `ce340_week6_test_weather.zip`), lưới tổng quan `_grid_overview.jpg` và `README.md`. |
