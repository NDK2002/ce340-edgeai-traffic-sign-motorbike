# So S8 với s9b trên bo – 13/12/2026

Bo và firmware được giữ nguyên, chỉ thay header model:

- S8 = bản demo chốt `8c72027`, firmware SHA `f54091e8…`;
- s9b = firmware SHA `91866664…`, tflite SHA `c048bd23…`.

Bench màn hình dùng 63 mẫu K5.3, box `650,165,1110,625`. Calibrate lại 13/12 ra đúng vùng của 12/12 (`calib.json`). Chạy xen kẽ bằng `tools/ab_bench.sh`, chấm bằng `tools/bench_score.py`.

## Kết quả

| Lượt | Model | Hợp lệ | Đa số đúng (dễ/khó/nền) | Cảnh báo đúng / sai lớp / sót / cooldown | Nền im / báo nhầm | Ổn định |
| :--- | :--- | :--- | :--- | :--- | :--- | ---: |
| r1_A | S8 | **không** (xem dưới) | 17/27, 4/24, 8/12 | 15 / 3 / 26 / 7 | 9 / 3 | 0.98 |
| r1_B | s9b | có | 23/27, 12/24, 7/12 | 23 / 6 / 10 / 12 | 9 / 3 | 0.95 |
| r2_A | S8 | có | 22/27, 12/24, 8/12 | 23 / 4 / 14 / 10 | 9 / 3 | 0.95 |
| r2_B | s9b | có | 23/27, 11/24, 7/12 | 21 / 4 / 15 / 11 | 9 / 3 | 0.95 |
| r3_A | S8 | có | 18/27, 11/24, 8/12 | 19 / 2 / 21 / 9 | 9 / 3 | 0.96 |

Trung bình các lượt hợp lệ (mỗi model 2 lượt):

| Model | Đa số đúng (dễ / khó) | Cảnh báo đúng | Sai lớp | Sót | Nền báo nhầm |
| :--- | :--- | ---: | ---: | ---: | ---: |
| S8 | 20 / 11.5 | 21 | 3 | 17.5 | 3 |
| s9b | 23 / 11.5 | 22 | 5 | 12.5 | 3 |

r1_A bị loại: từ mẫu #19, độ sáng trung bình camera đo tụt từ 157 xuống 112, độ nét từ 14 xuống 7.5, và có 156 khung `top=-1`. Các lượt khác giữ 156/13 suốt lượt. Đây là thay đổi môi trường giữa lượt, như màn tự giảm sáng hay có vật che; log không cho biết là gì.

Biến động giữa các lượt cùng model là lớn: S8 r2_A cho 23 cảnh báo đúng, r3_A cho 19. Với 2 lượt mỗi bên, chênh lệch 1 cảnh báo đúng giữa S8 và s9b nằm trong mức nhiễu.

## Lỗi mục tiêu, trên bo

| Lỗi | S8 | s9b |
| :--- | :--- | :--- |
| 50 → 40 (E07, K02) | còn | còn. Chỉ E07 #21 đúng ở cả 2 lượt s9b |
| `di_cham` (E09, K05) | phần lớn đúng ở r2_A | tương tự |
| Ngược sáng K01 #28–29 | sót | sót |
| Bị che K04 | sót (đúng 1 lần ở r2_A) | sót |
| Nền báo nhầm N03, N04, N05 | 3 lần mỗi lượt | 3 lần mỗi lượt |
| Thay đổi khác | E08 #22 sót | E08 #22 đúng; E04 #12 sót cả 2 lượt |

**Playlist demo 3 vòng với s9b** (`demo3_s9b`): đúng 22/27, sai lớp 2, sót 1, nền báo nhầm 0. S8 ngày 12/12 đạt 27/27. Nguyên nhân:

- E02 (`cam_re_phai`) bị đọc thành `cam_quay_dau` ở cả 3 vòng;
- vì vậy cảnh báo E03 (quay đầu thật) ngay sau đó bị cooldown chặn.

## Kết luận

**Không thay S8.**

- Trên bo, s9b không tốt hơn S8 rõ rệt: nhiều mẫu dễ đúng hơn và ít sót hơn, nhưng sai lớp nhiều hơn, và chênh lệch nằm trong biến động giữa các lượt.
- s9b không sửa được lỗi mục tiêu nào: 50→40, ngược sáng, bị che, báo nhầm N03/N05.
- s9b làm hỏng bản demo (E02).

Bo đã được nạp lại bản demo `8c72027`.
