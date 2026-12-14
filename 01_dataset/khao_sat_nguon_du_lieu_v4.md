# Khảo sát nguồn dữ liệu bổ sung cho Dataset v4 (13/12/2026)

- Người thực hiện: Nguyễn Duy Khang (`[K1]`)
- Phạm vi: Roboflow Universe, Kaggle, Dataset Ninja. Chỉ xem trang dự án, danh sách lớp và tên file ảnh trên trang Browse. **Chưa tải bộ nào**, nên số biển theo lớp và chất lượng nhãn chưa kiểm chứng.
- Quyết định: **không đưa vào Dataset v3 / bản bảo vệ 16/12**. Bổ sung dữ liệu kéo theo train lại ROI, PTQ INT8, đo lại trên bo và cập nhật toàn bộ số liệu báo cáo. Các nguồn dưới đây thuộc **Hướng phát triển** (Dataset v4, phương án C của Issue #25).

## 1. Cách nhận biết bộ trùng với nguồn đang dùng

Hai nguồn hiện có (xem [`sources.yaml`](./sources.yaml)) có tên file đặc trưng:

| Nguồn hiện có | Tên file | Tên lớp |
| :--- | :--- | :--- |
| `roboflow_vn` (v6, 3.680 ảnh) | `IMG_4004-MOV_out0001_png...`, `image_N.jpg` | `P.102`, `P.127`, `W.245a`... (58 lớp) |
| `vn_dashcam` (Kaggle, 3.216 ảnh) | `0001.jpg` ... `3216.jpg` | `P.111`, `P.124a*`, `P.127*40`... + `classes_vie.txt` |

Bộ nào có tên file hoặc danh sách lớp như trên thì coi là bản sao hoặc bản augment, không đem lại ảnh mới.

## 2. Nguồn độc lập nên lấy (ưu tiên giảm dần)

| # | Bộ | Ảnh | Lớp liên quan 10 lớp | Tên file | Ghi chú |
| ---: | :--- | ---: | :--- | :--- | :--- |
| 1 | [quoc-nguyen / Traffic-sign-model](https://universe.roboflow.com/quoc-nguyen-sgjwa/traffic-sign-model-9xhqf) | 3.245 | `102`, `104`, `123a`, `123b`, `124a1`, `127`, `245a`, `303` | `IMG_20230217_...`, `00165.jpg`, `S (3).jpg`, `I (83).jpg` | **Góc nhìn xe máy**, ngày và đêm. Có `P.104` thật (điểm yếu `9/24` ở [K5]-3). `127` gộp mọi tốc độ → tách theo track bằng `tools/speed_tracks.py`. `124a1` cần cắt bbox xem đúng `P.124a` không. `00xxx.jpg` là frame video → `scene_merge`. |
| 2 | [Vietnam Traffic Sign Recognition Benchmark](https://universe.roboflow.com/vietnam-traffic-sign-recognition-benchmark/vietnam-traffic-sign-recognition-m8mxk) | 2.530 | `102`, `123a`, `123b`, `124a`, `127` 40/50/60 tách sẵn; `124b`, `103a/b/c`, `127` 30/70/80... làm mẫu âm khó | `ch0_20250517173302_20250517173802_f06201.jpg` | 49 lớp, quay 05/2025. Trang Browse đầu chỉ thấy 2 đoạn ghi 5 phút liền nhau → độ đa dạng cảnh có thể thấp. Nhóm theo đoạn: `regex:^(ch\d+_\d+_\d+)_f\d+$`. |
| 3 | [Vietnamese Traffic Signs Detection (jbfbz)](https://universe.roboflow.com/vietnamese-traffic-signs-detection-jbfbz/vietnamese-traffic-signs-detection) | 1.005 | `Roundabout ahead` → `vong_xuyen`, `No going opposite` → `cam_di_nguoc_chieu`, `Speed limit 60` → `toc_do_60` | `v26-068.jpeg` (frame video), `IMG_1330.JPG` | 9 lớp. `vong_xuyen` hiện chỉ 96 biển. `No U-turncar` nhiều khả năng là `P.124b` (cấm ô tô quay đầu) → mẫu âm, phải xem ảnh trước. Bản v6 đã augment 3× (2.418 ảnh), nên chọn version không có Augmentations hoặc tải ảnh gốc. Nhóm theo clip: `regex:^(v\d+)-\d+`. |

Bộ phụ:

| Bộ | Ảnh | Ghi chú |
| :--- | ---: | :--- |
| [xto / Detect traffic sign VietNam](https://universe.roboflow.com/xto/detect-traffic-sign-vietnam-wdoku) | 501 | Cấm đi ngược chiều, cấm quay đầu, cấm rẽ trái/phải, tốc độ 60. Tên file `78.jpg`. |
| [huu-duc / Vietnam Traffic Sign Detector](https://universe.roboflow.com/huu-duc/vietnam-traffic-sign-detector) và [vietnamtrafficsign / Vietnam-Traffic-Sign](https://universe.roboflow.com/vietnamtrafficsign/vietnam-traffic-sign) | 1.795 / 1.525 | Cùng bộ tên lớp (`cam_quay_dau_xe`, `di_cham`, `cam_xe_2_banh_va_xe_3_banh_co_dong_co`...), có cảnh đêm. Tên file `994.jpg` không đệm số 0, khác `vn_dashcam` nhưng **chưa xác định có trùng ảnh không**. |

## 3. Bộ bỏ qua

| Bộ | Lý do |
| :--- | :--- |
| [giang / Vietnam Traffic Sign](https://universe.roboflow.com/giang-yp9g1/vietnam-traffic-sign-altsi) (9.635 ảnh) | Tên file `IMG_xxxx-MOV_out` → bản augment của `roboflow_vn` |
| [levduy / Recognize-Vietnamese-Traffic-Signs](https://universe.roboflow.com/levduy/recognize-vietnamese-traffic-signs-last-modify) (5.205 ảnh) | `roboflow_vn` gộp với ảnh dạng `1067.jpg` |
| [trng-tp / VietnamTrafficSign](https://universe.roboflow.com/trng-tp/vietnamtrafficsign-6cul5) (5.080 ảnh) | Danh sách lớp trùng `roboflow_vn`, thêm 3 lớp đèn giao thông |
| [QuanLes / VietNam-Traffic-Sign-Extra](https://universe.roboflow.com/quanles-workspace/vietnam-traffic-sign-extra) (2.238 ảnh) | Tên file `0073.jpg` và tên lớp tiếng Việt khớp `vn_dashcam` |
| Zalo AI 2020 (4.500 ảnh) và bản [Kaggle 1.170 ảnh](https://datasetninja.com/vietnamese-traffic-signs) suy ra từ nó | Lớp gộp thô (`No turning`, `Max Speed`); chỉ `No entry` ánh xạ được, mà lớp 0 đã có 707 biển |
| ICTU (373 ảnh), trafficsignvietnam (721 ảnh), Tien (849 ảnh) | Tên lớp là số không có bảng tra, hoặc lớp gộp không tách được |

## 4. Việc cần làm khi xây Dataset v4

1. Tải 3 bộ ưu tiên (YOLOv8) vào `01_dataset/raw/<tên>/`, thêm khối nguồn vào `sources.yaml`, chạy `remap_and_split.py --inspect`.
2. Cắt bbox từng lớp nguồn để kiểm tra ánh xạ bằng mắt, như đã làm với `roboflow_vn` và `vn_dashcam`.
3. Khử ảnh trùng **giữa các nguồn** (perceptual hash + `tools/scene_leak_candidates.py`), vì nhiều bộ trên Roboflow là bản sao của nhau.
4. Gom nhóm cảnh toàn cục rồi mới chia train/val/test (phương án C Issue #25).
5. Hạn chế còn lại: số biển vật lý `P.104` vẫn ít. Cần bật nguồn `hcmc_selfrecorded` (tự quay) để có đủ mẫu độc lập.
