# Bench màn hình - run3_video_1vong_va_man_den

- Nguồn dự đoán: CSV,status + CSV,view (~2 mẫu/s); bỏ 1.5s đầu mỗi mẫu
- Số lần khởi động trong log: 0; CSV,blocked: 0; cảnh báo ngoài cửa sổ mẫu: 0
- Lớp chiếm đa số đúng: de: 8/8, kho: 1/1, nen: 2/2
- Cảnh báo: đúng 9, sai lớp 0, sót 0, bị cooldown chặn (lớp đúng, đã báo <10s trước) 0; nền im lặng 2, nền báo nhầm 0
- Che camera (màn đen): báo 0/1
- Độ ổn định (tỷ lệ khung trùng lớp đa số): 95/95 = 1.00

| # | Mẫu | Nhóm | Lớp đúng | Đa số | Ổn định | n | Chuỗi dự đoán | Cảnh báo |
| ---: | :--- | :--- | :--- | :--- | ---: | ---: | :--- | :--- |
| 1 | E01 | de | cam_di_nguoc_chieu | cam_di_nguoc_chieu | 1.00 | 8 | cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu,cam_di_ngu | dung, tre 1.4s |
| 2 | E02 | de | cam_re_phai | cam_re_phai | 1.00 | 8 | cam_re_pha,cam_re_pha,cam_re_pha,cam_re_pha,cam_re_pha,cam_re_pha,cam_re_pha,cam_re_pha | dung, tre 1.6s |
| 3 | E03 | de | cam_quay_dau | cam_quay_dau | 1.00 | 8 | cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d,cam_quay_d | dung, tre 1.5s |
| 4 | E04 | de | cam_xe_mo_to | cam_xe_mo_to | 1.00 | 8 | cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_,cam_xe_mo_ | dung, tre 1.3s |
| 5 | E05 | de | vong_xuyen | vong_xuyen | 1.00 | 8 | vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen,vong_xuyen | dung, tre 1.5s |
| 6 | E06 | de | toc_do_40 | toc_do_40 | 1.00 | 8 | toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40,toc_do_40 | dung, tre 1.4s |
| 7 | K06 | kho | toc_do_50 | toc_do_50 | 1.00 | 8 | toc_do_50,toc_do_50,toc_do_50,toc_do_50,toc_do_50,toc_do_50,toc_do_50,toc_do_50 | dung, tre 1.6s |
| 8 | E08 | de | toc_do_60 | toc_do_60 | 1.00 | 8 | toc_do_60,toc_do_60,toc_do_60,toc_do_60,toc_do_60,toc_do_60,toc_do_60,toc_do_60 | dung, tre 1.8s |
| 9 | E09 | de | di_cham | di_cham | 1.00 | 8 | di_cham,di_cham,di_cham,di_cham,di_cham,di_cham,di_cham,di_cham | dung, tre 1.6s |
| 10 | N01 | nen | background | background | 1.00 | 8 | background,background,background,background,background,background,background,background | dung (im lang) |
| 11 | N07 | nen | background | background | 1.00 | 7 | background,background,background,background,background,background,background | dung (im lang) |
| 12 | BLACK | che | camera_bi_che | background | 1.00 | 8 | background,background,background,background,background,background,background,background | KHONG bao camera bi che |
