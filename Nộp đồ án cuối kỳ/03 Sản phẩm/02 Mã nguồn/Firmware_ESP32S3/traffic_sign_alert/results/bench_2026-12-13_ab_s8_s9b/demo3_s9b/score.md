# Bench màn hình - demo3_s9b

- Nguồn dự đoán: CSV,status + CSV,view (~2 mẫu/s); bỏ 1.5s đầu mỗi mẫu
- Số lần khởi động trong log: 0; CSV,blocked: 0; cảnh báo ngoài cửa sổ mẫu: 0
- Lớp chiếm đa số đúng: de: 22/24, kho: 3/3, nen: 3/6
- Cảnh báo: đúng 22, sai lớp 2, sót 1, bị cooldown chặn (lớp đúng, đã báo <10s trước) 2; nền im lặng 6, nền báo nhầm 0
- Độ ổn định (tỷ lệ khung trùng lớp đa số): 183/196 = 0.93

| # | Mẫu | Nhóm | Lớp đúng | Đa số | Ổn định | n | Chuỗi dự đoán | Cảnh báo |
| ---: | :--- | :--- | :--- | :--- | ---: | ---: | :--- | :--- |
| 1 | E01 | de | cam_di_nguoc_chieu | cam_di_nguoc_chieu | 1.00 | 6 | cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu | dung, tre 1.4s |
| 2 | E02 | de | cam_re_phai | cam_quay_dau | 0.60 | 5 | cam_quay_d,cam_quay_d,cam_re_pha,cam_re_pha,cam_quay_d | SOT |
| 3 | E03 | de | cam_quay_dau | cam_quay_dau | 1.00 | 6 | cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d | dung, tre 1.6s |
| 4 | E04 | de | cam_xe_mo_to | cam_xe_mo_to | 1.00 | 6 | cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_ | dung, tre 1.6s |
| 5 | E05 | de | vong_xuyen | vong_xuyen | 1.00 | 5 | vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen | dung, tre 1.4s |
| 6 | E06 | de | toc_do_40 | toc_do_40 | 1.00 | 6 | toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40 | dung, tre 1.5s |
| 7 | K06 | kho | toc_do_50 | toc_do_50 | 1.00 | 6 | toc_do_50,toc_do_50,toc_do_50,toc_do_50,toc_do_50,toc_do_50 | dung, tre 1.5s |
| 8 | E08 | de | toc_do_60 | toc_do_60 | 1.00 | 6 | toc_do_60,toc_do_60,toc_do_60,toc_do_60,toc_do_60,toc_do_60 | dung, tre 1.9s |
| 9 | E09 | de | di_cham | di_cham | 1.00 | 6 | di_cham,di_cham,di_cham,di_cham,di_cham,di_cham | dung, tre 1.7s |
| 10 | N01 | nen | background | toc_do_50 | 0.50 | 6 | background,toc_do_40,background,toc_do_50,toc_do_50,toc_do_50 | dung (im lang) |
| 11 | N07 | nen | background | background | 1.00 | 6 | background,background,background,background,background,background | dung (im lang) |
| 12 | E01 | de | cam_di_nguoc_chieu | cam_di_nguoc_chieu | 1.00 | 6 | cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu | dung, tre 1.4s |
| 13 | E02 | de | cam_re_phai | cam_quay_dau | 1.00 | 5 | cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d | SAI -> cam_quay_dau |
| 14 | E03 | de | cam_quay_dau | cam_quay_dau | 1.00 | 6 | cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d | cooldown (cảnh báo cam_quay_dau 4.3s trước) |
| 15 | E04 | de | cam_xe_mo_to | cam_xe_mo_to | 1.00 | 6 | cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_ | dung, tre 1.7s |
| 16 | E05 | de | vong_xuyen | vong_xuyen | 1.00 | 5 | vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen | dung, tre 1.5s |
| 17 | E06 | de | toc_do_40 | toc_do_40 | 1.00 | 6 | toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40 | dung, tre 1.5s |
| 18 | K06 | kho | toc_do_50 | toc_do_50 | 1.00 | 6 | toc_do_50,toc_do_50,toc_do_50,toc_do_50,toc_do_50,toc_do_50 | dung, tre 1.6s |
| 19 | E08 | de | toc_do_60 | toc_do_60 | 1.00 | 6 | toc_do_60,toc_do_60,toc_do_60,toc_do_60,toc_do_60,toc_do_60 | dung, tre 1.6s |
| 20 | E09 | de | di_cham | di_cham | 1.00 | 6 | di_cham,di_cham,di_cham,di_cham,di_cham,di_cham | dung, tre 1.8s |
| 21 | N01 | nen | background | toc_do_50 | 0.50 | 6 | toc_do_50,background,background,toc_do_50,toc_do_50,toc_do_40 | dung (im lang) |
| 22 | N07 | nen | background | background | 1.00 | 6 | background,background,background,background,background,background | dung (im lang) |
| 23 | E01 | de | cam_di_nguoc_chieu | cam_di_nguoc_chieu | 1.00 | 6 | cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu | dung, tre 1.5s |
| 24 | E02 | de | cam_re_phai | cam_re_phai | 0.50 | 6 | cam_re_pha,cam_quay_d,cam_quay_d,cam_re_pha,cam_re_pha,cam_quay_d | SAI -> cam_quay_dau |
| 25 | E03 | de | cam_quay_dau | cam_quay_dau | 1.00 | 7 | cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d | cooldown (cảnh báo cam_quay_dau 1.7s trước) |
| 26 | E04 | de | cam_xe_mo_to | cam_xe_mo_to | 1.00 | 6 | cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_ | dung, tre 1.7s |
| 27 | E05 | de | vong_xuyen | vong_xuyen | 1.00 | 6 | vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen | dung, tre 1.5s |
| 28 | E06 | de | toc_do_40 | toc_do_40 | 1.00 | 7 | toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40 | dung, tre 1.7s |
| 29 | K06 | kho | toc_do_50 | toc_do_50 | 1.00 | 6 | toc_do_50,toc_do_50,toc_do_50,toc_do_50,toc_do_50,toc_do_50 | dung, tre 1.8s |
| 30 | E08 | de | toc_do_60 | toc_do_60 | 1.00 | 6 | toc_do_60,toc_do_60,toc_do_60,toc_do_60,toc_do_60,toc_do_60 | dung, tre 1.5s |
| 31 | E09 | de | di_cham | di_cham | 1.00 | 6 | di_cham,di_cham,di_cham,di_cham,di_cham,di_cham | dung, tre 1.7s |
| 32 | N01 | nen | background | toc_do_50 | 0.67 | 6 | toc_do_50,toc_do_50,background,toc_do_50,background,toc_do_50 | dung (im lang) |
| 33 | N07 | nen | background | background | 1.00 | 6 | background,background,background,background,background,background | dung (im lang) |
