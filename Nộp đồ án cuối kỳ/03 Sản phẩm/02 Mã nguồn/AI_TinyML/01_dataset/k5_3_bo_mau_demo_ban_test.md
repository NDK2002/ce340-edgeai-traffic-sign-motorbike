# `[K5]-3` — Bộ mẫu demo bàn test

- **Người thực hiện:** Nguyễn Duy Khang (`26410055`)
- **Ngày:** 10/12/2026 (chọn mẫu), 11/12/2026 (thêm dự đoán FP32/INT8)
- **Dùng cho:** anh Duy (`[D8]-3`: test cảnh báo trên bàn, log `CSV,alert`, video demo) và anh Hôn (mục `P206` của báo cáo, Slide 12).
- **Tệp:**
  - Danh sách chọn mẫu, sửa tay: [`audit/demo_bench/selection.csv`](./audit/demo_bench/selection.csv)
  - Danh sách crop theo thứ tự phát: [`audit/demo_bench/demo_samples.csv`](./audit/demo_bench/demo_samples.csv)
  - Ảnh xem nhanh: [`audit/demo_bench/contact_sheet.jpg`](./audit/demo_bench/contact_sheet.jpg)
  - Ảnh phóng to và video trình chiếu: gói `ce340_k5_3_demo_bench.zip` trên Drive (không đưa vào Git; sinh lại bằng lệnh ở cuối trang).

## Tóm tắt

- **63 crop:** 27 ca dễ (9 lớp × 3 frame), 24 ca khó (8 tình huống) và 12 crop nền. Nền gồm 8 biển ngoài 10 lớp và 4 cảnh đường.
- **Mọi crop đều lấy từ tập val/test sạch của Issue #25.** Model chưa thấy cảnh này khi train, nên demo không bị "dễ" giả tạo. Công cụ báo lỗi nếu có crop nằm ngoài tập sạch.
- **Không chọn theo dự đoán của model.** Nhãn "dễ" hay "khó" chỉ nói về **điều kiện ảnh** (kích thước, ánh sáng, che khuất, độ nét). Mẫu được chốt ngày 10/12, trước khi có dự đoán. Ngày 11/12 em thêm cột `pred_fp32`/`conf_fp32`/`pred_int8`/`conf_int8` để đối chiếu, nhưng không đổi mẫu nào.
- **Dự đoán offline (argmax trên crop gốc):**

  | Nhóm | FP32 đúng | INT8 đúng |
  | :--- | :---: | :---: |
  | Dễ | 18/27 | 18/27 |
  | Khó | 12/24 | 9/24 |
  | Nền | 7/12 | 7/12 |

  Nhiều ca "dễ" vẫn sai, vì model yếu ở `toc_do_50` và `P.104` khi gặp cảnh mới (xem mục 4.2 của `k5_3_phan_tich_loi_roi.md`). **Kết quả trên bo nên được so với bảng ở mục 1b, không phải với 100%.**
- **Thiếu `cam_re_trai`:** lớp này không còn crop sạch nào ở cả val lẫn test (Issue #25). Nếu cần trình diễn lớp này, có thể in hoặc chiếu một biển cấm rẽ trái chụp thật, nhưng **không tính vào kết quả**, vì các crop có sẵn đều trùng cảnh với train.

## 1. Danh sách mẫu

### Ca dễ (biển rõ, đủ sáng, không bị che)

| Mẫu | Lớp | Chuỗi (split) | Ghi chú |
| :--- | :--- | :--- | :--- |
| E01 | `cam_di_nguoc_chieu` | `00-val-02` (val) | To, rõ trên nền trời |
| E02 | `cam_re_phai` | `02-test-02` (test) | Gần camera |
| E03 | `cam_quay_dau` | `03-test-01` frame 2–16 (test) | Thuận sáng |
| E04 | `cam_xe_mo_to` | `04-val-01` (val) | `P.104` rõ trên trụ cầu |
| E05 | `vong_xuyen` | `05-val-02` (val) | Rõ |
| E06 | `toc_do_40` | `06-val-01` frame 579–593 (val) | Rõ |
| E07 | `toc_do_50` | `07-test-01` (test) | Rõ |
| E08 | `toc_do_60` | `08-test-02` frame 58–89 (test) | Rõ |
| E09 | `di_cham` | `09-val-03` (val) | Rõ |

### Ca khó (có chủ đích)

| Mẫu | Lớp | Chuỗi (split) | Vì sao khó |
| :--- | :--- | :--- | :--- |
| K01 | `cam_quay_dau` | `03-test-01` frame 20–34 (test) | Ngược sáng, biển gần như đen (giả thuyết H3) |
| K02 | `toc_do_50` | `07-test-02` frame 56–111 (test) | Chữ "50" đọc rõ, nhưng ở test model hay nhầm 50 sang 40 (H1) |
| K03 | `cam_xe_mo_to` | `04-test-01` frame 4–12 (test) | Biển nhỏ (8–12 px) và mờ |
| K04 | `cam_re_phai` | `02-test-01` frame 20–23 (test) | Nóc xe buýt che phần dưới biển (H4) |
| K05 | `di_cham` | `09-val-05` (val) | Mờ, tương phản thấp |
| K06 | `toc_do_50` | `07-val-02` frame 32–36 (val) | Biển 50 theo làn trên bảng xanh, sát bên có biển 50 thứ hai |
| K07 | `cam_di_nguoc_chieu` | `00-test-08` (test) | Màu nhạt, hơi mờ |
| K08 | `toc_do_40` | `06-val-01` frame 554–565 (val) | Biển ở xa (12–16 px) |

### Crop nền (phải KHÔNG cảnh báo)

| Mẫu | Nội dung | Vì sao chọn |
| :--- | :--- | :--- |
| N01 | Biển tốc độ 80 | Ngoài 10 lớp, dễ bị nhầm sang 40/50/60 |
| N02–N04 | Cấm dừng đỗ, cấm ô tô, hạn chế chiều cao 4,3 m | Cùng dạng viền đỏ tròn như các biển cấm |
| N05–N07 | Ba biển tam giác vàng khác | `di_cham` là lớp bị báo nhầm từ nền nhiều nhất (11 lần ở val, 11 lần ở test) |
| N08 | Biển xanh đường một chiều | Biển xanh ngoài 10 lớp |
| N09–N12 | Người đi xe máy, xe tải, đèn hậu đỏ, mặt đường | Cảnh thường gặp, không có biển |

### 1b. Dự đoán offline từng mẫu

Bảng ghi số crop đoán đúng trên số crop của mẫu, cho FP32 và INT8, kèm các crop sai theo dạng `frame: FP32 / INT8`. Đây là kết quả trên crop gốc. Trên bo, camera chụp lại qua màn hình nên kết quả có thể khác.

| Mẫu | FP32 | INT8 | Crop sai |
| :--- | :---: | :---: | :--- |
| E01 `cam_di_nguoc_chieu` | 3/3 | 3/3 | |
| E02 `cam_re_phai` | 2/3 | 3/3 | 95: `cam_re_trai` / đúng |
| E03 `cam_quay_dau` | 2/3 | 2/3 | 16: 60 / nền |
| E04 `cam_xe_mo_to` (`P.104`) | 1/3 | 1/3 | 14: 50 / nền; 33: 50 / 50 |
| E05 `vong_xuyen` | 3/3 | 3/3 | |
| E06 `toc_do_40` | 3/3 | 3/3 | |
| E07 `toc_do_50` | **0/3** | **0/3** | cả 3 frame: 40 / 40 |
| E08 `toc_do_60` | 3/3 | 3/3 | |
| E09 `di_cham` | 1/3 | 0/3 | 16, 26: nền / nền; 21: đúng / nền |
| K01 `cam_quay_dau` ngược sáng | 1/3 | 0/3 | 20: `vong_xuyen`; 27: 40; 34: đúng / `cam_re_phai` |
| K02 `toc_do_50` | 1/4 | 0/4 | 56, 73, 111: 40 / 40; 92: đúng / 40 |
| K03 `cam_xe_mo_to` nhỏ | 1/3 | 0/3 | 4: đúng / nền; 6: 40 / 40; 12: nền / nền |
| K04 `cam_re_phai` bị che | **0/3** | **0/3** | cả 3 frame: nền / nền |
| K05 `di_cham` mờ | 3/3 | 3/3 | |
| K06 `toc_do_50` bảng xanh | 0/2 | 0/2 | cả 2 frame: 60 / 60 |
| K07 `cam_di_nguoc_chieu` | 3/3 | 3/3 | |
| K08 `toc_do_40` xa | 3/3 | 3/3 | |
| N01 biển 80 | báo nhầm | báo nhầm | 60 / 60 |
| N03 cấm ô tô | báo nhầm | báo nhầm | `cam_re_trai` / `cam_re_trai` |
| N04 hạn chế chiều cao | báo nhầm | báo nhầm | `cam_xe_mo_to` / `cam_xe_mo_to` |
| N05, N06 tam giác vàng | báo nhầm | báo nhầm | `di_cham` / `di_cham` |
| N02, N07–N12 | đúng (nền) | đúng (nền) | |

**Ghi chú cho anh Duy:**
- E07, K02, K06 (biển 50) và K04 (bị che) gần như chắc chắn sẽ không cảnh báo đúng. Đây là giới hạn của model, không phải lỗi firmware.
- Cả 5 crop nền báo nhầm offline (`N01`, `N03`, `N04`, `N05`, `N06`) đều có độ tự tin rất cao (`conf_int8 = 0,84–0,99`, vượt xa ngưỡng `min_score = 0,60` của `alert_policy.h`), nên `min_score` không lọc được chúng trên crop gốc (ngược lại, `min_score = 0,60` lọc một số crop biển ranh giới như `E02` f91/95, `E04` f33, `E09` f16/21, `K01` f34). Trên bo thật qua camera màn hình, độ tự tin có thể giảm; cột `conf_*` trong `demo_samples.csv` dùng để đối chiếu.
- Video demo 1–2 phút có thể dùng các đoạn cảnh báo đúng. Nhưng **bảng kết quả bàn test trong báo cáo nên ghi đủ 63 mẫu**, chia theo dễ, khó và nền.

## 2. Cách chạy trên bàn test

1. Mở `demo_bench.mp4` toàn màn hình (1280×720, 63 mẫu × 3 giây ≈ 3 phút 9 giây).
   - Mỗi khung có crop ở bên phải và nhãn đúng ở bên trái: số thứ tự, mã mẫu, `DE`/`KHO`/`NEN`, lớp, chuỗi (hoặc `scene_group` với mẫu nền).
2. Firmware mặc định cắt ô vuông **góc trên-phải** của khung VGA (`kRoiSide = 160`, tọa độ `{480, 0, 160, 160}` trong `src/main.cpp`), còn crop `600×600` trong video nằm căn giữa theo chiều dọc ở nửa phải màn hình (`1280×720`).
   - Đặt camera hơi lùi/hướng lệch xuống-trái sao cho **ô crop bên phải màn hình nằm gọn trong vùng ROI góc trên-phải**, biển chiếm khoảng 60–70% vùng, tương tự lúc train.
   - Nhãn chữ bên trái phải nằm ngoài ROI.
3. Nền video là màu xám chứ không đen, để độ sáng trung bình cả khung không rơi xuống dưới `dark_below = 25` (`frame_quality.h`) và firmware không báo nhầm "CAMERA BI CHE".
   - Tắt đèn phòng hoặc giảm độ sáng màn hình để bớt chói, như đã ghi trong `tinh_huong_thuc_te_va_tieu_chi_danh_gia.md`.
4. Ghi log Serial ngay từ lúc bấm phát, rồi đối chiếu theo mốc `video_start_s` / `video_end_s` trong `demo_samples.csv`. **Lưu ý quan trọng về `AlertPolicy` (`alert_policy.h`):** firmware có cơ chế chỉ báo 1 lần trong một chuỗi liên tiếp (`fired_for_streak_ = true`) và chặn báo lại cùng một lớp trong `cooldown_ms = 10000` (10 giây). Vì `demo_bench.mp4` đặt 2–4 frame cùng một mẫu liên tiếp nhau (3 giây/crop), nếu chấm từng crop chỉ bằng `CSV,alert` thì frame 2–4 của mỗi mẫu sẽ bị tính nhầm là "Sót" (kể cả model đúng 100%, 34/51 crop biển vẫn không phát thêm `CSV,alert`), đồng thời các cặp sát nhau dễ trùng lớp dự đoán (`E06→E07`, `K01→K02`, `N05→N06`) sẽ che khuất nhau. Vì vậy cần tách rõ hai mức chấm:
   - **Mức từng crop (đủ 63 mẫu, đối chiếu với bảng offline Mục 1b):** đọc dòng **`CSV,status`** (in mỗi giây `t_ms,fps,top,score,...`, không bị chặn bởi `streak`/`cooldown`) trong cửa sổ `[video_start_s, video_end_s]` để đếm:
     - **Đúng:** ca `DE`/`KHO` có `top` đúng lớp (ghi rõ cả mức argmax và mức `score >= 0,60`).
     - **Sót:** ca `DE`/`KHO` dự đoán lớp `10` (nền) hoặc `score < 0,60`.
     - **Nhầm lớp:** ca `DE`/`KHO` dự đoán sai sang lớp biển khác.
     - **Báo nhầm:** ca `NEN` dự đoán sang lớp biển `0..9`.
   - **Mức cảnh báo đầu cuối (`CSV,alert`):** chấm theo **sự kiện / nhóm mẫu** (`17` nhóm biển `E01–E09`, `K01–K08` + `12` nền `N01–N12` = `29` sự kiện), và ghi chú riêng 3 cặp có thể bị ảnh hưởng `streak`/`cooldown` 10 giây (`E06→E07`, `K01→K02`, `N05→N06`). Nếu muốn kiểm thử `CSV,alert` độc lập cho từng crop, dùng ảnh rời trong `images/` (Bước 5) có khoảng nghỉ/che nền `> 10 giây` giữa hai lần xuất hiện cùng lớp, hoặc xuất video kèm `--gap` để ngắt chuỗi.
5. Có thể dùng ảnh rời trong `images/` (512×512) thay cho video, nếu muốn giữ từng mẫu lâu hơn hoặc tách riêng từng lần kích hoạt `CSV,alert` khỏi `cooldown_ms = 10s`.
   - Muốn đổi thời gian giữ mỗi mẫu hoặc chèn khung đệm trung tính giữa các crop thì chạy lại với `--hold` / `--gap`; các cột thời gian trong CSV tự cập nhật theo.

**Khi báo cáo, cần ghi rõ:**
- Đây là **phân loại crop chiếu lại qua màn hình**, không phải nhận diện biển tự động khi xe chạy.
- Màn hình làm đổi độ sáng và màu so với cảnh thật.
- Ghi số mẫu theo từng nhóm (dễ, khó, nền), không gộp thành một con số chung.

## 3. So với bản nháp trong `k5_3_phan_tich_loi_roi.md` (mục 5)

Năm chuỗi của bản nháp nằm hoàn toàn trong nhóm cảnh `leak`/`unsure` của Issue #25, nên đã bị bỏ:
- `01-test-03`, `05-test-01`: `vn_dashcam` 1300–1318;
- `06-test-02` + `08-test-03`: giá long môn `vn_dashcam` 0751–0772;
- `09-test-03`: `vn_dashcam` 0961–0975.

Riêng `00-test-08` (`vn_dashcam` 3191–3216) vẫn sạch, nhưng em chuyển nó từ "dễ" sang "khó" (K07) vì ảnh nhạt và mờ.

## 4. Sinh lại

```powershell
python 01_dataset/tools/demo_bench_set.py --export <thư_mục_xuất>
```

- **Cần:**
  - crop ROI v2 trong `01_dataset/roi_cls/` (Drive);
  - `audit/roi_sequences/sign_sequences.csv` (PR #26);
  - `audit/issue25/clean_*.csv` (PR #29);
  - 4 file dự đoán FP32/INT8 (commit `1817477`). Dùng `--pred none` để bỏ cột dự đoán.
- **Lệnh trên ghi:**
  - `demo_samples.csv` và `contact_sheet.jpg` (dòng thứ ba dưới mỗi ảnh là dự đoán `F:` FP32 và `I:` INT8, `OK` = đúng) vào `01_dataset/audit/demo_bench/`;
  - nếu có `--export`: thêm `images/` và `demo_bench.mp4`.
- **Đổi mẫu:** sửa `selection.csv` rồi chạy lại.
