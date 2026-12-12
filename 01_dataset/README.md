# 01_dataset - Thu thập, chuẩn hóa và danh mục 10 lớp biển báo

- Phụ trách chính: Nguyễn Duy Khang (`[K1]`), Trần Hoàng Hôn (`[H1]` khởi tạo cấu trúc và bộ dữ liệu mẫu)
- File chuẩn lớp: [`classes.yaml`](./classes.yaml) (cố định `class_id` `0..9` theo QCVN 41:2019/BGTVT; ROI Classifier/SSD thêm lớp nền id `10`)
- **Chốt 06/12/2026:** bỏ 2 lớp của Đề cương là `R.301a` (đi thẳng, không có mẫu) và `W.209` (đèn tín hiệu, 18 biển từ 1 cảnh, val/test trống) → còn 10 lớp biển. Hai biển này trở thành mẫu âm. Lớp 4 gộp `P.104` và `P.111`. Lý do và cách báo cáo: xem ghi chú đầu [`classes.yaml`](./classes.yaml).
- Quy ước lưu trữ: toàn bộ ảnh thật (`raw/`, `processed/`, `images/`, `labels/`, `train/`, `val/`, `test/`) được chặn bởi `.gitignore` và lưu trên Google Drive / Roboflow; kho mã nguồn chỉ lưu `classes.yaml`, `sources.yaml`, `remap_and_split.py`, `data.yaml`, `dataset_summary.md` và bộ mẫu nhỏ `mock_assets/`.

## `[K1]` Gộp nhãn và chia Train/Val/Test

| File | Vai trò |
| :--- | :--- |
| `sources.yaml` | Khai báo nguồn (YOLO/Roboflow hoặc COCO JSON như Zalo AI), ánh xạ lớp nguồn sang 10 lớp và quy tắc gom nhóm |
| `remap_and_split.py` | Ánh xạ nhãn, loại ảnh trùng, chia `70/20/10` theo nhóm chống rò rỉ frame, xuất định dạng YOLO |
| `tools/speed_tracks.py` | Tách lớp gộp `P.127` thành 40/50/60: ghép bbox qua các frame thành track, xuất bảng ảnh để đọc số 1 lần/track, sinh `label_overrides` |
| `tools/audit_class_provenance.py` | Truy vết nhãn gốc từng bbox của một lớp (ví dụ lớp 4: `P.104`/`P.111`) qua `processed/` và `manifest.csv` của ROI Crop, xuất CSV + bảng tổng hợp theo nguồn/split/nhóm cảnh; xem [`issue19_xac_minh_p104_p111.md`](./issue19_xac_minh_p104_p111.md) |
| `tools/scene_leak_candidates.py` | Tìm ảnh val/test có thể trùng cảnh với train bằng so khớp SIFT + kiểm tra hình học (không giới hạn theo số thứ tự ảnh), gom theo nhóm cảnh, xuất ảnh ghép để kiểm tra bằng mắt; xem [`issue25_tap_val_test_sach.md`](./issue25_tap_val_test_sach.md) |
| `tools/build_clean_split.py` | Từ kết luận kiểm tra bằng mắt (`review.csv`) xuất `clean_val.csv` / `clean_test.csv` (ảnh + crop ROI) và bảng số liệu tập sạch so với tập đầy đủ (Issue #25) |
| `tools/roi_sign_sequences.py` | Gom crop biển val/test của ROI Crop (`manifest.csv`) thành chuỗi frame của cùng một biển (`audit/roi_sequences/sign_sequences.csv`, `summary.md`) và ghi các lớp cùng xuất hiện trong ảnh |
| `tools/roi_error_by_sequence.py` | Nối dự đoán từng crop của ROI Classifier (FP32 + INT8) với chuỗi biển và tập sạch Issue #25: độ chính xác theo chuỗi (`errors_by_sequence.csv`) và theo lớp, crop sạch so với crop trùng cảnh (`errors_by_sequence.md`); xem [`k5_3_phan_tich_loi_roi.md`](./k5_3_phan_tich_loi_roi.md) |
| `tools/demo_bench_set.py` | Từ `audit/demo_bench/selection.csv` xuất bộ mẫu demo bàn test (`demo_samples.csv`, ảnh xem nhanh; có `--export` thì thêm ảnh phóng to + video trình chiếu), chỉ nhận crop thuộc tập val/test sạch; xem [`k5_3_bo_mau_demo_ban_test.md`](./k5_3_bo_mau_demo_ban_test.md) |
| `overrides/` | Nhãn sửa tay có kiểm chứng: `p127/track_labels.yaml` (383 track) -> `roboflow_vn_p127.csv` |
| `data.yaml` | (Tạo tự động) cấu hình Ultralytics với `path: /content/ce340_v3` (nơi giải nén trên Colab, đổi bằng `--dataset-path`); trong file zip có bản không ghi `path` để dùng ở mọi máy |
| `dataset_summary.md` | (Tạo tự động) phân bố ảnh/biển theo split và lớp, kích thước bbox, lớp bị bỏ, cảnh báo |

### Quy trình

```powershell
# 1. Tải dataset về 01_dataset/raw/<tên nguồn>/ (hoặc Drive), đặt enabled: true trong sources.yaml
# 2. Xem tên lớp thực của nguồn và khung 'map' để điền
python 01_dataset/remap_and_split.py --inspect
# 3. Điền 'map' trong sources.yaml theo ý nghĩa biển (đọc ghi chú QCVN trong classes.yaml), rồi chạy
python 01_dataset/remap_and_split.py --out 01_dataset/processed
#    Trên Colab: --raw-root /content/drive/MyDrive/<raw> --out /content/drive/MyDrive/<dataset>
# 4. Kiểm thử
python -m pytest 01_dataset/tests -q
```

### Dùng dataset trên Colab

Bản đóng gói nằm ở Drive `ce340-edgeai-traffic-sign-motorbike/datasets/ce340_dataset_v<N>.zip` (tạo bằng `python -c "import shutil; shutil.make_archive('01_dataset/ce340_dataset_v3', 'zip', '01_dataset/processed')"`, tăng `v<N>` để không ghi đè bản cũ). Thư mục được chia sẻ nên cần **Add shortcut** vào My Drive trước.

```python
from google.colab import drive; drive.mount('/content/drive')
!unzip -q /content/drive/MyDrive/ce340-edgeai-traffic-sign-motorbike/datasets/ce340_dataset_v3.zip -d /content/ce340_v3
# train: --data /content/ce340_v3/data.yaml   (giải nén ra /content, đọc thẳng từ Drive rất chậm)
```

### Các phiên bản dataset

| Bản | Nguồn | Ảnh (train/val/test) | Biển | Ghi chú |
| :--- | :--- | ---: | ---: | :--- |
| `v1` (20/11) | `roboflow_vn` | 1087 (757/216/114) | 1339 | Lớp 1: 13, lớp 4: 39 (test trống), lớp 5: 0, lớp 10: 18 |
| `v2` (30/11) | `roboflow_vn` + `vn_dashcam` | 3295 (2307/659/329) | 4195 | Lớp 1: 260, lớp 4: 549; lớp 5 vẫn 0, lớp 10 vẫn 18 |
| `v3` (06/12) | `roboflow_vn` + `vn_dashcam` | 3275 (2293/655/327) | 4177 | **10 lớp, đánh số lại** (bỏ `R.301a`, `W.209`); mọi lớp đều có mẫu ở cả 3 split. Không dùng lẫn nhãn với v1/v2 |

Lưu ý cho bản v2/v3:
- **`P.111` gộp vào lớp 4 (chốt 06/12/2026; đã xác minh Issue #19 ngày 09–10/12, PR #24):** kết quả rà trực quan toàn bộ `549` bbox lớp 4 (xem [`issue19_xac_minh_p104_p111.md`](./issue19_xac_minh_p104_p111.md)) xác nhận gồm `84` `P.104` (tối đa `4` biển vật lý) và `465` biển ghép cấm xe hai bánh và xe ba bánh có động cơ (nhãn nguồn `vn_dashcam`: `P.111`, không có biển `P.111a` đơn). Phần `P.104` độc lập với train chỉ còn `1` biển val (`14` crop) và `1` biển test (`10` crop), nên không báo cáo chỉ số riêng cho `P.104`. Đồng thời ghi nhận rò rỉ cảnh chéo split ở `vn_dashcam` (**Issue #25**, đã chốt phương án **A + B** ngày `10/12/2026`).
- **Biển rất nhỏ:** ảnh dashcam độ phân giải 960x540 / 1920x1080 nên bề rộng bbox trung vị chỉ khoảng 2 - 8 px ở `imgsz 160` (xem `dataset_summary.md`). Vì vậy mAP ở 160x160 giữa v1 và v2 không so sánh trực tiếp được.
- **Đồng bộ `data.yaml`:** `01_dataset/data.yaml` hiện trỏ mặc định sang `/content/ce340_v3` (10 lớp). Model đã train trên v1/v2 (12 lớp) dùng `data.yaml` có sẵn trong zip tương ứng, không dùng chung với v3 vì `class_id` đã đổi.

### Cách chia chống rò rỉ

- Ảnh cùng nhóm luôn vào cùng split. `group: auto` gộp các bản augment Roboflow của cùng ảnh gốc (`_jpg.rf.<hash>`) và frame video (`<clip>_mp4-0012`, `<clip>_frame_0012`); clip tự quay đặt tên khác thì dùng `group: 'regex:^(.+)_\d+$'`.
- Split sẵn của nguồn (train/valid/test của Roboflow) bị bỏ qua, mọi ảnh được gộp rồi chia lại theo nhóm.
- Gán nhóm tham lam nhằm tối thiểu sai lệch so với mục tiêu `70/20/10` cho từng lớp và số ảnh, giúp lớp hiếm vẫn có mặt ở val/test (trừ khi lớp đó có quá ít clip, khi đó báo cáo sẽ cảnh báo).
- `scene_merge: 0.6` gộp thêm các ảnh liền kề theo tên có nội dung giống nhau (so phần trên ảnh, bỏ tay lái/gương) để gom các clip quay cùng đoạn đường và chuỗi ảnh `image_N` từ video.
- Ảnh không còn biển nào sau ánh xạ được giữ làm mẫu nền tối đa `--background-ratio` (mặc định 10%).

### Tùy chọn nâng cao trong `sources.yaml`

- `label_overrides: <csv>`: đổi lớp nguồn của từng bbox (`image_stem,box_index,source_class,new_class`) trước khi ánh xạ; báo lỗi nếu CSV lệch phiên bản dataset.
- `exclude_if_present: [...]`: loại cả ảnh chứa lớp nguồn chưa gán được nhãn (tránh giữ ảnh mà bỏ nhãn khiến model coi biển đó là nền).

## `[K4]` Bộ ROI Crop 11 lớp cho ROI Classifier (nhánh B, kiến trúc P1)

`build_roi_classifier_dataset.py` cắt mỗi biển trong `processed/` thành ảnh vuông `128x128` (nới margin ngẫu nhiên 15% - 25%), crop nằm đúng split của ảnh gốc trong Dataset v3 (0 rò rỉ frame), và sinh lớp `10_background` gồm:

- `other_sign`: biển ngoài 10 lớp (P.130, P.131a, P.103a, P.127 80 km/h, W.209, R.301e...) lấy từ nhãn gốc trong `raw/` làm mẫu âm khó;
- `scene`: vùng ngẫu nhiên không chạm vào bất kỳ biển nào, kể cả biển ngoài 10 lớp (cần `raw/` vì `processed/` đã bỏ nhãn các biển này).

```powershell
python 01_dataset/build_roi_classifier_dataset.py --zip 01_dataset/ce340_roi_cls_v2.zip
# Tham số chính: --size 128  --margin 0.15 0.25  --min-side 12  --background-ratio 0.5  --hard-negative-share 0.5
python -m pytest 01_dataset/tests/test_build_roi_classifier_dataset.py -q
```

Đầu ra `roi_cls/{train,val,test}/{00_cam_di_nguoc_chieu,...,10_background}/` đọc thẳng bằng `keras.utils.image_dataset_from_directory` (tiền tố 2 chữ số giữ chỉ số lớp = `class_id`, mọi split luôn đủ 11 thư mục), kèm `manifest.csv` (ảnh gốc, bbox, vùng cắt từng crop) và `roi_dataset_summary.md`.

| Bản | Nguồn | Crop (train/val/test) | Ghi chú |
| :--- | :--- | ---: | :--- |
| `roi_cls_v1` (03/12) | Dataset v2 | 6004 (4166/1238/600) | 4002 crop biển + 2002 nền (1002 `other_sign`, 1000 `scene`); bỏ 193 biển < 12 px (160 thuộc lớp 0); lớp 5 trống, lớp 10 chỉ có 18 crop ở train |
| `roi_cls_v2` (06/12) | Dataset v3 | 5977 (4154/1221/602) | 10 lớp biển + `10_background`: 3984 crop biển + 1993 nền (998 `other_sign`, 995 `scene`); bỏ 193 biển < 12 px; mọi lớp có mẫu ở cả 3 split. Đầu ra model `[1, 11]` |

### Tách biển tốc độ `P.127`

```powershell
python 01_dataset/tools/speed_tracks.py build --root 01_dataset/raw/roboflow_vn --out 01_dataset/overrides/p127
# Mở overrides/p127/sheet_*.jpg, điền overrides/p127/track_labels.yaml (40/50/60/30/80/unknown/mixed)
python 01_dataset/tools/speed_tracks.py apply --out 01_dataset/overrides/p127 --csv 01_dataset/overrides/roboflow_vn_p127.csv
```

### Ghi chú về các nguồn dữ liệu

- Cả 2 nguồn không có biển `R.301a` (đi thẳng) và chỉ có 18 biển `W.209` (1 cảnh) nên 2 lớp này đã bỏ khỏi danh mục (06/12/2026). Muốn thêm lại cần quay ít nhất 8 - 10 ngã tư khác nhau cho mỗi biển rồi tăng phiên bản dataset.
- Đã kiểm tra và không dùng (vì trùng ảnh với Roboflow VN v6): `manha123a/vietnam-traffic-sign-detection-2i2j8-t8ohs` (bản sao 1:1) và `giang-yp9g1/vietnam-traffic-sign-altsi` (v6 nhân 3 bằng augment, không có biển mới ở các lớp hiếm).
- Nguồn YOLO không có `data.yaml` (bố cục phẳng `images/` + `labels/` + `classes.txt` kiểu LabelImg/Kaggle): khai báo `data_yaml: classes.txt` trong `sources.yaml` (khi `images/` nằm trực tiếp ở gốc, script tự bỏ qua các thư mục lồng như `split_dataset/`).
- Zalo AI 2020 chỉ có 7 lớp gộp (ví dụ "No turning" gộp cả rẽ trái/phải/quay đầu, "Max Speed" gộp mọi tốc độ) nên chỉ ánh xạ thẳng được lớp Cấm đi ngược chiều; các lớp còn lại cần nguồn theo mã QCVN hoặc tách thủ công.
