# 01 Dữ liệu — Đồ án CE340 Nhóm 007

Đề tài: **Hệ thống nhận diện biển báo giao thông đường bộ Việt Nam cho xe máy trong điều kiện thời tiết phức tạp dựa trên Edge AI & TinyML**.

## 1. Bộ dữ liệu ảnh (Google Drive)

- **Link tải:** https://drive.google.com/drive/folders/1m2MIf68qhML-2GBz6iUKXTUAyH4mT8eh?usp=drive_link

| Gói dữ liệu | Dung lượng | Nội dung | SHA256 |
| :--- | ---: | :--- | :--- |
| `ce340_dataset_v3.zip` | 582,47 MB | Dataset v3 (10 lớp QCVN 41:2019/BGTVT): 3.275 ảnh (2.293 train / 655 val / 327 test), 4.177 biển báo, 349 nhóm cảnh chia 70/20/10, định dạng YOLO. | `25e8789f32f6da9a4f68c9064da0def17f7c931568de325674762500b6cac368` |
| `ce340_roi_cls_v2.zip` | 30,86 MB | Bộ dữ liệu ROI Crop v2 (11 lớp: 10 lớp biển + `10_background`): 5.977 crop `128×128` (4.154 train / 1.221 val / 602 test), kèm `classes.txt`, `manifest.csv` và `roi_dataset_summary.md`. | `214a837786ab6a3aab3e4198e911c6eeb9fdcc8075154d7c457002264eb8b274` |
| `ce340_week6_test_weather.zip` | 221,84 MB | Bộ kiểm thử 4 kịch bản thời tiết tổng hợp (`rain`, `motion_blur`, `occlusion`, `night`), seed 42, kèm `SHA256SUMS.txt`. | `55ca3c0a23858b2e91b1eddabafdb27621b1bf5c86740a7a9269bc7d0e8f` |

## 2. Cấu trúc thư mục

| Tệp / Thư mục | Mô tả |
| :--- | :--- |
| `LINK_TAI_DU_LIEU.txt` | Liên kết Google Drive tải bộ dữ liệu ảnh và mã kiểm toàn vẹn SHA256. |
| `classes.yaml` | Danh mục 10 lớp biển báo (`0..9`) theo QCVN 41:2019/BGTVT và lớp nền `10_background`. |
| `data.yaml` | Cấu hình Dataset v3 (10 lớp) cho Ultralytics YOLO. |
| `sources.yaml` | Khai báo nguồn dữ liệu (`roboflow_vn`, `vn_dashcam`), ánh xạ nhãn và quy tắc gom nhóm cảnh. |
| `dataset_summary.md` | Thống kê phân bố ảnh, số biển báo và kích thước bbox theo split và theo lớp của Dataset v3. |
| `audit/` | Kết quả kiểm định dữ liệu: tập `val`/`test` sạch (`issue25/`), truy vết nhãn gốc lớp 4 `P.104`/`P.111` (`class4/`), bộ 63 mẫu demo bàn test kèm `contact_sheet.jpg` (`demo_bench/`), và thống kê chuỗi frame ROI (`roi_sequences/`). |
| `overrides/` | Nhãn tách biển tốc độ `P.127` (`40 / 50 / 60 km/h`). |
| `external_roi/jbfbz/` | Danh sách lớp (`classes.txt`) và manifest (`manifest.csv`) của tập kiểm tra độc lập bên ngoài `jbfbz`. |
| `weather_preview_samples/` | Ảnh minh họa 4 kịch bản thời tiết tổng hợp và ảnh tổng quan `_grid_overview.jpg`. |
