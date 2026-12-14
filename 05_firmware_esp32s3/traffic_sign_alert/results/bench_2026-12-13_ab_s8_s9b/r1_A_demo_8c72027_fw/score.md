# Bench màn hình - r1_A_demo_8c72027_fw

- Nguồn dự đoán: CSV,status + CSV,view (~2 mẫu/s); bỏ 1.5s đầu mỗi mẫu
- Số lần khởi động trong log: 0; CSV,blocked: 2; cảnh báo ngoài cửa sổ mẫu: 0
- Lớp chiếm đa số đúng: de: 17/27, kho: 4/24, nen: 8/12
- Cảnh báo: đúng 15, sai lớp 3, sót 26, bị cooldown chặn (lớp đúng, đã báo <10s trước) 7; nền im lặng 9, nền báo nhầm 3
- Độ ổn định (tỷ lệ khung trùng lớp đa số): 314/322 = 0.98

| # | Mẫu | Nhóm | Lớp đúng | Đa số | Ổn định | n | Chuỗi dự đoán | Cảnh báo |
| ---: | :--- | :--- | :--- | :--- | ---: | ---: | :--- | :--- |
| 1 | E01 | de | cam_di_nguoc_chieu | cam_di_nguoc_chieu | 1.00 | 7 | cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu | dung, tre 1.5s |
| 2 | E01 | de | cam_di_nguoc_chieu | cam_di_nguoc_chieu | 1.00 | 6 | cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu | cooldown (cảnh báo cam_di_nguoc_chieu 5.6s trước) |
| 3 | E01 | de | cam_di_nguoc_chieu | cam_di_nguoc_chieu | 1.00 | 7 | cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu | dung, tre 1.3s |
| 4 | E02 | de | cam_re_phai | cam_re_phai | 1.00 | 6 | cam_re_pha,cam_re_pha,cam_re_pha,cam_re_pha,cam_re_pha,cam_re_pha | dung, tre 1.6s |
| 5 | E02 | de | cam_re_phai | cam_re_phai | 1.00 | 6 | cam_re_pha,cam_re_pha,cam_re_pha,cam_re_pha,cam_re_pha,cam_re_pha | cooldown (cảnh báo cam_re_phai 5.5s trước) |
| 6 | E02 | de | cam_re_phai | cam_re_phai | 1.00 | 6 | cam_re_pha,cam_re_pha,cam_re_pha,cam_re_pha,cam_re_pha,cam_re_pha | dung, tre 1.7s |
| 7 | E03 | de | cam_quay_dau | cam_quay_dau | 1.00 | 6 | cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d | dung, tre 1.6s |
| 8 | E03 | de | cam_quay_dau | cam_quay_dau | 1.00 | 7 | cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d | cooldown (cảnh báo cam_quay_dau 5.5s trước) |
| 9 | E03 | de | cam_quay_dau | cam_quay_dau | 1.00 | 6 | cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d | dung, tre 1.6s |
| 10 | E04 | de | cam_xe_mo_to | cam_xe_mo_to | 1.00 | 6 | cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_ | dung, tre 1.5s |
| 11 | E04 | de | cam_xe_mo_to | cam_xe_mo_to | 1.00 | 6 | cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_ | cooldown (cảnh báo cam_xe_mo_to 5.6s trước) |
| 12 | E04 | de | cam_xe_mo_to | cam_xe_mo_to | 1.00 | 6 | cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_ | dung, tre 1.6s |
| 13 | E05 | de | vong_xuyen | vong_xuyen | 1.00 | 6 | vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen | dung, tre 1.7s |
| 14 | E05 | de | vong_xuyen | vong_xuyen | 1.00 | 6 | vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen | cooldown (cảnh báo vong_xuyen 5.4s trước) |
| 15 | E05 | de | vong_xuyen | vong_xuyen | 1.00 | 5 | vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen | dung, tre 1.5s |
| 16 | E06 | de | toc_do_40 | toc_do_40 | 1.00 | 6 | toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40 | dung, tre 1.6s |
| 17 | E06 | de | toc_do_40 | toc_do_40 | 1.00 | 6 | toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40 | cooldown (cảnh báo toc_do_40 5.5s trước) |
| 18 | E06 | de | toc_do_40 | cam_quay_dau | 0.71 | 7 | toc_do_40,cam_quay_d,toc_do_40,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d | SAI -> cam_quay_dau |
| 19 | E07 | de | toc_do_50 | toc_do_40 | 1.00 | 6 | toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40 | SAI -> toc_do_40 |
| 20 | E07 | de | toc_do_50 | toc_do_40 | 1.00 | 6 | toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40 | SOT |
| 21 | E07 | de | toc_do_50 | toc_do_40 | 1.00 | 7 | toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40 | SAI -> toc_do_40 |
| 22 | E08 | de | toc_do_60 | - | 0.75 | 4 | background,background,background,background | SOT |
| 23 | E08 | de | toc_do_60 | - | 1.00 | 4 | background,background,background,background | SOT |
| 24 | E08 | de | toc_do_60 | - | 1.00 | 3 | background,background,background | SOT |
| 25 | E09 | de | di_cham | - | 1.00 | 3 | background,background,background | SOT |
| 26 | E09 | de | di_cham | - | 1.00 | 4 | background,background,background,background | SOT |
| 27 | E09 | de | di_cham | - | 1.00 | 3 | background,background,background | SOT |
| 28 | K01 | kho | cam_quay_dau | - | 1.00 | 4 | background,background,background,background | SOT |
| 29 | K01 | kho | cam_quay_dau | - | 1.00 | 3 | background,background,background | SOT |
| 30 | K01 | kho | cam_quay_dau | - | 1.00 | 3 | background,background,background | SOT |
| 31 | K02 | kho | toc_do_50 | - | 1.00 | 4 | background,background,background,background | SOT |
| 32 | K02 | kho | toc_do_50 | - | 1.00 | 3 | background,background,background | SOT |
| 33 | K02 | kho | toc_do_50 | - | 1.00 | 4 | background,background,background,background | SOT |
| 34 | K02 | kho | toc_do_50 | - | 1.00 | 3 | background,background,background | SOT |
| 35 | K03 | kho | cam_xe_mo_to | - | 1.00 | 3 | background,background,background | SOT |
| 36 | K03 | kho | cam_xe_mo_to | - | 1.00 | 4 | background,background,background,background | SOT |
| 37 | K03 | kho | cam_xe_mo_to | - | 1.00 | 3 | background,background,background | SOT |
| 38 | K04 | kho | cam_re_phai | - | 1.00 | 4 | background,background,background,background | SOT |
| 39 | K04 | kho | cam_re_phai | - | 1.00 | 3 | background,background,background | SOT |
| 40 | K04 | kho | cam_re_phai | - | 1.00 | 4 | background,background,background,background | SOT |
| 41 | K05 | kho | di_cham | - | 1.00 | 3 | background,background,background | SOT |
| 42 | K05 | kho | di_cham | - | 1.00 | 3 | background,background,background | SOT |
| 43 | K05 | kho | di_cham | - | 1.00 | 3 | background,background,background | SOT |
| 44 | K06 | kho | toc_do_50 | - | 1.00 | 3 | background,background,background | SOT |
| 45 | K06 | kho | toc_do_50 | - | 1.00 | 3 | background,background,background | SOT |
| 46 | K07 | kho | cam_di_nguoc_chieu | background | 0.67 | 6 | cam_di_ngu,cam_di_ngu,background,background,background,background | SOT |
| 47 | K07 | kho | cam_di_nguoc_chieu | cam_di_nguoc_chieu | 1.00 | 6 | cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu | dung, tre 1.4s |
| 48 | K07 | kho | cam_di_nguoc_chieu | background | 0.50 | 6 | background,cam_di_ngu,cam_di_ngu,background,background,cam_di_ngu | dung, tre 5.5s |
| 49 | K08 | kho | toc_do_40 | toc_do_40 | 1.00 | 7 | toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40 | dung, tre 1.6s |
| 50 | K08 | kho | toc_do_40 | toc_do_40 | 1.00 | 7 | toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40 | cooldown (cảnh báo toc_do_40 5.5s trước) |
| 51 | K08 | kho | toc_do_40 | toc_do_40 | 1.00 | 6 | toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40 | dung, tre 1.5s |
| 52 | N01 | nen | background | background | 1.00 | 6 | background,background,background,background,background,background | dung (im lang) |
| 53 | N02 | nen | background | background | 1.00 | 6 | background,background,background,background,background,background | dung (im lang) |
| 54 | N03 | nen | background | cam_re_trai | 1.00 | 6 | cam_re_tra,cam_re_tra,cam_re_tra,cam_re_tra,cam_re_tra,cam_re_tra | BAO NHAM cam_re_trai |
| 55 | N04 | nen | background | cam_xe_mo_to | 1.00 | 6 | cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_ | BAO NHAM cam_xe_mo_to |
| 56 | N05 | nen | background | di_cham | 1.00 | 6 | di_cham,di_cham,di_cham,di_cham,di_cham,di_cham | BAO NHAM di_cham |
| 57 | N06 | nen | background | di_cham | 1.00 | 6 | di_cham,di_cham,di_cham,di_cham,di_cham,di_cham | dung (im lang) |
| 58 | N07 | nen | background | background | 1.00 | 6 | background,background,background,background,background,background | dung (im lang) |
| 59 | N08 | nen | background | background | 1.00 | 6 | background,background,background,background,background,background | dung (im lang) |
| 60 | N09 | nen | background | background | 1.00 | 6 | background,background,background,background,background,background | dung (im lang) |
| 61 | N10 | nen | background | background | 1.00 | 7 | background,background,background,background,background,background,background | dung (im lang) |
| 62 | N11 | nen | background | background | 1.00 | 6 | background,background,background,background,background,background | dung (im lang) |
| 63 | N12 | nen | background | background | 1.00 | 6 | background,background,background,background,background,background | dung (im lang) |
