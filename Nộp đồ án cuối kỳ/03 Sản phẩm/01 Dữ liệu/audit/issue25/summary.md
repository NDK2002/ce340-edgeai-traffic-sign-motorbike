# Tập val/test sạch (loại nhóm trùng cảnh)

> Sinh tự động bởi `01_dataset/tools/build_clean_split.py` từ kết luận kiểm tra bằng mắt toàn bộ 107 nhóm trong `01_dataset/audit/issue25/review.csv`. Tập sạch = các nhóm cảnh val/test có `verdict = clean`; nhóm `leak` và `unsure` bị loại cả nhóm.
> **Lưu ý về cột `best_inliers` trong `groups.csv`/`review.csv`:** Số điểm SIFT khớp chỉ dùng để xếp hạng ứng viên cần kiểm tra trực quan, **không dùng làm ngưỡng tự động**; một số nhóm `clean` vẫn có `best_inliers` cao (26–68 điểm) do khớp các chi tiết cố định/lặp lại ngoài biển báo, đã xác minh bằng mắt là cảnh khác.

## 1. Kết luận theo nhóm cảnh

| Split | Nguồn | Nhóm | `clean` | `leak` | `unsure` |
| :--- | :--- | ---: | ---: | ---: | ---: |
| val | `roboflow_vn` | 34 | 29 | 1 | 4 |
| val | `vn_dashcam` | 37 | 3 | 30 | 4 |
| test | `roboflow_vn` | 16 | 15 | 0 | 1 |
| test | `vn_dashcam` | 20 | 2 | 18 | 0 |

## 2. Quy mô tập đầy đủ và tập sạch

| Split | Ảnh | Nhóm cảnh | Bbox | Crop biển ROI | Crop nền ROI |
| :--- | ---: | ---: | ---: | ---: | ---: |
| val | 208 / 655 (32%) | 32 / 71 (45%) | 188 / 846 (22%) | 185 / 814 (23%) | 147 / 407 (36%) |
| test | 149 / 327 (46%) | 17 / 36 (47%) | 152 / 423 (36%) | 150 / 401 (37%) | 85 / 201 (42%) |

Ô ghi `sạch / đầy đủ (tỷ lệ giữ lại)`. Ở mục 3, `Nhóm cảnh` = số nhóm cảnh có chứa lớp đó, xấp xỉ số biển vật lý độc lập (một nhóm thường là một biển chụp qua nhiều frame).

## 3.1. Theo lớp - val

| ID | Lớp | Nhóm cảnh | Ảnh | Bbox | Crop biển ROI |
| ---: | :--- | ---: | ---: | ---: | ---: |
| 0 | `cam_di_nguoc_chieu` | 4 / 10 | 15 / 138 (11%) | 18 / 141 (13%) | 18 / 124 (15%) |
| 1 | `cam_re_trai` **(< 10 crop)** | 0 / 3 | 0 / 52 (0%) | 0 / 52 (0%) | 0 / 52 (0%) |
| 2 | `cam_re_phai` | 1 / 4 | 18 / 56 (32%) | 18 / 56 (32%) | 18 / 51 (35%) |
| 3 | `cam_quay_dau` **(< 10 crop)** | 0 / 1 | 0 / 45 (0%) | 0 / 45 (0%) | 0 / 45 (0%) |
| 4 | `cam_xe_mo_to` | 1 / 12 | 14 / 109 (13%) | 14 / 109 (13%) | 14 / 109 (13%) |
| 5 | `vong_xuyen` | 2 / 2 | 18 / 18 (100%) | 18 / 18 (100%) | 18 / 18 (100%) |
| 6 | `toc_do_40` | 1 / 6 | 43 / 70 (61%) | 43 / 70 (61%) | 40 / 67 (60%) |
| 7 | `toc_do_50` | 3 / 6 | 14 / 59 (24%) | 23 / 86 (27%) | 23 / 86 (27%) |
| 8 | `toc_do_60` | 3 / 13 | 19 / 135 (14%) | 19 / 167 (11%) | 19 / 167 (11%) |
| 9 | `di_cham` | 3 / 7 | 35 / 102 (34%) | 35 / 102 (34%) | 35 / 95 (37%) |

Crop nền ROI (sạch / đầy đủ): `other_sign` 98 / 204, `scene` 49 / 203.

## 3.2. Theo lớp - test

| ID | Lớp | Nhóm cảnh | Ảnh | Bbox | Crop biển ROI |
| ---: | :--- | ---: | ---: | ---: | ---: |
| 0 | `cam_di_nguoc_chieu` | 3 / 7 | 35 / 70 (50%) | 35 / 70 (50%) | 35 / 50 (70%) |
| 1 | `cam_re_trai` **(< 10 crop)** | 0 / 3 | 0 / 26 (0%) | 0 / 26 (0%) | 0 / 26 (0%) |
| 2 | `cam_re_phai` | 2 / 3 | 21 / 27 (78%) | 21 / 27 (78%) | 21 / 27 (78%) |
| 3 | `cam_quay_dau` | 1 / 2 | 18 / 22 (82%) | 18 / 22 (82%) | 18 / 22 (82%) |
| 4 | `cam_xe_mo_to` | 1 / 8 | 12 / 54 (22%) | 12 / 54 (22%) | 10 / 52 (19%) |
| 5 | `vong_xuyen` **(< 10 crop)** | 0 / 1 | 0 / 13 (0%) | 0 / 13 (0%) | 0 / 13 (0%) |
| 6 | `toc_do_40` **(< 10 crop)** | 0 / 3 | 0 / 34 (0%) | 0 / 34 (0%) | 0 / 34 (0%) |
| 7 | `toc_do_50` | 2 / 3 | 35 / 43 (81%) | 35 / 43 (81%) | 35 / 43 (81%) |
| 8 | `toc_do_60` | 1 / 6 | 31 / 81 (38%) | 31 / 83 (37%) | 31 / 83 (37%) |
| 9 | `di_cham` **(< 10 crop)** | 0 / 3 | 0 / 51 (0%) | 0 / 51 (0%) | 0 / 51 (0%) |

Crop nền ROI (sạch / đầy đủ): `other_sign` 41 / 101, `scene` 44 / 100.

## 4. Nhóm bị loại

| Split | Nhóm cảnh | Kết luận | Ảnh | Nhóm train trùng | Ghi chú |
| :--- | :--- | :--- | ---: | :--- | :--- |
| test | `roboflow_vn:roboflow_vn/IMG_4019` | unsure | 10 | `roboflow_vn:roboflow_vn/IMG_4028` | Cụm biển 80/60 + biển phụ + cấm dừng đỗ giống hệt train IMG_4028; cụm này lặp lại dọc tuyến, không xác định được có phải cùng cột |
| test | `vn_dashcam:vn_dashcam/0499` | leak | 1 | `vn_dashcam:vn_dashcam/0501` | Cùng cột biển cảnh báo và cùng xe buýt đỏ với train 0501 |
| test | `vn_dashcam:vn_dashcam/0530` | leak | 10 | `vn_dashcam:vn_dashcam/0508` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| test | `vn_dashcam:vn_dashcam/0670` | leak | 10 | `vn_dashcam:vn_dashcam/0680` | Biển cấm đỗ + cấm rẽ trái trên cột xanh ở test 0670-0679 chính là biển ở train 0680-0686 |
| test | `vn_dashcam:vn_dashcam/0751` | leak | 22 | `vn_dashcam:vn_dashcam/0793` | Cùng cổng/cột cờ và biển P.111 với train 0793-0799; cùng xe chở hàng phủ bạt xanh |
| test | `vn_dashcam:vn_dashcam/0910` | leak | 10 | `vn_dashcam:vn_dashcam/0862` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| test | `vn_dashcam:vn_dashcam/0920` | leak | 2 | `vn_dashcam:vn_dashcam/0923` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| test | `vn_dashcam:vn_dashcam/0950` | leak | 51 | `vn_dashcam:vn_dashcam/1012` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| test | `vn_dashcam:vn_dashcam/1300` | leak | 19 | `vn_dashcam:vn_dashcam/1222` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| test | `vn_dashcam:vn_dashcam/1537` | leak | 10 | `vn_dashcam:vn_dashcam/1622` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| test | `vn_dashcam:vn_dashcam/2046` | leak | 5 | `vn_dashcam:vn_dashcam/2043` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| test | `vn_dashcam:vn_dashcam/2051` | leak | 6 | `vn_dashcam:vn_dashcam/2015` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| test | `vn_dashcam:vn_dashcam/2104` | leak | 7 | `vn_dashcam:vn_dashcam/2093` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| test | `vn_dashcam:vn_dashcam/2112` | leak | 1 | `vn_dashcam:vn_dashcam/2122` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| test | `vn_dashcam:vn_dashcam/2144` | leak | 1 | `vn_dashcam:vn_dashcam/2155` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| test | `vn_dashcam:vn_dashcam/2177` | leak | 1 | `vn_dashcam:vn_dashcam/2165` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| test | `vn_dashcam:vn_dashcam/2188` | leak | 10 | `vn_dashcam:vn_dashcam/2178` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| test | `vn_dashcam:vn_dashcam/2310` | leak | 1 | `vn_dashcam:vn_dashcam/2321` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| test | `vn_dashcam:vn_dashcam/2487` | leak | 1 | `vn_dashcam:vn_dashcam/2479` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| val | `roboflow_vn:roboflow_vn/IMG_4005` | unsure | 21 | `roboflow_vn:roboflow_vn/IMG_4006` | Cùng đại lộ (hàng rào xanh, vỉa hè) với train IMG_4006 (clip kế tiếp); biển trong hai clip khác nhau |
| val | `roboflow_vn:roboflow_vn/IMG_4022` | unsure | 49 | `roboflow_vn:roboflow_vn/IMG_4020` | Cùng tuyến đường dưới cầu metro với train IMG_4020/IMG_4028, có biển ĐI CHẬM cùng loại; không xác định được có phải cùng biển |
| val | `roboflow_vn:roboflow_vn/IMG_4110` | leak | 25 | `roboflow_vn:roboflow_vn/IMG_4112` | Cùng một giá long môn (biển làn xe, 80/60, 50) với train IMG_4112 |
| val | `roboflow_vn:roboflow_vn/IMG_4151` | unsure | 8 | `roboflow_vn:roboflow_vn/IMG_4149` | Cụm 50 + cấm xe tải + biển phụ giờ giống hệt train IMG_4149 (clip kế bên); nền khác nhau, có thể là cột lặp lại |
| val | `roboflow_vn:roboflow_vn/IMG_4160` | unsure | 3 | `roboflow_vn:roboflow_vn/IMG_4161` | Cụm cấm dừng đỗ + cấm xe máy + biển CẤM giống train IMG_4161 (clip kế tiếp); không có bbox |
| val | `vn_dashcam:vn_dashcam/0488` | leak | 1 | `vn_dashcam:vn_dashcam/0501` | Cùng xe buýt đỏ, cùng cột biển cảnh báo với train 0501 |
| val | `vn_dashcam:vn_dashcam/0491` | leak | 1 | `vn_dashcam:vn_dashcam/0501` | Cùng xe buýt đỏ, cùng cột biển cảnh báo với train 0501 |
| val | `vn_dashcam:vn_dashcam/0507` | leak | 1 | `vn_dashcam:vn_dashcam/0508` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| val | `vn_dashcam:vn_dashcam/0741` | leak | 10 | `vn_dashcam:vn_dashcam/0720` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| val | `vn_dashcam:vn_dashcam/0773` | leak | 20 | `vn_dashcam:vn_dashcam/0793` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| val | `vn_dashcam:vn_dashcam/0807` | leak | 10 | `vn_dashcam:vn_dashcam/0797` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| val | `vn_dashcam:vn_dashcam/0836` | leak | 4 | `vn_dashcam:vn_dashcam/0720` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| val | `vn_dashcam:vn_dashcam/0922` | leak | 1 | `vn_dashcam:vn_dashcam/0923` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| val | `vn_dashcam:vn_dashcam/1011` | leak | 1 | `vn_dashcam:vn_dashcam/1012` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| val | `vn_dashcam:vn_dashcam/1291` | leak | 1 | `vn_dashcam:vn_dashcam/1274` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| val | `vn_dashcam:vn_dashcam/1294` | leak | 3 | `vn_dashcam:vn_dashcam/1293` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| val | `vn_dashcam:vn_dashcam/1340` | unsure | 1 | `vn_dashcam:vn_dashcam/1222` | Ảnh dọc, cùng kiểu tường và biển chỉ dẫn với train 1331 (ảnh xoay); không có bbox |
| val | `vn_dashcam:vn_dashcam/1383` | leak | 5 | `vn_dashcam:vn_dashcam/1365` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| val | `vn_dashcam:vn_dashcam/1388` | leak | 1 | `vn_dashcam:vn_dashcam/1389` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| val | `vn_dashcam:vn_dashcam/1461` | leak | 8 | `vn_dashcam:vn_dashcam/1450` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| val | `vn_dashcam:vn_dashcam/1469` | leak | 1 | `vn_dashcam:vn_dashcam/1470` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| val | `vn_dashcam:vn_dashcam/1681` | leak | 22 | `vn_dashcam:vn_dashcam/1622` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| val | `vn_dashcam:vn_dashcam/1777` | unsure | 43 | `vn_dashcam:vn_dashcam/2533` | Cùng vị trí (khung trang trí trắng, quán ven đường) với train 1822-1826 ngay sau; biển P.123a của nhóm không có trong train |
| val | `vn_dashcam:vn_dashcam/1853` | leak | 1 | `vn_dashcam:vn_dashcam/1820` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| val | `vn_dashcam:vn_dashcam/1860` | leak | 17 | `vn_dashcam:vn_dashcam/1915` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| val | `vn_dashcam:vn_dashcam/1952` | leak | 32 | `vn_dashcam:vn_dashcam/1915` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| val | `vn_dashcam:vn_dashcam/2032` | leak | 10 | `vn_dashcam:vn_dashcam/2043` | Biển 40 bên bờ sông ở cuối nhóm (2042) là biển 40 của train 2043 |
| val | `vn_dashcam:vn_dashcam/2044` | leak | 2 | `vn_dashcam:vn_dashcam/2043` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| val | `vn_dashcam:vn_dashcam/2068` | leak | 3 | `vn_dashcam:vn_dashcam/2081` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| val | `vn_dashcam:vn_dashcam/2103` | leak | 1 | `vn_dashcam:vn_dashcam/2092` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| val | `vn_dashcam:vn_dashcam/2133` | leak | 1 | `vn_dashcam:vn_dashcam/2122` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| val | `vn_dashcam:vn_dashcam/2166` | leak | 10 | `vn_dashcam:vn_dashcam/2178` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| val | `vn_dashcam:vn_dashcam/2176` | leak | 1 | `vn_dashcam:vn_dashcam/2259` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| val | `vn_dashcam:vn_dashcam/2187` | leak | 1 | `vn_dashcam:vn_dashcam/2198` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| val | `vn_dashcam:vn_dashcam/2221` | leak | 10 | `vn_dashcam:vn_dashcam/2210` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| val | `vn_dashcam:vn_dashcam/2678` | leak | 10 | `vn_dashcam:vn_dashcam/2637` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| val | `vn_dashcam:vn_dashcam/2688` | leak | 33 | `vn_dashcam:vn_dashcam/2637` | Gần như cùng khung hình với ảnh train (cùng biển, cùng xe/người) |
| val | `vn_dashcam:vn_dashcam/2724` | unsure | 26 | `vn_dashcam:vn_dashcam/2637` | Cùng chuyến đi và cùng nhóm người mặc áo mưa vàng với train 2655-2677, vài giây sau; biển W.245a của nhóm không thấy trong train |
| val | `vn_dashcam:vn_dashcam/2834` | unsure | 49 | `vn_dashcam:vn_dashcam/2793` | Cùng hai người đi xe máy (áo sọc, thùng hồng) với train 2816-2822 ngay trước đó; biển ở trạm xe buýt không thấy trong train |
