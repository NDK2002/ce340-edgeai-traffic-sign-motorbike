# `[K5]-3` — Bộ mẫu demo bàn test (bản 1, chờ dự đoán từng crop)

- **Người thực hiện:** Nguyễn Duy Khang (`26410055`)
- **Ngày:** 10/12/2026
- **Dùng cho:** anh Duy (`[D8]-3`: test cảnh báo trên bàn, log `CSV,alert`, video demo) và anh Hôn (mục `P206` của báo cáo, Slide 12).
- **Tệp:**
  - Danh sách chọn mẫu, sửa tay: [`audit/demo_bench/selection.csv`](./audit/demo_bench/selection.csv)
  - Danh sách crop theo thứ tự phát: [`audit/demo_bench/demo_samples.csv`](./audit/demo_bench/demo_samples.csv)
  - Ảnh xem nhanh: [`audit/demo_bench/contact_sheet.jpg`](./audit/demo_bench/contact_sheet.jpg)
  - Ảnh phóng to và video trình chiếu: gói `ce340_k5_3_demo_bench.zip` trên Drive (không đưa vào Git; sinh lại bằng lệnh ở cuối trang).

## Tóm tắt

- **63 crop:** 27 ca dễ (9 lớp × 3 frame), 24 ca khó (8 tình huống) và 12 crop nền. Nền gồm 8 biển ngoài 10 lớp và 4 cảnh đường.
- **Mọi crop đều lấy từ tập val/test sạch của Issue #25.** Model chưa thấy cảnh này khi train, nên demo không bị "dễ" giả tạo. Công cụ báo lỗi nếu có crop nằm ngoài tập sạch.
- **Chưa chọn theo dự đoán của model.** Nhãn "dễ" hay "khó" dựa trên điều kiện ảnh (kích thước, ánh sáng, che khuất, độ nét) và confusion matrix theo lớp của PR #21. Khi có file dự đoán từng crop, em sẽ thêm cột dự đoán và đối chiếu, nhưng không đổi mẫu để làm đẹp kết quả.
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

## 2. Cách chạy trên bàn test

1. Mở `demo_bench.mp4` toàn màn hình (1280×720, 63 mẫu × 3 giây ≈ 3 phút 9 giây).
   - Mỗi khung có crop ở bên phải và nhãn đúng ở bên trái: số thứ tự, mã mẫu, `DE`/`KHO`/`NEN`, lớp, chuỗi.
2. Firmware mặc định cắt ô vuông góc trên-phải của khung VGA (`kRoiSide = 160`, `src/main.cpp`).
   - Đặt camera sao cho **ô crop bên phải màn hình nằm gọn trong vùng ROI này**, biển chiếm khoảng 60–70% vùng, tương tự lúc train.
   - Nhãn chữ bên trái phải nằm ngoài ROI.
3. Nền video là màu xám chứ không đen, để độ sáng trung bình cả khung không rơi xuống dưới `dark_below = 25` (`frame_quality.h`) và firmware không báo nhầm "CAMERA BI CHE".
   - Tắt đèn phòng hoặc giảm độ sáng màn hình để bớt chói, như đã ghi trong `tinh_huong_thuc_te_va_tieu_chi_danh_gia.md`.
4. Ghi log Serial ngay từ lúc bấm phát, rồi đối chiếu dòng `CSV,alert` với cột `video_start_s` / `video_end_s` trong `demo_samples.csv`, để đếm:
   - **Đúng:** ca `DE`/`KHO` cảnh báo đúng lớp.
   - **Sót:** ca `DE`/`KHO` không cảnh báo.
   - **Nhầm lớp:** ca `DE`/`KHO` cảnh báo sai lớp.
   - **Báo nhầm:** ca `NEN` có cảnh báo.
5. Có thể dùng ảnh rời trong `images/` (512×512) thay cho video, nếu muốn giữ từng mẫu lâu hơn.
   - Muốn đổi thời gian giữ mỗi mẫu thì chạy lại với `--hold`; các cột thời gian trong CSV tự cập nhật theo.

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

- **Cần:** crop ROI v2 trong `01_dataset/roi_cls/` (Drive), `audit/roi_sequences/sign_sequences.csv` (PR #26) và `audit/issue25/clean_*.csv` (PR #29).
- **Lệnh trên ghi:**
  - `demo_samples.csv` và `contact_sheet.jpg` vào `01_dataset/audit/demo_bench/`;
  - nếu có `--export`: thêm `images/` và `demo_bench.mp4`.
- **Đổi mẫu:** sửa `selection.csv` rồi chạy lại.
