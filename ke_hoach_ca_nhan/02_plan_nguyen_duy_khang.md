# Kế hoạch công việc còn lại — Nguyễn Duy Khang (`26410055`)

- **Vai trò:** Dữ liệu (`01_dataset/`) và tăng cường ảnh thời tiết (`02_augmentation/`).
- **Cập nhật phần việc còn lại — tối 21/12/2026 (chốt trước bảo vệ 23/12/2026 — ưu tiên cao nhất):**
  - **Đã xong đến tối 21/12:** Hoàn tất toàn bộ dữ liệu Dataset v3 / ROI v2 (10 lớp biển + 1 lớp nền), PR #24 (`P.104/P.111`), PR #26 (63 mẫu demo bàn), PR #29 (tập sạch SIFT/FLANN), PR #35 (tập ngoài Roboflow), PR #36 (`ghi_chu_van_dap_du_lieu.md`); phần lọc mã nội bộ (`Issue #25`, `jbfbz`, `Data Contract`, `đóng băng`) trên Báo cáo, Slide 9 & 17 và cập nhật `LINK_TAI_DU_LIEU.txt` đã hoàn tất.
  - **Trước 15:00 ngày 22/12 (Bước 4):** Mở nhanh trên **Chrome ẩn danh** link Roboflow `https://universe.roboflow.com/vietnamese-traffic-signs-detection-jbfbz/vietnamese-traffic-signs-detection/dataset/7` để xác nhận xem/tải công khai bình thường và báo lại cho Hôn.
  - **Trước 20:00 ngày 22/12 (Mục 1.4.4 & Bước 7):**
    1. Đọc trước lời thoại **Slide 9 (`55 giây`)** trong [kich_ban_thuyet_trinh_10_phut.md](../06_reports_slides/kich_ban_thuyet_trinh_10_phut.md) và tự rà danh sách thuật ngữ Slide 9 & 17 (Mục 5 của [huong_dan_dien_tap_va_van_dap_buoc7.md](../06_reports_slides/huong_dan_dien_tap_va_van_dap_buoc7.md)).
    2. Ôn kỹ bộ 4 câu hỏi tủ phần Dữ liệu (Mục 4.2 tài liệu Bước 7: 10/12 lớp, rò rỉ cảnh SIFT/FLANN `7–14 pp`, `P.104/P.111`, quy trình 4 thời tiết `Albumentations`).
    3. Mở sẵn bộ thư mục/file chứng minh **5 giây** (Mục 3 tài liệu Bước 7): `02_augmentation/preview_samples/_grid_overview.jpg`, `03_models_benchmark/roi_data_audit/`, `01_dataset/classes.yaml`, `dataset_summary.md`, `issue25_tap_val_test_sach.md`, `02_augmentation/augment_weather.py`.
  - **20:00 – 21:00 ngày 22/12 (Bước 7):** Tham gia đủ 2 lượt diễn tập bấm giờ toàn nhóm & hỏi đáp nhanh 10 câu tủ.
  - **23/12/2026:** Trình bày **Slide 9**, hỗ trợ giải thích **Slide Phụ lục 17** khi thầy hỏi về dữ liệu ngoài, và trả lời Q&A phần Dữ liệu & Thời tiết.
- **Lịch sử cập nhật 17/12/2026 (giữ tham chiếu):**
  - **Đã xong đến 17/12:** hoàn tất PR #35 (khảo sát nguồn Dataset v4 & chấm tập ngoài `jbfbz`, đã đưa vào Slide 16) và PR #36 (`06_reports_slides/ghi_chu_van_dap_du_lieu.md` — 184 dòng ghi chú Q&A dữ liệu).
  - **Đến 19/12:** review chéo lần cuối bảng phân bố Dataset v3/ROI v2, tập sạch, `jbfbz` và diễn giải giới hạn trong Báo cáo Word, Slide 9 & Slide 16 (bảo đảm ảnh minh họa lấy từ `roboflow_vn` theo lưu ý giấy phép `vn_dashcam` tại `ghi_chu_van_dap_du_lieu.md`); chốt phản hồi review cho `ghi_chu_van_dap_du_lieu.md`.
  - **18–20/12:** phối hợp Duy xác nhận nguồn/nhãn bộ 63 mẫu demo bàn (PR #26) khi quay video thực tế.
  - **21–22/12:** tham gia tối thiểu 2 lượt diễn tập thuyết trình (Slide 9 đúng 65 giây) và Q&A phần dữ liệu, rò rỉ cảnh, lớp 4 `P.104`/`P.111` và tập ngoài `jbfbz`; xác nhận phần dữ liệu trước khi đóng băng tối `22/12`.
  - **Bàn giao cho Hôn:** xác nhận review chéo phần dữ liệu/giới hạn trong Word & Slide trước `19/12`.
- **Không làm lại:** thu thập thêm dữ liệu, đổi nhãn test hoặc trộn ảnh mới vào train/val/test sát ngày bảo vệ. Chỉ sửa nội dung/artefact khi phát hiện sai lệch có thể kiểm chứng.
- **Lưu ý:** Bảng công việc và lịch ngày ở các phần sau là kế hoạch nền lập trước 15/12; các đầu việc có hạn đã qua không còn là việc phải làm lại nếu đã có artefact, còn đầu việc chưa có bằng chứng được chuyển sang các hạn mới ở trên.
- **Thời gian thực hiện:** `08/12/2026` → `23/12/2026` (Bảo vệ ngày 23/12/2026).
- **Trạng thái hiện tại (cập nhật 12/12):**
  - Đã hoàn thành và merge lên `main`: `[K3]` (PR #14 `weather_test_analysis.md`), `[K4]` (PR #13), PR #18 chốt **10 lớp biển** (Dataset v3 `3.275` ảnh / `4.177` biển; ROI Crop v2 `5.977` crop 11 lớp), **`[K5]-1` (PR #24, đóng Issue #19)**: xác minh lớp 4 gồm `84` `P.104` + `465` biển ghép (`P.111`, không có `P.111a` đơn), **Issue #25 bước B phần dữ liệu (PR #29, merge `11/12`)**: rà mắt toàn bộ `107` nhóm cảnh val/test xuất `clean_val.csv` / `clean_test.csv` (`32%` ảnh val / `46%` ảnh test sạch), và **`[K5]-3` (PR #26, merge `12/12`)**: kiểm chứng `H1–H5` trên 4 CSV dự đoán FP32/INT8 (`62,0%` vs `88,4%` trên crop biển test sạch vs trùng), chốt bộ mẫu demo bàn test `63` crop sạch (`27` dễ + `24` khó + `12` nền) cho Duy (`[D8]-3`) kèm bộ unit test `01_dataset/tests` xanh 100%.
  - **Việc còn lại (`12–15/12`):** rà khớp phần Dữ liệu, kiểm chứng `H1–H5` & Giới hạn trong Báo cáo Word / Slide 9 cùng Hôn (`[K5]-4`, `14–15/12`) và hỗ trợ diễn tập demo.

---

## 1. Danh sách công việc còn lại

> **Trạng thái `12/12`:** Toàn bộ đầu việc dữ liệu lõi (`[K5]-1`, Issue #25 bước B PR #29, `[K5]-3` PR #26) đã hoàn tất và merge lên `main`. Việc còn lại của Khang là rà phần Dữ liệu & Giới hạn trong Báo cáo Word / Slide 9 (`[K5]-4`, `14–15/12`) cùng Hôn và hỗ trợ Duy chạy bộ mẫu bàn test `ce340_k5_3_demo_bench.zip`.

| Ưu tiên | Mã CV | Hạn chót | Đầu việc chi tiết | Cần chờ ai không? | Ai đang chờ mình? | Sản phẩm & Tiêu chí hoàn thành (DoD) |
| :-: | :---: | :---: | :--- | :--- | :--- | :--- |
| **P0** | `[K5]-1` | **09–10/12** | Xác minh **Issue #19** (`P.104` vs `P.111`/`P.111a`) & chốt gói `ce340_roi_cls_v2` | **Không chờ ai — làm ngay** (dữ liệu `raw/` & `processed/` đã có sẵn) | **Trung** (cần danh sách `P.104` để tách điểm riêng trong `[T9]-1`) & **Hôn** (đóng Issue #19) | Kiểm tra trực quan các mẫu lớp 4 (`roboflow_vn`: `39` `P.104`; `vn_dashcam`: `45` `P.104` + `465` `P.111`), xác nhận đúng mã QCVN (`P.111` / `P.111a`), xuất danh sách định danh ảnh `P.104` trong `val`/`test`. Comment & đóng **Issue #19**. Đảm bảo `ce340_roi_cls_v2.zip` trên Drive tải/giải nén sạch cho Trung. |
| **P1** | `[K5]-1` | **10/12** | Chốt bảng phân bố chi tiết **Dataset v3** & **ROI Crop v2** theo split | **Không chờ ai — làm ngay** (chỉ phụ thuộc kiểm tra Issue #19 ở trên) | **Hôn** (`bang_truy_vet_so_lieu.md`, Chương 3–4 Báo cáo & Slide 9) | Xuất đủ số liệu `train/val/test` cho 10 lớp biển (Dataset v3) và 11 lớp (`ce340_roi_cls_v2`, tách rõ `998` `other_sign` + `995` `scene` và `193` biển `< 12 px` bị bỏ); ghi chú rõ lý do bỏ `R.301a`, `W.209`, lớp hiếm (`vong_xuyen` `96` biển) và tỷ lệ `P.104`/`P.111`. |
| **P1** | `[K5]-2` | **10–12/12** | Thu thập & gán nhãn **tập kiểm tra camera `OV3660` độc lập** *(tùy chọn bổ sung)* | **Không chờ thầy.** Nếu nhóm làm thêm tập `OV3660` từ bo thật thì **chờ Duy** trích ảnh/video từ camera trên bo; nếu không kịp thì dùng log `CSV,alert` test bàn của Duy làm bằng chứng | **Trung** (`[T9]-3` đánh giá độc lập nếu có tập mới) & **Hôn** | Lập quy tắc chụp/quay (`OV3660` hoặc video đường phố rõ nguồn, ghi khoảng cách, góc, ánh sáng, nền); tách biệt hoàn toàn với `train/val/test` cũ kèm `manifest`; rà trùng lặp và loại ảnh mờ/hỏng có lý do (không chỉnh nhãn theo dự đoán model). Bàn giao trước **12/12**. |
| **P2** | `[K5]-3` | **13/12** | Tổng hợp ca lỗi theo lớp, điều kiện khó & chọn **bộ mẫu demo có kiểm soát** | **Có — chờ Trung** hoàn tất `[T9]-1` (`10/12`) và xuất confusion matrix / danh sách ảnh dự đoán sai của ROI Classifier 11 lớp | **Duy** (dùng bộ mẫu test bàn & quay video `[D8]-3` ngày `13–14/12`) & **Hôn** | Phối hợp Trung rà lỗi trên `val`/`test` (nhóm `toc_do_40/50/60`, `P.104`, `cam_quay_dau`, nhầm nền `background`); xuất CSV/Markdown ngắn các ảnh & biển báo mẫu đại diện (cả ca dễ lẫn ca khó) cho Duy kiểm thử bàn test. |
| **P1** | `[K5]-4` | **14–15/12** | Cập nhật phần Dữ liệu & Giới hạn trong Báo cáo / Slide + kiểm thử unit test | **Một phần:** chạy `pytest` & soạn phần dữ liệu **Không chờ ai**; rà khớp bản ghép cuối **chờ Hôn** dựng xong Báo cáo/Slide (`14/12`) | **Hôn** (đóng băng hồ sơ nộp ngày `15/12`) | Rà Chương 3 & Chương 4 (Dataset v3, `ce340_roi_cls_v2`, 4 tập weather test, chống rò rỉ frame, ghi rõ dự kiến 12 lớp nhưng thực tế chạy 10 lớp + 2 lớp thiếu đưa vào hướng phát triển) và Slide 9; pass `01_dataset/tests` và `02_augmentation/tests`; diễn tập & bảo vệ. |

---

## 2. Lịch thực hiện theo ngày

- **Thứ Tư `09/12`:** Nghe buổi học MS Teams về cách trình bày báo cáo & slide; ngay trong ngày kiểm tra mẫu `P.104`/`P.111` từ `raw/` và `processed/` cho **Issue #19**; xác nhận Trung đã giải nén và đọc đúng `ce340_roi_cls_v2.zip`.
- **Thứ Năm `10/12`:** Comment đóng **Issue #19** trên GitHub; gửi Trung danh sách định danh ảnh chứa `P.104` ở `val`/`test` (để đánh giá riêng `P.104` trong lớp 4) và gửi Hôn bảng thống kê phân bố chính thức của `Dataset v3` + `ROI Crop v2`. Nếu Duy trích sẵn clip/ảnh `OV3660` thực tế thì bắt đầu gán nhãn tập đối chứng riêng.
- **Thứ Sáu `11/12`:** Rà nhãn, kiểm tra trùng lặp ảnh camera mới (nếu thu); phối hợp Trung chuẩn bị nếu đánh giá nhánh định vị 1 lớp trước cổng `12/12`.
- **Thứ Bảy `12/12`:** Bàn giao tập ảnh kiểm tra camera độc lập (nếu có, kèm manifest) cho Trung & Duy phục vụ cổng kỹ thuật `12/12`.
- **Chủ Nhật `13/12`:** Phối hợp Trung phân tích lỗi theo lớp của ROI Classifier 11 lớp mới; lập danh sách mẫu biển chuẩn + ca khó đưa vào bộ test bàn của Duy.
- **Thứ Hai `14/12`:** Viết/rà phần nội dung Dữ liệu & Tăng cường thời tiết trong `Báo cáo Đồ án CE340 Nhóm 007.docx` và Slide 9; hỗ trợ nhóm diễn tập demo.
- **Thứ Ba `15/12`:** Chạy `pytest` sạch cho `01_dataset` và `02_augmentation`, kiểm tra lại quy ước `.gitignore` (không commit ảnh nặng vào Git), backup dữ liệu trên Drive.
- **Thứ Tư `23/12`:** Tham gia bảo vệ ngày 23/12/2026 (chuẩn bị sẵn câu trả lời Q&A về quy tắc chia chống rò rỉ theo cụm cảnh, lý do loại `R.301a`/`W.209`, cách xử lý `P.104`/`P.111` và tăng cường 4 kịch bản thời tiết).

---

## 3. Lệnh kiểm chứng trong repo

```powershell
# Chạy từ thư mục "Đồ án"
# 1. Kiểm tra lại toàn bộ unit test dữ liệu và augmentation
python -m pytest 01_dataset/tests 02_augmentation/tests -q

# 2. Kiểm tra tóm tắt phân bố Dataset v3 / ROI v2 (nếu chạy lại sau cập nhật)
python 01_dataset/remap_and_split.py --out 01_dataset/processed
python 01_dataset/build_roi_classifier_dataset.py --zip 01_dataset/ce340_roi_cls_v2.zip
```

> **Nguyên tắc dữ liệu bắt buộc:** Mọi ảnh chụp mới từ `OV3660` hoặc video thu thêm tuyệt đối **không trộn vào `train/val/test`** của `Dataset v3` / `ce340_roi_cls_v2`; không tự ý sửa nhãn tập `test` dựa trên dự đoán sai của mô hình.

- [x] Đóng Issue #19 (`P.104` / `P.111`) và gửi Trung danh sách mẫu `P.104` trước `10/12`. *(09–10/12: PR #24 đã merge lên `main`, kèm `audit/class4/bbox_provenance.csv` và đóng Issue #19.)*
- [x] Thực hiện bước B **Issue #25** (đã chốt A + B ngày 10/12): gom nhóm toàn cục `vn_dashcam`, kiểm tra bằng mắt nhóm nghi trùng và xuất `clean_val.csv` / `clean_test.csv` (ảnh + crop ROI, kèm số ảnh/bbox theo lớp). *(10/12: xem cả 107 nhóm val/test; tập sạch giữ `185/814` crop biển val và `150/401` crop biển test; `cam_re_trai` không còn mẫu sạch; xem [`01_dataset/issue25_tap_val_test_sach.md`](../01_dataset/issue25_tap_val_test_sach.md))*
- [x] Bảng phân bố `Dataset v3` & `ce340_roi_cls_v2` đã cập nhật cho Hôn (`dataset_summary.md`, `bang_truy_vet_so_lieu.md`, Hình 4.1).
- [ ] Tập kiểm tra `OV3660` độc lập (nếu chốt làm) có manifest đầy đủ trước `12/12`.
- [x] Hoàn thiện PR #26 (`[K5]-3`, kiểm chứng `H1–H5`) và gửi danh sách ca lỗi + mẫu demo bàn test cho Duy trước `13/12`. *(11/12: H1, H3 đúng; H4 đúng một nửa; H2 loại được một nguyên nhân; H5 sai. Trên crop biển test, FP32 đúng 62% crop sạch so với 88% crop trùng cảnh; điểm yếu là `toc_do_50` và `P.104` đứng riêng. Bộ mẫu demo gồm 63 crop sạch, có thêm cột dự đoán FP32/INT8.)*
- [x] Chuẩn bị bộ ghi chú vấn đáp dữ liệu (`PR #36`: `06_reports_slides/ghi_chu_van_dap_du_lieu.md`), tập kiểm tra ngoài Roboflow (`PR #35`, Slide 17), lọc sạch thuật ngữ nội bộ & kiểm thử `pytest` (`21/12/2026`).
- [ ] **Trước 15:00 ngày 22/12:** Mở thử link Roboflow trên Chrome ẩn danh xác nhận công khai bình thường và báo Hôn.
- [ ] **Trước 20:00 ngày 22/12:** Tự rà thuật ngữ Slide 9 & 17 (Mục 1.4.4), đọc lời thoại Slide 9 (`55s`), ôn 4 câu Q&A tủ và mở sẵn bộ thư mục chứng minh 5 giây.
- [ ] **20:00 ngày 22/12 & 23/12:** Tham gia đủ 2 lượt diễn tập bấm giờ cùng nhóm và bảo vệ phần Dữ liệu & Thời tiết.
