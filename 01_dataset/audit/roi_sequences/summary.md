# Chuỗi biển trong ROI Crop theo lớp và split ([K5]-3)

> Sinh tự động bởi `01_dataset/tools/roi_sign_sequences.py`. `chuỗi` = các crop cùng lớp từ cùng một clip (`roboflow_vn`) hoặc từ các ảnh có số thứ tự liền nhau (`vn_dashcam`). Đây là heuristic, không phải số biển vật lý đã kiểm tra bằng mắt.

## 1. Theo lớp

Cột `chuỗi lớn nhất` = tỷ lệ crop của lớp nằm trong chuỗi đông nhất. `có lớp khác` = số crop mà ảnh nguồn còn chứa biển thuộc lớp khác trong 10 lớp.

| Split | ID | Lớp | Crop | Chuỗi | Chuỗi lớn nhất | Trung vị rộng (px) | Có lớp khác |
| :--- | ---: | :--- | ---: | ---: | ---: | ---: | ---: |
| val | 0 | `cam_di_nguoc_chieu` | 124 | 8 | 49/124 (40%) | 35 | 62 |
| val | 1 | `cam_re_trai` | 52 | 2 | 43/52 (83%) | 49 | 0 |
| val | 2 | `cam_re_phai` | 51 | 4 | 19/51 (37%) | 88 | 14 |
| val | 3 | `cam_quay_dau` | 45 | 1 | 45/45 (100%) | 41 | 45 |
| val | 4 | `cam_xe_mo_to` | 109 | 12 | 23/109 (21%) | 49 | 26 |
| val | 5 | `vong_xuyen` | 18 | 2 | 17/18 (94%) | 111 | 0 |
| val | 6 | `toc_do_40` | 67 | 4 | 40/67 (60%) | 32 | 11 |
| val | 7 | `toc_do_50` | 86 | 6 | 43/86 (50%) | 37 | 65 |
| val | 8 | `toc_do_60` | 167 | 14 | 48/167 (29%) | 32 | 124 |
| val | 9 | `di_cham` | 95 | 7 | 27/95 (28%) | 50 | 37 |
| test | 0 | `cam_di_nguoc_chieu` | 50 | 8 | 26/50 (52%) | 22 | 16 |
| test | 1 | `cam_re_trai` | 26 | 3 | 10/26 (38%) | 25 | 4 |
| test | 2 | `cam_re_phai` | 27 | 3 | 16/27 (59%) | 38 | 16 |
| test | 3 | `cam_quay_dau` | 22 | 2 | 18/22 (82%) | 56 | 9 |
| test | 4 | `cam_xe_mo_to` | 52 | 7 | 22/52 (42%) | 25 | 30 |
| test | 5 | `vong_xuyen` | 13 | 1 | 13/13 (100%) | 52 | 0 |
| test | 6 | `toc_do_40` | 34 | 3 | 22/34 (65%) | 40 | 29 |
| test | 7 | `toc_do_50` | 43 | 3 | 29/43 (67%) | 30 | 20 |
| test | 8 | `toc_do_60` | 83 | 6 | 31/83 (37%) | 37 | 39 |
| test | 9 | `di_cham` | 51 | 3 | 44/51 (86%) | 25 | 6 |

## 2. Danh sách chuỗi

| Chuỗi | Lớp | Nguồn | Ảnh đầu → cuối | Crop | Rộng (px) min–max | Lớp khác trong ảnh |
| :--- | :--- | :--- | :--- | ---: | :--- | :--- |
| `00-val-01` | `cam_di_nguoc_chieu` | `roboflow_vn` | `IMG_4005-MOV_out0031` → `IMG_4005-MOV_out0058` | 14 | 6–32 | — |
| `00-val-02` | `cam_di_nguoc_chieu` | `roboflow_vn` | `IMG_4048-MOV_out0007` → `IMG_4048-MOV_out0018` | 7 | 47–52 | — |
| `00-val-03` | `cam_di_nguoc_chieu` | `roboflow_vn` | `IMG_4054-MOV_out0013` → `IMG_4054-MOV_out0020` | 6 | 22–32 | — |
| `00-val-04` | `cam_di_nguoc_chieu` | `roboflow_vn` | `IMG_4145-MOV_out0002` → `IMG_4145-MOV_out0007` | 3 | 18–21 | — |
| `00-val-05` | `cam_di_nguoc_chieu` | `roboflow_vn` | `IMG_4182-MOV_out0001` → `IMG_4182-MOV_out0003` | 2 | 102–122 | — |
| `00-val-06` | `cam_di_nguoc_chieu` | `vn_dashcam` | `2172` → `2172` | 1 | 12–12 | `toc_do_60` |
| `00-val-07` | `cam_di_nguoc_chieu` | `vn_dashcam` | `2678` → `2719` | 42 | 30–116 | `toc_do_60` |
| `00-val-08` | `cam_di_nguoc_chieu` | `vn_dashcam` | `2834` → `2882` | 49 | 21–40 | `cam_quay_dau` |
| `01-val-01` | `cam_re_trai` | `vn_dashcam` | `1461` → `1469` | 9 | 73–82 | — |
| `01-val-02` | `cam_re_trai` | `vn_dashcam` | `1777` → `1819` | 43 | 25–115 | — |
| `02-val-01` | `cam_re_phai` | `roboflow_vn` | `IMG_4022-MOV_out0001` → `IMG_4022-MOV_out0190` | 19 | 8–99 | `di_cham` |
| `02-val-02` | `cam_re_phai` | `vn_dashcam` | `0741` → `0750` | 10 | 75–106 | — |
| `02-val-03` | `cam_re_phai` | `vn_dashcam` | `0836` → `0839` | 4 | 50–120 | — |
| `02-val-04` | `cam_re_phai` | `vn_dashcam` | `3166` → `3183` | 18 | 105–204 | — |
| `03-val-01` | `cam_quay_dau` | `vn_dashcam` | `2834` → `2878` | 45 | 34–239 | `cam_di_nguoc_chieu` |
| `04-val-01` | `cam_xe_mo_to` | `roboflow_vn` | `IMG_4014-MOV_out0001` → `IMG_4014-MOV_out0033` | 14 | 14–62 | — |
| `04-val-02` | `cam_xe_mo_to` | `vn_dashcam` | `0773` → `0792` | 20 | 26–38 | `toc_do_40`, `toc_do_60` |
| `04-val-03` | `cam_xe_mo_to` | `vn_dashcam` | `0807` → `0816` | 10 | 66–127 | — |
| `04-val-04` | `cam_xe_mo_to` | `vn_dashcam` | `1383` → `1388` | 6 | 14–16 | — |
| `04-val-05` | `cam_xe_mo_to` | `vn_dashcam` | `1681` → `1702` | 22 | 32–58 | `toc_do_50`, `toc_do_60` |
| `04-val-06` | `cam_xe_mo_to` | `vn_dashcam` | `1953` → `1959` | 7 | 46–54 | — |
| `04-val-07` | `cam_xe_mo_to` | `vn_dashcam` | `1963` → `1985` | 23 | 59–129 | — |
| `04-val-08` | `cam_xe_mo_to` | `vn_dashcam` | `2068` → `2070` | 3 | 33–43 | — |
| `04-val-09` | `cam_xe_mo_to` | `vn_dashcam` | `2103` → `2103` | 1 | 50–50 | — |
| `04-val-10` | `cam_xe_mo_to` | `vn_dashcam` | `2133` → `2133` | 1 | 55–55 | — |
| `04-val-11` | `cam_xe_mo_to` | `vn_dashcam` | `2176` → `2176` | 1 | 36–36 | — |
| `04-val-12` | `cam_xe_mo_to` | `vn_dashcam` | `2187` → `2187` | 1 | 69–69 | — |
| `05-val-01` | `vong_xuyen` | `roboflow_vn` | `IMG_4061-MOV_out0003` → `IMG_4061-MOV_out0003` | 1 | 24–24 | — |
| `05-val-02` | `vong_xuyen` | `roboflow_vn` | `IMG_4225-MOV_out0001` → `IMG_4225-MOV_out0039` | 17 | 42–394 | — |
| `06-val-01` | `toc_do_40` | `vn_dashcam` | `0554` → `0593` | 40 | 12–132 | — |
| `06-val-02` | `toc_do_40` | `vn_dashcam` | `0773` → `0785` | 11 | 50–72 | `cam_xe_mo_to`, `toc_do_60` |
| `06-val-03` | `toc_do_40` | `vn_dashcam` | `1291` → `1296` | 4 | 63–196 | — |
| `06-val-04` | `toc_do_40` | `vn_dashcam` | `2033` → `2045` | 12 | 25–67 | — |
| `07-val-01` | `toc_do_50` | `roboflow_vn` | `IMG_4051-MOV_out0027` → `IMG_4051-MOV_out0036` | 6 | 12–15 | `di_cham` |
| `07-val-02` | `toc_do_50` | `roboflow_vn` | `IMG_4054-MOV_out0001` → `IMG_4054-MOV_out0036` | 11 | 16–34 | `toc_do_60` |
| `07-val-03` | `toc_do_50` | `roboflow_vn` | `IMG_4055-MOV_out0005` → `IMG_4055-MOV_out0010` | 6 | 72–85 | — |
| `07-val-04` | `toc_do_50` | `roboflow_vn` | `IMG_4110-MOV_out0002` → `IMG_4110-MOV_out0042` | 43 | 33–64 | `toc_do_60` |
| `07-val-05` | `toc_do_50` | `roboflow_vn` | `IMG_4151-MOV_out0001` → `IMG_4151-MOV_out0018` | 8 | 29–74 | — |
| `07-val-06` | `toc_do_50` | `vn_dashcam` | `1681` → `1692` | 12 | 25–37 | `cam_xe_mo_to`, `toc_do_60` |
| `08-val-01` | `toc_do_60` | `roboflow_vn` | `IMG_4022-MOV_out0034` → `IMG_4022-MOV_out0223` | 18 | 12–101 | `di_cham` |
| `08-val-02` | `toc_do_60` | `roboflow_vn` | `IMG_4025-MOV_out0003` → `IMG_4025-MOV_out0009` | 5 | 30–62 | — |
| `08-val-03` | `toc_do_60` | `roboflow_vn` | `IMG_4054-MOV_out0001` → `IMG_4054-MOV_out0025` | 5 | 19–29 | `toc_do_50` |
| `08-val-04` | `toc_do_60` | `roboflow_vn` | `IMG_4110-MOV_out0002` → `IMG_4110-MOV_out0041` | 24 | 42–78 | `toc_do_50` |
| `08-val-05` | `toc_do_60` | `roboflow_vn` | `IMG_4159-MOV_out0001` → `IMG_4159-MOV_out0013` | 9 | 31–50 | — |
| `08-val-06` | `toc_do_60` | `vn_dashcam` | `0773` → `0785` | 11 | 49–74 | `cam_xe_mo_to`, `toc_do_40` |
| `08-val-07` | `toc_do_60` | `vn_dashcam` | `1681` → `1695` | 15 | 30–39 | `cam_xe_mo_to`, `toc_do_50` |
| `08-val-08` | `toc_do_60` | `vn_dashcam` | `1889` → `1889` | 1 | 24–24 | — |
| `08-val-09` | `toc_do_60` | `vn_dashcam` | `1895` → `1895` | 1 | 33–33 | — |
| `08-val-10` | `toc_do_60` | `vn_dashcam` | `1903` → `1913` | 9 | 27–31 | — |
| `08-val-11` | `toc_do_60` | `vn_dashcam` | `1952` → `1952` | 1 | 39–39 | — |
| `08-val-12` | `toc_do_60` | `vn_dashcam` | `2166` → `2175` | 10 | 19–23 | `cam_di_nguoc_chieu` |
| `08-val-13` | `toc_do_60` | `vn_dashcam` | `2221` → `2230` | 10 | 37–41 | `di_cham` |
| `08-val-14` | `toc_do_60` | `vn_dashcam` | `2678` → `2693` | 48 | 22–35 | `cam_di_nguoc_chieu` |
| `09-val-01` | `di_cham` | `roboflow_vn` | `IMG_4022-MOV_out0001` → `IMG_4022-MOV_out0188` | 27 | 8–130 | `cam_re_phai`, `toc_do_60` |
| `09-val-02` | `di_cham` | `roboflow_vn` | `IMG_4051-MOV_out0002` → `IMG_4051-MOV_out0052` | 20 | 14–122 | `toc_do_50` |
| `09-val-03` | `di_cham` | `roboflow_vn` | `IMG_4130-MOV_out0016` → `IMG_4130-MOV_out0026` | 9 | 48–137 | — |
| `09-val-04` | `di_cham` | `vn_dashcam` | `0922` → `0922` | 1 | 54–54 | — |
| `09-val-05` | `di_cham` | `vn_dashcam` | `1750` → `1755` | 6 | 43–45 | — |
| `09-val-06` | `di_cham` | `vn_dashcam` | `2221` → `2230` | 10 | 30–43 | `toc_do_60` |
| `09-val-07` | `di_cham` | `vn_dashcam` | `2767` → `2788` | 22 | 43–128 | — |
| `00-test-01` | `cam_di_nguoc_chieu` | `roboflow_vn` | `IMG_4188-MOV_out0002` → `IMG_4188-MOV_out0009` | 4 | 6–8 | — |
| `00-test-02` | `cam_di_nguoc_chieu` | `roboflow_vn` | `IMG_4194-MOV_out0010` → `IMG_4194-MOV_out0016` | 5 | 10–11 | `cam_quay_dau` |
| `00-test-03` | `cam_di_nguoc_chieu` | `vn_dashcam` | `0530` → `0539` | 10 | 18–29 | `di_cham`, `toc_do_40` |
| `00-test-04` | `cam_di_nguoc_chieu` | `vn_dashcam` | `1002` → `1005` | 2 | 12–12 | `di_cham` |
| `00-test-05` | `cam_di_nguoc_chieu` | `vn_dashcam` | `2188` → `2188` | 1 | 12–12 | `toc_do_60` |
| `00-test-06` | `cam_di_nguoc_chieu` | `vn_dashcam` | `2193` → `2193` | 1 | 12–12 | `toc_do_60` |
| `00-test-07` | `cam_di_nguoc_chieu` | `vn_dashcam` | `2487` → `2487` | 1 | 45–45 | `toc_do_60` |
| `00-test-08` | `cam_di_nguoc_chieu` | `vn_dashcam` | `3191` → `3216` | 26 | 20–27 | — |
| `01-test-01` | `cam_re_trai` | `vn_dashcam` | `0670` → `0679` | 10 | 13–20 | `cam_quay_dau` |
| `01-test-02` | `cam_re_trai` | `vn_dashcam` | `0910` → `0919` | 10 | 25–25 | — |
| `01-test-03` | `cam_re_trai` | `vn_dashcam` | `1313` → `1318` | 6 | 75–84 | — |
| `02-test-01` | `cam_re_phai` | `roboflow_vn` | `IMG_4162-MOV_out0012` → `IMG_4162-MOV_out0023` | 5 | 24–32 | `toc_do_60` |
| `02-test-02` | `cam_re_phai` | `roboflow_vn` | `IMG_4166-MOV_out0058` → `IMG_4166-MOV_out0095` | 16 | 32–180 | `toc_do_50` |
| `02-test-03` | `cam_re_phai` | `vn_dashcam` | `2052` → `2057` | 6 | 33–34 | — |
| `03-test-01` | `cam_quay_dau` | `roboflow_vn` | `IMG_4194-MOV_out0002` → `IMG_4194-MOV_out0034` | 18 | 39–117 | `cam_di_nguoc_chieu` |
| `03-test-02` | `cam_quay_dau` | `vn_dashcam` | `0670` → `0673` | 4 | 48–67 | `cam_re_trai` |
| `04-test-01` | `cam_xe_mo_to` | `roboflow_vn` | `IMG_4010-MOV_out0004` → `IMG_4010-MOV_out0025` | 10 | 8–59 | — |
| `04-test-02` | `cam_xe_mo_to` | `vn_dashcam` | `0751` → `0772` | 22 | 19–26 | `toc_do_40`, `toc_do_60` |
| `04-test-03` | `cam_xe_mo_to` | `vn_dashcam` | `1537` → `1546` | 10 | 25–27 | `toc_do_50`, `toc_do_60` |
| `04-test-04` | `cam_xe_mo_to` | `vn_dashcam` | `2104` → `2112` | 7 | 50–59 | — |
| `04-test-05` | `cam_xe_mo_to` | `vn_dashcam` | `2144` → `2144` | 1 | 57–57 | — |
| `04-test-06` | `cam_xe_mo_to` | `vn_dashcam` | `2177` → `2177` | 1 | 66–66 | — |
| `04-test-07` | `cam_xe_mo_to` | `vn_dashcam` | `2310` → `2310` | 1 | 41–41 | — |
| `05-test-01` | `vong_xuyen` | `vn_dashcam` | `1300` → `1312` | 13 | 36–87 | — |
| `06-test-01` | `toc_do_40` | `vn_dashcam` | `0530` → `0536` | 7 | 17–21 | `cam_di_nguoc_chieu`, `di_cham` |
| `06-test-02` | `toc_do_40` | `vn_dashcam` | `0751` → `0772` | 22 | 35–50 | `cam_xe_mo_to`, `toc_do_60` |
| `06-test-03` | `toc_do_40` | `vn_dashcam` | `2046` → `2050` | 5 | 75–114 | — |
| `07-test-01` | `toc_do_50` | `roboflow_vn` | `IMG_4163-MOV_out0001` → `IMG_4163-MOV_out0009` | 6 | 47–84 | — |
| `07-test-02` | `toc_do_50` | `roboflow_vn` | `IMG_4166-MOV_out0033` → `IMG_4166-MOV_out0111` | 29 | 13–89 | `cam_re_phai` |
| `07-test-03` | `toc_do_50` | `vn_dashcam` | `1539` → `1546` | 8 | 21–21 | `cam_xe_mo_to`, `toc_do_60` |
| `08-test-01` | `toc_do_60` | `roboflow_vn` | `IMG_4019-MOV_out0005` → `IMG_4019-MOV_out0020` | 9 | 32–68 | — |
| `08-test-02` | `toc_do_60` | `roboflow_vn` | `IMG_4162-MOV_out0020` → `IMG_4162-MOV_out0095` | 31 | 13–78 | `cam_re_phai` |
| `08-test-03` | `toc_do_60` | `vn_dashcam` | `0751` → `0772` | 22 | 36–49 | `cam_xe_mo_to`, `toc_do_40` |
| `08-test-04` | `toc_do_60` | `vn_dashcam` | `1539` → `1546` | 8 | 22–22 | `cam_xe_mo_to`, `toc_do_50` |
| `08-test-05` | `toc_do_60` | `vn_dashcam` | `2188` → `2197` | 10 | 25–27 | `cam_di_nguoc_chieu` |
| `08-test-06` | `toc_do_60` | `vn_dashcam` | `2487` → `2487` | 3 | 83–87 | `cam_di_nguoc_chieu` |
| `09-test-01` | `di_cham` | `vn_dashcam` | `0530` → `0534` | 5 | 24–30 | `cam_di_nguoc_chieu`, `toc_do_40` |
| `09-test-02` | `di_cham` | `vn_dashcam` | `0920` → `0921` | 2 | 42–46 | — |
| `09-test-03` | `di_cham` | `vn_dashcam` | `0961` → `1004` | 44 | 13–86 | `cam_di_nguoc_chieu` |
