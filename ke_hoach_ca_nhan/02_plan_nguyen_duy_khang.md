# Kế hoạch công việc còn lại — Nguyễn Duy Khang (`26410055`)

- **Vai trò:** Dữ liệu (`01_dataset/`) và tăng cường ảnh thời tiết (`02_augmentation/`).
- **Thời gian thực hiện:** `08/12/2026` → `16/12/2026` (Bảo vệ Đợt 1).
- **Trạng thái hiện tại (cập nhật 11/12):**
  - Đã hoàn thành và merge lên `main`: `[K3]` (PR #14 `weather_test_analysis.md`), `[K4]` (PR #13), PR #18 chốt **10 lớp biển** (Dataset v3 `3.275` ảnh / `4.177` biển; ROI Crop v2 `5.977` crop 11 lớp), **`[K5]-1` (PR #24, đóng Issue #19)**: xác minh lớp 4 gồm `84` `P.104` + `465` biển ghép (`P.111`, không có `P.111a` đơn), và **Issue #25 bước B phần dữ liệu (PR #29, merge `11/12`)**: rà mắt toàn bộ `107` nhóm cảnh val/test xuất `clean_val.csv` / `clean_test.csv` (`32%` ảnh val / `46%` ảnh test sạch) kèm `43` unit test ở `01_dataset/tests`.
  - **Đã gỡ chặn PR #26 từ commit `1817477` (`11/12`):** đủ 4 tệp CSV dự đoán từng crop FP32 & INT8 (`03_models_benchmark/roi_classifier/roi_classifier_predictions_{val,test}.csv` và `04_tinyml_optimization/roi_classifier_int8_predictions_{val,test}.csv`) đã có sẵn trên `main` (và PR #30 đã chấm sạch xong khớp 100%).
  - **Việc còn lại (`11–15/12`):** (1) hoàn thiện kiểm chứng giả thuyết `H1–H5`, chốt bộ mẫu test bàn đại diện (ca dễ + ca khó) gửi Duy và bỏ Draft **PR #26** (`[K5]-3`) trước `13/12`; (2) rà khớp phần Dữ liệu & Giới hạn trong Báo cáo Word / Slide 9 cùng Hôn (`[K5]-4`, `14–15/12`).

---

## 1. Danh sách công việc còn lại

> **Làm NGAY (`11/12`, KHÔNG chờ ai):** PR #24, PR #29 và commit `1817477` đều đã merge lên `main`! Khang hãy kéo `main` mới nhất về nhánh PR #26 (`[K5]-3`), chạy kiểm chứng `H1–H5` trên 4 file CSV dự đoán FP32/INT8, chốt danh sách mẫu biển test bàn cho Duy và bỏ Draft **PR #26** trước `13/12`.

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
- **Thứ Tư `16/12`:** Tham gia bảo vệ Đợt 1 (chuẩn bị sẵn câu trả lời Q&A về quy tắc chia chống rò rỉ theo cụm cảnh, lý do loại `R.301a`/`W.209`, cách xử lý `P.104`/`P.111` và tăng cường 4 kịch bản thời tiết).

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
- [ ] `pytest 01_dataset/tests 02_augmentation/tests` pass 100%, hoàn thiện phần Dữ liệu trong Báo cáo/Slide trước `15/12`.
