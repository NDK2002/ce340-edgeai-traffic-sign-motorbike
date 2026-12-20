# Issue #25 - Tập val/test sạch (phương án B)

- **Người thực hiện:** Nguyễn Duy Khang (`[K5]`)
- **Ngày:** 10/12/2026
- **Dữ liệu:** Dataset v3 (`processed/`, 3275 ảnh) và ROI Crop v2 (`roi_cls/manifest.csv`, 5977 crop)
- **Kết quả:** [`audit/issue25/clean_val.csv`](./audit/issue25/clean_val.csv), [`audit/issue25/clean_test.csv`](./audit/issue25/clean_test.csv), số liệu đầy đủ trong [`audit/issue25/summary.md`](./audit/issue25/summary.md)

## 1. Tóm tắt

| Split | Ảnh giữ lại | Bbox giữ lại | Crop biển ROI giữ lại | Crop nền ROI giữ lại |
| :--- | ---: | ---: | ---: | ---: |
| val | 208 / 655 (32%) | 188 / 846 (22%) | 185 / 814 (23%) | 147 / 407 (36%) |
| test | 149 / 327 (46%) | 152 / 423 (36%) | 150 / 401 (37%) | 85 / 201 (42%) |

- **`vn_dashcam` rò rỉ gần như toàn bộ.** Trong 57 nhóm cảnh val/test:
  - 48 nhóm cùng cảnh với ảnh train;
  - 4 nhóm chưa chắc;
  - chỉ 5 nhóm sạch.
- **`roboflow_vn` cũng có rò rỉ.** Điều này khác với giả định ban đầu của Issue #25:
  - val `IMG_4110` cùng một giá long môn với train `IMG_4112`;
  - 5 nhóm khác chưa chắc, vì là cụm biển giống hệt nhau đặt lặp lại dọc cùng tuyến.
- **Tập sạch thiếu lớp.** Lớp `cam_re_trai` không còn mẫu sạch nào ở cả val lẫn test. Ở test còn thiếu thêm `vong_xuyen`, `toc_do_40`, `di_cham`; ở val thiếu thêm `cam_quay_dau`. Các lớp còn lại mỗi lớp chỉ có 1–4 nhóm cảnh, nên **số trên tập sạch dao động lớn và không thay được số trên tập đầy đủ**. Chỉ dùng để ước lượng mức lạc quan (mục 5).
- **Khớp với Issue #19.** Lớp 4 sạch còn 14 crop val và 10 crop test, đúng với kết luận đã kiểm tra độc lập ở Issue #19, mục 6.

## 2. Cách làm

### 2.1. Tìm ứng viên trùng cảnh

Công cụ: [`tools/scene_leak_candidates.py`](./tools/scene_leak_candidates.py).

Không dùng độ giống toàn ảnh (`scene_feature`), vì độ đo này bỏ sót các cặp lệch góc quay hoặc bị che một phần. Ví dụ val `1388` và train `1389` chỉ giống khoảng 0,5.

Thay vào đó, công cụ làm như sau:
1. Trích tối đa 600 điểm SIFT (RootSIFT) cho mỗi ảnh, sau khi thu ảnh về rộng 640 px.
2. Với mỗi ảnh val/test, bỏ phiếu bằng FLANN trên toàn bộ descriptor ảnh train **cùng nguồn**, lấy 8 ảnh train nhiều phiếu nhất. Không giới hạn theo số thứ tự ảnh, nên bắt được cả cảnh nằm xa nhau về số thứ tự.
3. Kiểm tra hình học từng cặp bằng ma trận cơ bản (MAGSAC) và đếm điểm khớp hợp lệ (`inliers`).
4. Gom kết quả theo nhóm cảnh của `remap_and_split.py`, bằng cách chạy lại `collect()` với `sources.yaml` hiện tại.

Kết quả với các cặp trùng đã biết từ Issue #25:
- Đều được tìm lại, với 100–340 inliers.
- Cặp `1388`/`1389` đứng hạng 1 với 206 inliers.

### 2.2. Kiểm tra bằng mắt

Đã xem **cả 107 nhóm** val/test, mỗi nhóm so với 1–2 ảnh train khớp nhất. Các nhóm chưa rõ được xem thêm:
- ảnh phóng to;
- frame train liền trước và liền sau nhóm (số thứ tự `vn_dashcam` liên tục trong một đoạn video);
- crop vùng biển, để so có phải cùng một biển vật lý hay không.

Quy tắc kết luận, ghi trong [`audit/issue25/review.csv`](./audit/issue25/review.csv), mỗi nhóm một dòng kèm ảnh train đối chiếu và ghi chú:

| Kết luận | Khi nào | Vào tập sạch? |
| :--- | :--- | :---: |
| `leak` | Thấy **cùng biển vật lý** hoặc cùng khung cảnh (cùng xe, cùng người) với một ảnh train | Không |
| `unsure` | Cùng chuyến đi hoặc cùng vị trí nhưng biển khác; hoặc cụm biển giống hệt mà không xác định được có phải cùng cột | Không |
| `clean` | Các cặp khớp nhất là cảnh khác; với `vn_dashcam` thì frame train liền trước và liền sau cũng khác vị trí | Có |

`inliers` chỉ dùng để chọn cặp cần xem, không dùng làm ngưỡng kết luận.

### 2.3. Xuất tập sạch

Công cụ: [`tools/build_clean_split.py`](./tools/build_clean_split.py).

- Chỉ nhóm `clean` vào tập sạch. Nhóm `leak` và `unsure` bị loại **cả nhóm**: mọi ảnh, mọi bbox, mọi crop ROI, kể cả crop nền.
- Nhóm val/test nào chưa có kết luận trong `review.csv` thì công cụ dừng, không tự coi là sạch.

## 3. Kết luận theo nhóm cảnh

| Split | Nguồn | Nhóm | `clean` | `leak` | `unsure` |
| :--- | :--- | ---: | ---: | ---: | ---: |
| val | `roboflow_vn` | 34 | 29 | 1 | 4 |
| val | `vn_dashcam` | 37 | 3 | 30 | 4 |
| test | `roboflow_vn` | 16 | 15 | 0 | 1 |
| test | `vn_dashcam` | 20 | 2 | 18 | 0 |

### 3.1. Rò rỉ xảy ra như thế nào ở `vn_dashcam`

Có hai cơ chế:
- **Một đoạn video liên tục bị cắt ở ranh giới nhóm.** `scene_merge` chỉ gộp hai ảnh liền kề khi độ giống ≥ 0,6. Một chỗ đứt (xe rẽ, bị che) là đủ tách đoạn video thành nhiều nhóm, rồi các nhóm này rơi vào các split khác nhau. Đây là cơ chế phổ biến nhất. Ví dụ:
  - test `0950–1010` nằm ngay giữa train `0949` và train `1012`;
  - test `0670–0679` thấy từ xa cột biển cấm đỗ + cấm rẽ trái, train `0680–0686` thấy chính cột đó ở gần.
- **Số thứ tự xen kẽ nhiều đoạn video.** Đây là trường hợp đã nêu trong Issue #25, ví dụ chuỗi xe container `2068 … 2321` bị chia vào cả 3 split.

### 3.2. Các nhóm `unsure`

| Nhóm | Lý do |
| :--- | :--- |
| test `roboflow_vn/IMG_4019` | Cụm 80/60 + biển phụ + cấm dừng đỗ giống hệt train `IMG_4028`; cụm này lặp lại dọc tuyến |
| val `roboflow_vn/IMG_4022` | Cùng tuyến dưới cầu metro với train `IMG_4020`/`IMG_4028`, có biển ĐI CHẬM cùng loại |
| val `roboflow_vn/IMG_4151` | Cụm 50 + cấm xe tải + biển phụ giờ giống hệt train `IMG_4149`, nền khác |
| val `roboflow_vn/IMG_4005` | Cùng đại lộ với train `IMG_4006` (clip kế tiếp), biển khác |
| val `roboflow_vn/IMG_4160` | Cụm biển giống train `IMG_4161`; nhóm không có bbox |
| val `vn_dashcam/2724` | Cùng chuyến và cùng nhóm người mặc áo mưa vàng với train `2655–2677`; biển `W.245a` không thấy trong train |
| val `vn_dashcam/2834` | Cùng hai người đi xe máy với train `2816–2822` ngay trước; biển không thấy trong train |
| val `vn_dashcam/1777` | Cùng vị trí với train `1822–1826` ngay sau; biển `P.123a` không có trong train |
| val `vn_dashcam/1340` | Ảnh dọc, giống tường và biển chỉ dẫn của train `1331`; nhóm không có bbox |

Nếu nhóm muốn tập sạch rộng hơn, có thể chuyển một số nhóm `unsure` sang `clean` trong `review.csv` rồi chạy lại `build_clean_split.py`. Khi đó phải ghi rõ trong báo cáo.

## 4. Tập sạch theo lớp

`nhóm` ≈ số biển vật lý độc lập, vì một nhóm thường là một biển chụp qua nhiều frame. Ô ghi `crop biển ROI sạch / đầy đủ (số nhóm sạch)`.

| ID | Lớp | val | test |
| ---: | :--- | ---: | ---: |
| 0 | `cam_di_nguoc_chieu` | 18 / 124 (4 nhóm) | 35 / 50 (3 nhóm) |
| 1 | `cam_re_trai` | **0** / 52 | **0** / 26 |
| 2 | `cam_re_phai` | 18 / 51 (1) | 21 / 27 (2) |
| 3 | `cam_quay_dau` | **0** / 45 | 18 / 22 (1) |
| 4 | `cam_xe_mo_to` | 14 / 109 (1) | 10 / 52 (1) |
| 5 | `vong_xuyen` | 18 / 18 (2) | **0** / 13 |
| 6 | `toc_do_40` | 40 / 67 (1) | **0** / 34 |
| 7 | `toc_do_50` | 23 / 86 (3) | 35 / 43 (2) |
| 8 | `toc_do_60` | 19 / 167 (3) | 31 / 83 (1) |
| 9 | `di_cham` | 35 / 95 (3) | **0** / 51 |
| 10 | `background` | 147 / 407 | 85 / 201 |

## 5. Hướng dẫn chấm lại cho `[T9]` / `[S8]`

**Định dạng file.** `clean_val.csv` và `clean_test.csv` có cột `type, path, source_image, scene_group, class_id, class_name, kind`.

| `type` | `path` tính từ | Dùng cho |
| :--- | :--- | :--- |
| `image` | `01_dataset/processed/` (ví dụ `images/test/...jpg`; nhãn ở `labels/<split>/<tên>.txt`) | YOLOv8n VR-TSD (mAP50) |
| `roi` | `01_dataset/roi_cls/`, **trùng cột `file` của `manifest.csv`**; gồm crop biển (`kind = sign`) và crop nền (`kind = other_sign`, `scene`, lớp 10) | ROI Classifier FP32 + INT8 |

**Cách lọc.** Chạy model trên val/test như cũ, rồi lọc file dự đoán theo `path` (ROI) hoặc theo tên ảnh (YOLO). Không cần tạo thư mục mới.

**Báo cáo số liệu:**
1. **Giữ nguyên checkpoint và ngưỡng** như đã đóng băng. Không chọn lại theo tập sạch.
2. **Ghi kèm tên tập** cho mọi con số: "tập đầy đủ (có rò rỉ)" hoặc "tập sạch".
3. **Macro-F1 trên tập sạch** chỉ tính trên các lớp có mẫu trong split đó (ví dụ `labels=` của `sklearn`), và ghi rõ danh sách lớp:
   - test sạch có 7 lớp: 0, 2, 3, 4, 7, 8, 10;
   - val sạch có 9 lớp: 0, 2, 4, 5, 6, 7, 8, 9, 10.
   - Để so sánh công bằng, tính thêm Macro-F1 của **tập đầy đủ trên cùng danh sách lớp đó**. Chênh lệch giữa hai số này mới là mức lạc quan do rò rỉ.
4. **Ưu tiên test sạch.** Val sạch là một phần của val, mà val đã dùng để chọn checkpoint, nên số trên val sạch vẫn hơi lạc quan.
5. **Kèm recall theo lớp và số nhóm cảnh**, vì 1–4 biển mỗi lớp cho sai số rất lớn.

## 6. Giới hạn

- Kiểm tra bằng mắt chỉ xem các cặp do SIFT đề xuất, cùng frame liền kề với `vn_dashcam`. Một nhóm `clean` vẫn có thể trùng với một ảnh train mà SIFT không đưa vào top 8.
  - Các nhóm `clean` có cặp khớp nhất 7–68 inliers, và khi xem đều là cảnh khác. Cặp 68 là biển làn 50/50 so với biển làn 60/60/60: cùng mẫu biển, khác biển.
  - Số inliers thấp **không** chứng minh là sạch. Một số nhóm `leak` chỉ có 7–40 inliers, như `0499`, `0488`, `1294`, `2046`. Các nhóm này được phát hiện nhờ xem frame liền kề và xem bằng mắt.
  - `roboflow_vn` không có số thứ tự liên tục giữa các clip, nên chỉ dựa vào cặp SIFT.
- Rò rỉ giữa val và test không được xét, vì không ảnh hưởng tới việc đánh giá so với train.
- Ranh giới `leak` / `unsure` là đánh giá của người xem, đã ghi lý do cho từng nhóm trong `review.csv` để nhóm rà lại.
- Sửa tận gốc (gom nhóm toàn cục rồi chia lại, tức Dataset v4) vẫn là phương án C ở Hướng phát triển. `scene_leak_candidates.py` dùng lại được cho bước đó.

## 7. Tái lập

Chạy từ thư mục gốc repo. Ảnh ghép và cache nên để ngoài repo.

```bash
# 1. Tìm ứng viên (khoảng 7 phút lần đầu, sau đó dùng cache)
python 01_dataset/tools/scene_leak_candidates.py --out 01_dataset/audit/issue25 \
    --cache <thư mục tạm>/sift_cache --sheets <thư mục tạm>/issue25_sheets
# 2. Sau khi ghi kết luận vào review.csv
python 01_dataset/tools/build_clean_split.py --review 01_dataset/audit/issue25/review.csv \
    --out 01_dataset/audit/issue25
```

- `candidates.csv` (1,2 MB) không đưa lên git; sinh lại bằng bước 1.
- Kiểm thử: `python -m pytest 01_dataset/tests` (43 passed).
