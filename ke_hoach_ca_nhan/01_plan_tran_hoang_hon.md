# Kế hoạch công việc còn lại — Trần Hoàng Hôn (`26410046`)

- **Vai trò:** Trưởng nhóm, điều phối tích hợp, driver ngoại vi (`OLED SH1106`, `Buzzer`, `LED`, `nút Mute`) và tổng hợp Báo cáo / Slide.
- **Cập nhật trạng thái — ngày 23/12/2026 (đã hoàn tất rà soát & đồng bộ trước bảo vệ):**
  - **Đã xong ngày 23/12/2026 (đồng bộ PR #48 & 5 điểm rà soát trước bảo vệ):** Merge PR `#48`, cập nhật [bang_truy_vet_so_lieu.md](../06_reports_slides/bang_truy_vet_so_lieu.md), sửa đủ 8 vị trí trong Quyển báo cáo `.docx`, sửa Slide 12 + Speaker Notes (`.pptx` & `slides_spec.json`), đồng bộ kịch bản thuyết trình 10 phút (`.md` + `.docx`) và tài liệu vấn đáp; cập nhật Mục lục / Danh mục hình-bảng Word (38 trang, 0 lỗi trường), xuất lại PDF báo cáo (`38` trang) và PDF Slide (`20` trang), chép đồng bộ sang `Nộp đồ án cuối kỳ/` khớp SHA-256 `100%` (giữ nguyên Video Demo nhúng `~53,3 MB` ở Slide 13).
- **Lịch sử cập nhật tối 21/12/2026 (giữ tham chiếu):**
  - **Đã xong đến tối 21/12:** Hoàn tất 100% phần trên máy của cả **7/7 bước** ([Kế hoạch chỉnh sửa đồ án trước bảo vệ CE340.md](../K%E1%BA%BF%20ho%E1%BA%A1ch%20ch%E1%BB%89nh%20s%E1%BB%ADa%20%C4%91%E1%BB%93%20%C3%A1n%20tr%C6%B0%E1%BB%9Bc%20b%E1%BA%A3o%20v%E1%BB%87%20CE340.md)): lọc sạch thuật ngữ nội bộ/văn phong AI trên Word, PDF và bộ **20 slide** (0 lỗi); chèn sơ đồ nối dây `Hình 3.2` & Slide 7; thêm Slide Phụ lục 20 và cập nhật Speaker Note Slide 15 (khớp SHA-256 sang `Nộp đồ án cuối kỳ/`); cập nhật Mục lục/Danh mục hình-bảng Word (38 trang, 79/79 link hợp lệ) & xuất PDF 38 bookmark; đồng bộ `LINK_TAI_DU_LIEU.txt` (HTTP 200), Excel tiến độ, `154 passed` + `d8_roi_preflight.py OK`; soạn đủ 3 bộ hướng dẫn Bước 3, Bước 6, Bước 7 (`huong_dan_dien_tap_va_van_dap_buoc7.md`) và đồng bộ kịch bản 10 phút (`.md` + `.docx`).
  - **Trước 15:00 ngày 22/12 (Bước 4):** Kiểm tra thư mục Google Drive nộp bài chính thức của lớp CE340 đã đủ `Đề cương chi tiết`, `Kế hoạch thực hiện...xlsx` (bản mới 21/12), `Báo cáo Tuần 4–8`, và kiểm tra quyền chia sẻ cho GVHD (`duypd@uit.edu.vn`) / *Bất kỳ ai có liên kết → Người xem*. Nhận xác nhận link Roboflow ẩn danh từ Khang.
  - **Trước 18:00 ngày 22/12 (Bước 5):** Nhận `Demo_CE340_Nhom007.mp4` + 2–3 ảnh mạch/OLED thật (Bước 3) và số đo `mA` nếu có (Bước 6) từ Duy → chèn ảnh vào **Mục 4.3.2** Word & **Slide 7** (cập nhật 7 vị trí `mA` cùng Sơn nếu có số thật), nhấn `F9` cập nhật lại Mục lục, xuất PDF lượt cuối cho Word & Slide, chép `Demo_CE340_Nhom007.mp4` vào `Nộp đồ án cuối kỳ/03 Sản phẩm/03 Video demo/`, tải đè toàn bộ lên Google Drive nộp lớp và `git push` lên nhánh `main`.
  - **Trước 20:00 ngày 22/12 (Mục 1.4.4 & Bước 7):** Copy tin nhắn hẹn họp (Mục 7 của [huong_dan_dien_tap_va_van_dap_buoc7.md](../06_reports_slides/huong_dan_dien_tap_va_van_dap_buoc7.md)) gửi nhóm; tự rà danh sách thuật ngữ Slide 1–3, 13–16; mở sẵn bộ file 5 giây (`Slide...pptx` tắt Presenter View, `Báo cáo...pdf`, `Demo_CE340_Nhom007.mp4`, `alert_policy.h`, `fig_wiring_diagram.png`, `Kế hoạch thực hiện...xlsx`).
  - **20:00 – 21:00 ngày 22/12 (Bước 7):** Chủ trì buổi họp diễn tập 60 phút đủ **5/5 thành viên** (test Share Screen & âm thanh video, chạy 2 lượt bấm giờ đạt `9:30–10:00` + `2–3p` demo, chốt Mục 1.4.4, hỏi đáp nhanh 10 câu tủ & test nhảy phím tắt Slide `16–20 + Enter`), sau đó **đóng băng toàn bộ hồ sơ**.
  - **23/12/2026:** Điều khiển slide xuyên suốt buổi bảo vệ, trình bày Slide 1–3 & 13–15, sẵn sàng chuyển ngay sang `Demo_CE340_Nhom007.mp4` nếu live demo có sự cố > 30 giây, và trả lời Q&A kiến trúc/HMI/quản lý nhóm.
- **Lịch sử cập nhật 17/12/2026 (giữ tham chiếu):**
  - **Đã xong đến 17/12:** hợp nhất PR #33–#36, hoàn tất Báo cáo Đồ án Word/PDF và bộ **16 slide** (gồm Slide 16 Q&A `jbfbz` + Speaker Notes, đã xóa hết placeholder), đóng gói `Nộp đồ án cuối kỳ/` tại commit `d81ea38` / `b2ca05b`, đồng bộ [bang_truy_vet_so_lieu.md](../06_reports_slides/bang_truy_vet_so_lieu.md) và kịch bản thuyết trình 10 phút ([`.md`](../06_reports_slides/kich_ban_thuyet_trinh_10_phut.md) + `.docx`) lên mốc `17/12` (`16 slide`).
  - **18/12:** nhận log đo sau PR #32 / dòng `mA` hoặc xác nhận bằng văn bản từ Duy để giữ nguyên số đo `8c72027` ngày 12/12; đôn đốc Duy kiểm tra nhánh che tay `CAMERA BI CHE` và quay video demo thực tế.
  - **19/12:** nhận kết quả review chéo từ Khang (dữ liệu/giới hạn), Trung (metric) và Sơn (TinyML/checksum); cập nhật các góp ý review có nguồn (nếu có).
  - **20/12:** bổ sung video vào các thư mục đang trống (`03 Sản phẩm/03 Video demo/` và `02 Trình bày/Video trình bày/` nếu cần), đồng bộ hai bản `Nộp đồ án cuối kỳ` (thư mục gốc và `Đồ án/`), chạy kiểm tra mở file Word/PDF/Slide trên máy khác và sao lưu bộ nộp.
  - **21–22/12:** điều hành ít nhất **2 lượt diễn tập** (bấm giờ chặt 10 phút cho Slide 1–14, chuyển người/chuyển slide, demo trực tiếp & chuyển fallback video, ôn Q&A); chạy lại kiểm thử `pytest` + `d8_roi_preflight.py` và **đóng băng** tài liệu/mã/model tối **22/12**.
  - **23/12:** điều phối nộp và bảo vệ theo lịch đã đăng ký; ghi nhận câu hỏi/góp ý sau buổi.
  - **Bàn giao cần nhận:** Duy (xác nhận PR #32 / `mA` trước `18/12`, video demo trước `20/12`); Khang, Trung, Sơn (review chéo Word/Slide trước `19/12`). Mục thiếu minh chứng giữ nguyên ghi chú `Chưa đo`/`Chưa xác minh`.
- **Lưu ý:** Bảng công việc và lịch ngày ở các phần sau là kế hoạch nền lập trước 15/12; các đầu việc có hạn đã qua không còn là việc phải làm lại nếu đã có artefact, còn đầu việc chưa có bằng chứng được chuyển sang các hạn mới ở trên.
- **Thời gian thực hiện:** `08/12/2026` → `23/12/2026` (đã đăng ký bảo vệ ngày `23/12/2026`).
- **Trạng thái hiện tại (cập nhật 11/12):**
  - Đã xong `[H9]`, `[H10]`: kiểm tra `295/295` SHA256 gói Tuần 6, hợp nhất PR #13–#18 lên `main`, mở Issue #19 (`P.104`/`P.111`), dựng khung `Báo cáo Đồ án CE340 Nhóm 007.docx`, bộ `15` Slide thuyết trình, các biểu đồ 300 DPI, lập `bang_truy_vet_so_lieu.md` và xuất bản `Báo cáo Tuần 7 CE340.docx` / `.pdf`.
  - Đã xong (`09–11/12`, `[H11]`): hợp nhất PR #20–#24, #27, **PR #29** (`clean_val.csv`/`clean_test.csv` cho Issue #25 B) & **PR #30** (chấm sạch ROI/YOLO + 4 kịch bản thời tiết YOLO, đã review & vá `BGR→RGB` / `summary.csv` / POSIX paths), đẩy commit `1817477` xuất đủ 4 tệp CSV dự đoán từng crop FP32 & INT8 (gỡ chặn **PR #26** `[K5]-3`), đối chiếu tập sạch ROI khớp 100% ([`issue25_roi_clean_split_check.md`](../06_reports_slides/issue25_roi_clean_split_check.md)), sinh thêm 2 biểu đồ Tuần 8 300 DPI ([`generate_week8_figures.py`](../06_reports_slides/generate_week8_figures.py): `Hình 4.3` ROI đầy đủ vs sạch & `Hình 4.4` YOLO 4 thời tiết) và chèn trực tiếp vào Báo cáo Word kèm cập nhật tự động Mục lục / Danh mục hình-bảng qua Word, nhúng đầy đủ **Speaker Notes cho `15/15` Slide**, lập kịch bản demo / Q&A / dự thảo Cổng kỹ thuật `12/12` ([`kich_ban_demo_va_thuyet_trinh.md`](../06_reports_slides/kich_ban_demo_va_thuyet_trinh.md)) và đồng bộ kế hoạch cá nhân của cả 5 thành viên về mốc `11/12`.

---

## 1. Danh sách công việc còn lại

> **Làm NGAY (`11/12`, KHÔNG chờ ai):** Điền ghi chú yêu cầu trình bày buổi `09/12` & xác nhận ngày bảo vệ đã đăng ký; đôn đốc sát đường găng `[D8]-2` (Duy đo bo thật ROI INT8 + `mA` + soak 30p) và nhắc Khang bỏ Draft **PR #26** (đã có 4 CSV dự đoán); chuẩn bị chốt cổng kỹ thuật `12/12`.

| Ưu tiên | Mã CV | Hạn chót | Đầu việc chi tiết | Cần chờ ai không? | Ai đang chờ mình? | Sản phẩm & Tiêu chí hoàn thành (DoD) |
| :-: | :---: | :---: | :--- | :--- | :--- | :--- |
| **P0** | `[H10]` | **23h59 08/12** *(Hôm nay)* | Nộp **Báo cáo Tuần 7** & tự chốt phạm vi nội bộ (`10` lớp + ROI `11` lớp) | **Không chờ ai — làm ngay** | Giảng viên (hạn Tuần 7) & **cả nhóm** (để chạy thẳng luôn từ tối `08/12`) | Nộp đúng hạn `06_reports_slides/Báo cáo Tuần 7 CE340.pdf`; thông báo chốt trong nhóm: chạy thực tế `10` lớp (ghi dự kiến `12` lớp, `2` lớp thiếu vào hướng phát triển; cập nhật/báo ngắn Đề cương nếu nộp lại), ưu tiên số 1 là **ROI 11 lớp INT8 + đo bo/mA**; `YOLO 640` là tùy chọn phụ sau khi xong ROI. |
| **P0** | `[H11]` | **09/12** | Dự buổi học **cách trình bày báo cáo & slide** và xác nhận lịch bảo vệ đã đăng ký ngày `23/12/2026` | **Có — chờ đến giờ học MS Teams `09/12`** của ThS. Phan Đình Duy *(chỉ nghe cách trình bày & đăng ký lịch, không phải xin duyệt phạm vi)* | Cả nhóm (chốt ngày bảo vệ trong 3 đợt `23/12`, `23/12`, `30/12` & chỉnh format slide/báo cáo) | Ghi chú yêu cầu trình bày slide/báo cáo của thầy; cùng nhóm chọn & điền link đăng ký ngày báo cáo (mặc định nhắm **Đợt 1 `23/12`**, hoặc `23/12` nếu muốn thêm thời gian đo). |
| **P1** | `[H11]` | **09–14/12** | Quản trị tiến độ, cập nhật `bang_truy_vet_so_lieu.md` & giữ `main` sạch | **Có (theo từng đợt PR)** — chờ PR/log từ **Sơn** (`[S5]` `09/12`, `[S6]` `11/12`, `[S8]` `12–14/12`), **Khang** (`[K5]-1` `10/12`), **Trung** (`[T9]-1` `10/12`, `[T9]-2` `11/12`), **Duy** (`[D8]-2` `13/12`) | **Chính Hôn** (lấy số đã kiểm chứng đưa vào Báo cáo & Slide) | Cập nhật `06_reports_slides/bang_truy_vet_so_lieu.md` theo từng mốc bàn giao. Review/merge PR lên `main`, không để `.zip`/`.pt`/`.keras` lọt vào Git; mọi số liệu thiếu nguồn giữ nhãn `Chưa đo`/`N/A`. |
| **P1** | `[H11]` | **12/12** *(Cổng kỹ thuật)* | Chốt cấu hình demo cuối & nhận bàn giao INT8 sang bo | **Có — chờ Sơn** giao `.h` 11 lớp (`[S8]`) cho Duy và **Trung + Duy** báo kết quả test (`[T9]-3`, có giữ `auto_roi` hay không) | **Duy** & cả nhóm (khóa cấu hình firmware demo bảo vệ) | Khóa dứt điểm cấu hình chạy demo (ROI kiểm soát trên bàn test + log `CSV,alert`, hoặc kèm detector 1 lớp nếu đạt trên bo). |
| **P1** | `[H12]` | **10–14/12** | Hoàn thiện **Báo cáo Đồ án cuối kỳ** (`Báo cáo Đồ án CE340 Nhóm 007.docx` + xuất PDF) | **Một phần:**<br>- Rà chữ Phương pháp/Dữ liệu/Giới hạn (12 dự kiến → 10 thực tế) & chỉnh bố cục theo buổi `09/12`: **Không chờ ai**<br>- Điền Bảng 4.1: chờ **Trung** (`10–11/12`)<br>- Điền Bảng 4.2, ảnh mạch/OLED, log `CSV,alert`, biểu đồ soak/mA & `P206`: chờ **Sơn** + **Duy** (`11–14/12`) | Cả nhóm rà soát chéo (`15/12`) & nộp Giảng viên | Xóa sạch mọi placeholder `[CẬP NHẬT]`, `[CẬP NHẬT TUẦN 7–8]`, `[CẬP NHẬT TUẦN 8]` (ở **Bảng 4.1**, **Bảng 4.2**, **Mục 4.2 đoạn P206**, **Mục 5.1 đoạn P213**); chèn ảnh nguyên mẫu mạch/hộp, ảnh OLED SH1106, `pareto_tradeoff.png` và biểu đồ `bench_report.py` mới; rà chính tả, bảng biểu, trích dẫn IEEE. |
| **P2** | `[H12]` | **13–14/12** | Cập nhật **15 Slide**, phối hợp test ngoại vi & quay **video demo 1–2 phút** | **Có — chờ Duy** chốt cấu hình chạy ổn định `[D8]-2` (và chờ **Trung, Sơn** chốt số liệu Slide 10–11) | Cả nhóm (diễn tập `14–15/12` & dự phòng bảo vệ) | Đồng bộ **Slide 10, 11, 12** (và Slide 15 nếu cần) khớp 100% số liệu trong Báo cáo & mẫu thầy hướng dẫn ngày `09/12`; hỗ trợ Duy kiểm tra OLED/LED/Buzzer/Mute thực tế; cùng nhóm quay video demo 1–2 phút có kèm log. |
| **P0** | `[H12]` | **15/12** | Diễn tập, kiểm thử toàn bộ repo & đóng băng bản nộp | **Có — chờ cả 4 thành viên** (`Khang, Trung, Sơn, Duy`) merge xong PR cuối và có mặt diễn tập | Toàn nhóm sẵn sàng bảo vệ | Chạy sạch toàn bộ unit test Python & kiểm tra build firmware; cập nhật `README.md` và `Kế hoạch thực hiện Đồ án CE340 Nhóm 007.xlsx` lên 100%; sao lưu bộ nộp (Word/PDF, Slide, Video, weights/log) ngoài Git. |

---

## 2. Lịch thực hiện theo ngày

- **Thứ Ba `08/12` (Tối):** Nộp `06_reports_slides/Báo cáo Tuần 7 CE340.pdf` trước **23h59**; chốt luôn trong nhóm: chạy thực tế 10 lớp (12 dự kiến, 2 lớp thiếu đưa vào hướng phát triển; cập nhật lại Đề cương nếu nhóm nộp lại) + ưu tiên ROI 11 lớp, không chờ hỏi thầy ngày mai mới làm.
- **Thứ Tư `09/12`:** Tham gia buổi học MS Teams nghe thầy hướng dẫn **cách trình bày báo cáo và slide** và theo dõi link đăng ký ngày báo cáo (`23/12`, `23/12`, `30/12`). Rà lại Đề cương (nếu update lại bản 10 lớp / ghi chú 12→10) và bắt đầu cập nhật khung chữ Báo cáo.
- **Thứ Năm `10/12`:** Đôn đốc đóng **Issue #19** (`Khang`) và khóa gói **ROI Classifier 11 lớp FP32** (`Trung`); cập nhật `bang_truy_vet_so_lieu.md` phần dữ liệu & FP32; kiểm tra Duy đã có USB tester.
- **Thứ Sáu `11/12`:** Review PR `[S6]` (Pruning/Pareto SSD) của Sơn và cập nhật khung chữ phần Phương pháp / Dữ liệu / Giới hạn trong `Báo cáo Đồ án CE340 Nhóm 007.docx` theo đúng phong cách trình bày thầy hướng dẫn ngày `09/12`.
- **Thứ Bảy `12/12`:** Chốt **Cổng kỹ thuật `12/12`**: nhận bàn giao ROI Classifier 11 lớp INT8 (`[S8]`) sang Duy (`[D8]-2`), khóa cấu hình demo cuối cùng.
- **Chủ Nhật `13/12`:** Nhận log đo bo thật, dòng `mA`, soak 30 phút, log `CSV,alert` (`Duy`) + bảng Pareto hoàn chỉnh (`Sơn`) → điền kín Bảng 4.1 & 4.2 trong Báo cáo; phối hợp Duy quay video demo bàn test & chụp ảnh OLED/mạch hoàn chỉnh.
- **Thứ Hai `14/12`:** Chèn đầy đủ ảnh/biểu đồ mới vào Báo cáo Word; cập nhật **Slide 10–12** (`Slide Báo cáo Đồ án CE340 Nhóm 007.pptx`); cùng cả nhóm diễn tập thuyết trình & demo phần cứng từ lúc cấp nguồn đến lúc cảnh báo.
- **Thứ Ba `15/12`:** Rà soát chéo toàn bộ hồ sơ với 1 thành viên khác, xuất bản PDF cuối cùng của Báo cáo đồ án, kiểm tra `pytest`/build sạch trên `main`, backup weights/log/video, hoàn thiện checklist phát hành.
- **Thứ Hai `23/12/2026`:** Bảo vệ nghiệm thu đã đăng ký (mang sẵn video demo dự phòng + dây nguồn ổn định + tài liệu truy vết số liệu cho phần Q&A).

---

## 3. Lệnh & Danh mục kiểm tra cuối trước khi đóng băng (`15/12`)

```powershell
# Chạy từ thư mục "Đồ án" để kiểm tra toàn bộ unit test Python sạch trên main
python -m pytest 01_dataset/tests 02_augmentation/tests 03_models_benchmark/tests 04_tinyml_optimization/tests -q

# Kiểm tra các vị trí còn placeholder trong Báo cáo Word (kỳ vọng ra rỗng)
python -c "import docx; d=docx.Document('06_reports_slides/Báo cáo Đồ án CE340 Nhóm 007.docx'); print([p.text[:80] for p in d.paragraphs if 'CẬP NHẬT' in p.text.upper() or 'TBD' in p.text.upper()])"

# Kiểm tra git sạch, không lọt file nặng (.zip/.pt/.keras)
git status
```

- [x] Nộp Báo cáo Tuần 7 PDF trước `23h59 08/12`.
- [x] Ghi chú yêu cầu trình bày báo cáo/slide từ buổi `09/12`; bảo vệ đã đăng ký ngày `23/12/2026`; cổng kỹ thuật `12/12` đã ghi nhận.
- [x] `bang_truy_vet_so_lieu.md` và kịch bản thuyết trình 10 phút (`.md` + `.docx`) đã đồng bộ đến mốc `17/12/2026` (gồm PR #26, #29–#30, #33–#36 và bộ `16 slide`).
- [x] Đã thay 5 vị trí placeholder `[CẬP NHẬT]` trong Báo cáo bằng kết quả bo ngày 12/12 và xuất PDF vào gói `Nộp đồ án cuối kỳ/` (`b2ca05b`).
- [x] `Slide Báo cáo Đồ án CE340 Nhóm 007.pptx` đã đổi lịch bảo vệ sang `23/12/2026`, cập nhật số đo bo 12/12, thêm Slide 16 Q&A `jbfbz`, xuất PDF và đóng gói `Nộp đồ án cuối kỳ/` (`b2ca05b`).
- [x] Đã hoàn tất lọc AI-isms/changelog, chèn sơ đồ nối dây `Hình 3.2` & Slide 7, thêm Slide Phụ lục 20, cập nhật Mục lục Word (79/79 link), xuất PDF đợt 1, đồng bộ `Nộp đồ án cuối kỳ/`, chạy `pytest` (`153 passed`) + `d8_roi_preflight.py OK`, và soạn đủ 3 tài liệu Bước 3/6/7 (`21/12/2026`).
- [x] **22–23/12/2026:** Đã ghép ảnh mạch/OLED thật, chép `Demo_CE340_Nhom007.mp4` (`2:18`) vào gói nộp & nhúng Slide 13, đồng bộ PR `#47`–`#48` và 5 điểm rà soát cuối cùng trên Quyển (`.docx`/`.pdf` `38` trang), Slide (`.pptx`/`.pdf` `20` trang), Kịch bản 10 phút và tài liệu vấn đáp; khớp SHA-256 `100%` sang `Nộp đồ án cuối kỳ/`.
- [ ] **23/12/2026 (trước giờ bảo vệ):** Kiểm tra bản đồng bộ cuối trên Google Drive nộp lớp CE340, chạy bước kiểm chứng cuối (Bước 7) và push lên nhánh `main` sau khi chốt.
