# Báo cáo phân bố Dataset 10 lớp - CE340

> Sinh tự động bởi `01_dataset/remap_and_split.py`. Ảnh lưu trên Drive/Roboflow, không đưa lên GitHub.

* **Thư mục dataset:** `01_dataset/processed`
* **Tỉ lệ chia (theo nhóm chống rò rỉ frame):** 70% / 20% / 10% - seed `42`
* **Tổng:** `3275` ảnh, `4177` biển, `349` nhóm

## 1. Số ảnh theo split

| Split | Ảnh | Tỉ lệ thực | Nhóm | Ảnh nền (không biển) |
| :--- | ---: | ---: | ---: | ---: |
| train | 2293 | 70.0% | 242 | 241 |
| val | 655 | 20.0% | 71 | 64 |
| test | 327 | 10.0% | 36 | 22 |

## 2. Số biển báo theo lớp

`bbox_w` = trung vị bề rộng bbox / bề rộng ảnh; nhân với `imgsz` (160/320) để ước lượng số pixel của biển khi đưa vào model.

| ID | Lớp | Train | Val | Test | Tổng | bbox_w | ≈px @160 |
| ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | `cam_di_nguoc_chieu` | 496 | 141 | 70 | 707 | 0.016 | 2 |
| 1 | `cam_re_trai` | 182 | 52 | 26 | 260 | 0.042 | 7 |
| 2 | `cam_re_phai` | 188 | 56 | 27 | 271 | 0.046 | 7 |
| 3 | `cam_quay_dau` | 108 | 45 | 22 | 175 | 0.052 | 8 |
| 4 | `cam_xe_mo_to` | 386 | 109 | 54 | 549 | 0.033 | 5 |
| 5 | `vong_xuyen` | 65 | 18 | 13 | 96 | 0.073 | 12 |
| 6 | `toc_do_40` | 245 | 70 | 34 | 349 | 0.040 | 6 |
| 7 | `toc_do_50` | 286 | 86 | 43 | 415 | 0.045 | 7 |
| 8 | `toc_do_60` | 592 | 167 | 83 | 842 | 0.036 | 6 |
| 9 | `di_cham` | 360 | 102 | 51 | 513 | 0.043 | 7 |

## 3. Theo nguồn dữ liệu

### `roboflow_vn`

* Ảnh đọc được: `3680` - giữ `1175` (trong đó `214` ảnh nền), trùng lặp bị loại `0`
* Gộp cảnh liền kề giống nhau (`scene_merge`): `172` lần; nhãn sửa tay (`label_overrides`): `1241` biển
* Ảnh bị loại do chứa lớp chưa tách nhãn (`exclude_if_present`): `P.127_unknown`: 132 ảnh, `P.127_mixed`: 22 ảnh
* Ánh xạ: `P.102 -> cam_di_nguoc_chieu`: 237, `P.104 -> cam_xe_mo_to`: 39, `P.123a -> cam_re_trai`: 13, `P.123b -> cam_re_phai`: 85, `P.124a -> cam_quay_dau`: 70, `P.127_40 -> toc_do_40`: 74, `P.127_50 -> toc_do_50`: 226, `P.127_60 -> toc_do_60`: 383, `P.245a -> di_cham`: 1, `R.303 -> vong_xuyen`: 53, `W.245a -> di_cham`: 140
* Lớp nguồn bị bỏ (không thuộc 10 lớp): `P.130`: 701, `P.131a`: 684, `W.224`: 256, `R.302a`: 221, `W.207b`: 204, `P.127_80`: 179, `P.117`: 138, `P.106b`: 110, `W.201a`: 104, `P.103c`: 84, `P.106a`: 83, `S.509a`: 72, `R.434`: 70, `W.225`: 68, `W.207a`: 60, `W.207c`: 60, `R.407a`: 57, `W.201b`: 55, `P.103a`: 52, `W.205a`: 48, `W.205d`: 47, `R.409`: 40, `R.302b`: 31, `W.202a`: 31, `W.210`: 30, `W.202b`: 29, `W.208`: 29, `W.203b`: 23, `R.301c`: 23, `W.203c`: 22, `P.127_30`: 22, `W.233`: 21, `DP.135`: 19, `R.301d`: 18, `W.209`: 18, `W.227`: 18, `R.301e`: 16, `P.107a`: 15, `P.137`: 15, `P.112`: 14, `P.115`: 13, `P.124c`: 12, `P.103b`: 11, `R.425`: 8, `W.219`: 7, `P.124b`: 7, `W.205b`: 5, `P.128`: 4, `W.221b`: 2, `P.125`: 2, `W.235`: 1

### `vn_dashcam`

* Ảnh đọc được: `3216` - giữ `2100` (trong đó `113` ảnh nền), trùng lặp bị loại `0`
* Gộp cảnh liền kề giống nhau (`scene_merge`): `2981` lần; nhãn sửa tay (`label_overrides`): `0` biển
* Ảnh bị loại do chứa lớp chưa tách nhãn (`exclude_if_present`): -
* Ánh xạ: `P.102 -> cam_di_nguoc_chieu`: 470, `P.104 -> cam_xe_mo_to`: 45, `P.111 -> cam_xe_mo_to`: 465, `P.123a -> cam_re_trai`: 247, `P.123b -> cam_re_phai`: 186, `P.124a* -> cam_quay_dau`: 105, `P.127*40 -> toc_do_40`: 275, `P.127*50 -> toc_do_50`: 189, `P.127*60 -> toc_do_60`: 459, `R.303 -> vong_xuyen`: 43, `W.245a -> di_cham`: 372
* Lớp nguồn bị bỏ (không thuộc 10 lớp): `P.130`: 1071, `R.302a`: 454, `P.131a`: 435, `W.224`: 312, `R.415a`: 280, `W.207`: 256, `P.124c`: 221, `P.107`: 214, `I.434a`: 213, `P.127*80`: 210, `I.407a`: 195, `W.201a`: 182, `S.505a*Xe tải`: 138, `W.221b`: 131, `W.201b`: 121, `P.137`: 87, `P.106a*Xe tải`: 85, `B.8a`: 82, `W.246a`: 80, `P.139`: 75, `P.117*`: 73, `P.129`: 56, `P.103a`: 52, `W.205b`: 47, `W.210`: 41, `Camera`: 38, `W.225`: 36, `W.205a`: 33, `W.203c`: 29, `P.124d`: 29, `W.239b*`: 27, `S.505a*Xe tải và công`: 27, `I.409`: 26, `S.505a*Xe máy`: 25, `W.205c`: 22, `R.301e`: 21, `W.202b`: 19, `P.124b1`: 16, `W.203b`: 11, `W.246c`: 5, `W.233`: 3

## 4. Cảnh báo

* **Rò rỉ cảnh giữa `train` và `val`/`test` (kiểm định hậu kỳ — Issue #25):** Bộ lọc `scene_merge: 0.6` ban đầu để lọt rò rỉ cảnh, chủ yếu ở nguồn `vn_dashcam` (30/37 nhóm val và 18/20 nhóm test trùng cảnh với `train`). Khi đánh giá công bằng cần lọc theo [`audit/issue25/clean_val.csv`](./audit/issue25/clean_val.csv) và [`audit/issue25/clean_test.csv`](./audit/issue25/clean_test.csv) (chi tiết tại [`audit/issue25/summary.md`](./audit/issue25/summary.md)).
* **Mất cân bằng nguồn nội bộ lớp 4 (`cam_xe_mo_to`):** 465/549 biển là `P.111` (100% mẫu `P.111` ở val/test rơi vào nhóm trùng cảnh), chỉ 84 biển là `P.104` (tập sạch chỉ còn `P.104`). Chi tiết tại [`audit/class4/summary.md`](./audit/class4/summary.md).
* **Giới hạn kích thước biển ở độ phân giải nhỏ (`imgsz = 160`):** Trung vị bề rộng 8/10 lớp chỉ còn 2–8 px, không khả thi cho detector một giai đoạn full-frame; do đó triển khai chính trên ESP32-S3 chuyển sang kiến trúc ROI Classifier `128×128` (xem [`classes.yaml`](./classes.yaml)).
