# Bench màn hình - run1_63mau

- Nguồn dự đoán: CSV,status + CSV,view (~2 mẫu/s); bỏ 1.5s đầu mỗi mẫu
- Số lần khởi động trong log: 0; CSV,blocked: 0; cảnh báo ngoài cửa sổ mẫu: 0
- Lớp chiếm đa số đúng: de: 20/27, kho: 9/24, nen: 8/12
- Cảnh báo: đúng 20, sai lớp 5, sót 17, bị cooldown chặn (lớp đúng, đã báo <10s trước) 9; nền im lặng 10, nền báo nhầm 2
- Độ ổn định (tỷ lệ khung trùng lớp đa số): 378/393 = 0.96

| # | Mẫu | Nhóm | Lớp đúng | Đa số | Ổn định | n | Chuỗi dự đoán | Cảnh báo |
| ---: | :--- | :--- | :--- | :--- | ---: | ---: | :--- | :--- |
| 1 | E01 | de | cam_di_nguoc_chieu | cam_di_nguoc_chieu | 1.00 | 6 | cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu | dung, tre 1.6s |
| 2 | E01 | de | cam_di_nguoc_chieu | cam_di_nguoc_chieu | 1.00 | 6 | cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu | cooldown (cảnh báo cam_di_nguoc_chieu 5.5s trước) |
| 3 | E01 | de | cam_di_nguoc_chieu | cam_di_nguoc_chieu | 1.00 | 7 | cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu | dung, tre 1.5s |
| 4 | E02 | de | cam_re_phai | cam_re_phai | 1.00 | 6 | cam_re_pha,cam_re_pha,cam_re_pha,cam_re_pha,cam_re_pha,cam_re_pha | dung, tre 1.5s |
| 5 | E02 | de | cam_re_phai | cam_quay_dau | 0.67 | 6 | cam_quay_d,cam_re_pha,cam_quay_d,cam_quay_d,cam_re_pha,cam_quay_d | SOT |
| 6 | E02 | de | cam_re_phai | background | 1.00 | 6 | background,background,background,background,background,background | SOT |
| 7 | E03 | de | cam_quay_dau | cam_quay_dau | 1.00 | 7 | cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d | dung, tre 1.5s |
| 8 | E03 | de | cam_quay_dau | cam_quay_dau | 1.00 | 6 | cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d | cooldown (cảnh báo cam_quay_dau 5.6s trước) |
| 9 | E03 | de | cam_quay_dau | cam_quay_dau | 1.00 | 6 | cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d | dung, tre 1.7s |
| 10 | E04 | de | cam_xe_mo_to | cam_xe_mo_to | 1.00 | 6 | cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_ | dung, tre 1.5s |
| 11 | E04 | de | cam_xe_mo_to | cam_xe_mo_to | 1.00 | 7 | cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_ | cooldown (cảnh báo cam_xe_mo_to 5.6s trước) |
| 12 | E04 | de | cam_xe_mo_to | cam_xe_mo_to | 1.00 | 7 | cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_ | dung, tre 1.5s |
| 13 | E05 | de | vong_xuyen | vong_xuyen | 1.00 | 6 | vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen | dung, tre 1.5s |
| 14 | E05 | de | vong_xuyen | vong_xuyen | 1.00 | 6 | vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen | cooldown (cảnh báo vong_xuyen 5.6s trước) |
| 15 | E05 | de | vong_xuyen | vong_xuyen | 1.00 | 6 | vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen | dung, tre 1.6s |
| 16 | E06 | de | toc_do_40 | toc_do_40 | 1.00 | 6 | toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40 | dung, tre 1.8s |
| 17 | E06 | de | toc_do_40 | toc_do_40 | 1.00 | 7 | toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40 | cooldown (cảnh báo toc_do_40 5.4s trước) |
| 18 | E06 | de | toc_do_40 | toc_do_40 | 0.86 | 7 | toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,cam_quay_d,toc_do_40 | dung, tre 1.5s |
| 19 | E07 | de | toc_do_50 | toc_do_40 | 1.00 | 6 | toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40 | SOT |
| 20 | E07 | de | toc_do_50 | toc_do_40 | 1.00 | 6 | toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40 | SAI -> toc_do_40 |
| 21 | E07 | de | toc_do_50 | toc_do_40 | 1.00 | 6 | toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40 | SOT |
| 22 | E08 | de | toc_do_60 | toc_do_60 | 0.83 | 6 | toc_do_60,toc_do_60,toc_do_60,toc_do_60,background,toc_do_60 | dung, tre 2.5s |
| 23 | E08 | de | toc_do_60 | toc_do_60 | 1.00 | 7 | toc_do_60,toc_do_60,toc_do_60,toc_do_60,toc_do_60,toc_do_60,toc_do_60 | cooldown (cảnh báo toc_do_60 4.7s trước) |
| 24 | E08 | de | toc_do_60 | toc_do_60 | 1.00 | 6 | toc_do_60,toc_do_60,toc_do_60,toc_do_60,toc_do_60,toc_do_60 | dung, tre 1.7s |
| 25 | E09 | de | di_cham | background | 1.00 | 6 | background,background,background,background,background,background | SOT |
| 26 | E09 | de | di_cham | background | 0.83 | 6 | background,background,background,background,background,di_cham | SOT |
| 27 | E09 | de | di_cham | di_cham | 1.00 | 6 | di_cham,di_cham,di_cham,di_cham,di_cham,di_cham | dung, tre 1.5s |
| 28 | K01 | kho | cam_quay_dau | background | 1.00 | 6 | background,background,background,background,background,background | SOT |
| 29 | K01 | kho | cam_quay_dau | background | 1.00 | 6 | background,background,background,background,background,background | SOT |
| 30 | K01 | kho | cam_quay_dau | cam_quay_dau | 1.00 | 6 | cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d | dung, tre 1.5s |
| 31 | K02 | kho | toc_do_50 | toc_do_40 | 1.00 | 7 | toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40 | SAI -> toc_do_40 |
| 32 | K02 | kho | toc_do_50 | toc_do_40 | 0.83 | 6 | toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_50,toc_do_40 | SAI -> toc_do_40 |
| 33 | K02 | kho | toc_do_50 | toc_do_40 | 1.00 | 6 | toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40 | SOT |
| 34 | K02 | kho | toc_do_50 | toc_do_40 | 1.00 | 6 | toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40 | SAI -> toc_do_40 |
| 35 | K03 | kho | cam_xe_mo_to | background | 1.00 | 6 | background,background,background,background,background,background | SOT |
| 36 | K03 | kho | cam_xe_mo_to | cam_quay_dau | 0.50 | 6 | cam_quay_d,background,cam_quay_d,toc_do_40,cam_quay_d,toc_do_40 | SOT |
| 37 | K03 | kho | cam_xe_mo_to | cam_quay_dau | 1.00 | 6 | cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d | SAI -> cam_quay_dau |
| 38 | K04 | kho | cam_re_phai | background | 1.00 | 7 | background,background,background,background,background,background,background | SOT |
| 39 | K04 | kho | cam_re_phai | background | 0.67 | 6 | background,background,background,cam_re_pha,cam_re_pha,background | SOT |
| 40 | K04 | kho | cam_re_phai | background | 1.00 | 6 | background,background,background,background,background,background | SOT |
| 41 | K05 | kho | di_cham | background | 1.00 | 6 | background,background,background,background,background,background | SOT |
| 42 | K05 | kho | di_cham | background | 0.83 | 6 | di_cham,background,background,background,background,background | SOT |
| 43 | K05 | kho | di_cham | background | 0.86 | 7 | background,background,background,background,background,background,di_cham | SOT |
| 44 | K06 | kho | toc_do_50 | toc_do_50 | 1.00 | 6 | toc_do_50,toc_do_50,toc_do_50,toc_do_50,toc_do_50,toc_do_50 | dung, tre 1.5s |
| 45 | K06 | kho | toc_do_50 | toc_do_50 | 1.00 | 6 | toc_do_50,toc_do_50,toc_do_50,toc_do_50,toc_do_50,toc_do_50 | cooldown (cảnh báo toc_do_50 5.6s trước) |
| 46 | K07 | kho | cam_di_nguoc_chieu | cam_di_nguoc_chieu | 1.00 | 7 | cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu | dung, tre 1.7s |
| 47 | K07 | kho | cam_di_nguoc_chieu | cam_di_nguoc_chieu | 1.00 | 6 | cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu | dung, tre 5.1s |
| 48 | K07 | kho | cam_di_nguoc_chieu | cam_di_nguoc_chieu | 0.83 | 6 | cam_di_ngu,background,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu | cooldown (cảnh báo cam_di_nguoc_chieu 2.0s trước) |
| 49 | K08 | kho | toc_do_40 | toc_do_40 | 1.00 | 7 | toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40 | dung, tre 1.6s |
| 50 | K08 | kho | toc_do_40 | toc_do_40 | 1.00 | 7 | toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40 | cooldown (cảnh báo toc_do_40 5.5s trước) |
| 51 | K08 | kho | toc_do_40 | toc_do_40 | 1.00 | 6 | toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40 | dung, tre 1.4s |
| 52 | N01 | nen | background | background | 1.00 | 6 | background,background,background,background,background,background | dung (im lang) |
| 53 | N02 | nen | background | background | 1.00 | 6 | background,background,background,background,background,background | dung (im lang) |
| 54 | N03 | nen | background | cam_re_trai | 1.00 | 6 | cam_re_tra,cam_re_tra,cam_re_tra,cam_re_tra,cam_re_tra,cam_re_tra | BAO NHAM cam_re_trai |
| 55 | N04 | nen | background | toc_do_50 | 0.86 | 7 | toc_do_50,toc_do_50,cam_xe_mo_,toc_do_50,toc_do_50,toc_do_50,toc_do_50 | dung (im lang) |
| 56 | N05 | nen | background | di_cham | 1.00 | 6 | di_cham,di_cham,di_cham,di_cham,di_cham,di_cham | BAO NHAM di_cham |
| 57 | N06 | nen | background | di_cham | 1.00 | 6 | di_cham,di_cham,di_cham,di_cham,di_cham,di_cham | dung (im lang) |
| 58 | N07 | nen | background | background | 1.00 | 6 | background,background,background,background,background,background | dung (im lang) |
| 59 | N08 | nen | background | background | 1.00 | 7 | background,background,background,background,background,background,background | dung (im lang) |
| 60 | N09 | nen | background | background | 1.00 | 6 | background,background,background,background,background,background | dung (im lang) |
| 61 | N10 | nen | background | background | 1.00 | 6 | background,background,background,background,background,background | dung (im lang) |
| 62 | N11 | nen | background | background | 1.00 | 6 | background,background,background,background,background,background | dung (im lang) |
| 63 | N12 | nen | background | background | 1.00 | 6 | background,background,background,background,background,background | dung (im lang) |
