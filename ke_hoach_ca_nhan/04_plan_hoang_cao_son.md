# Kế hoạch công việc còn lại — Hoàng Cao Sơn (`25730061`)

- **Vai trò:** Tối ưu hóa TinyML (`04_tinyml_optimization/`: PTQ Full INT8, thử Structured Pruning 20%–40% và phân tích Pareto).
- **Cập nhật phần việc còn lại — tối 21/12/2026 (chốt trước bảo vệ 23/12/2026 — ưu tiên cao nhất):**
  - **Đã xong đến tối 21/12:** Hoàn tất nén Full INT8 ROI 11 lớp (`0,99 MB`, giảm `63,94%`, `roi_int8_evidence.py`), khảo sát Pruning (chưa thành công), đo tối ưu bổ sung (`ESP-NN 1.6.0` `5,6 FPS` & `Student KD 64×64` `19,9 FPS` / `182 KB` SRAM); đã lọc sạch mã nội bộ `S8` và các câu changelog khỏi Phụ lục, Bảng 4.2, Slide 5, 11, 12, 18, 19; đã chốt lập luận năng lượng `E = P × t` (INT8 nhanh `16,7×` ⇒ giảm ~15–17× năng lượng/khung) trong [huong_dan_do_dong_va_van_dap_buoc6.md](../05_firmware_esp32s3/huong_dan_do_dong_va_van_dap_buoc6.md).
  - **12:00 – 17:00 ngày 22/12 (Bước 6 — có điều kiện):**
    - *Nếu Duy mượn được USB tester trước `12:00`:* phối hợp Hôn điền số đo thật `Idle/Active (mA)` vào `roi_classifier_model_int8.json`, Bảng 4.2 Word và Slide 11 trước `18:00`.
    - *Nếu không mượn được:* giữ nguyên khai báo trung thực `Chưa đo` và chốt Phương án B (Q&A Datasheet + `E = P × t`).
  - **Trước 20:00 ngày 22/12 (Mục 1.4.4 & Bước 7):**
    1. Đọc trước lời thoại **Slide 4 (`35s`), Slide 5 (`45s`), Slide 11a (`35s`), Slide 12 (`40s`)** trong [kich_ban_thuyet_trinh_10_phut.md](../06_reports_slides/kich_ban_thuyet_trinh_10_phut.md) và tự rà thuật ngữ phần mình (Mục 5 của [huong_dan_dien_tap_va_van_dap_buoc7.md](../06_reports_slides/huong_dan_dien_tap_va_van_dap_buoc7.md)).
    2. Ôn kỹ bộ câu hỏi tủ TinyML (Mục 4.3 tài liệu Bước 7 & Mục 2.2 tài liệu Bước 6): công thức $r = S(q - Z)$, vai trò 150 ảnh calibration, vì sao file giảm `63,9%` chứ không `75%` (`218 KB` per-channel cho `18.632` kênh), vì sao mất điểm ở `W.245`, vì sao Pruning sụp, vì sao chọn giữ ROI chính `27/27` thay vì Student KD `24/27`, và tác động INT8 lên năng lượng/khung.
    3. Mở sẵn bộ file chứng minh **5 giây** (Mục 3 tài liệu Bước 7): thư mục `Nộp đồ án cuối kỳ/03 Sản phẩm/02 Mã nguồn/AI_TinyML/04_tinyml_optimization/` (`traffic_sign_model_int8.tflite` `1.038.768 B` & `.h` `6,49 MB`), `roi_int8_evidence.json`, `pareto_tradeoff.png`, và mở sẵn Terminal với lệnh chạy kiểm chứng `roi_int8_evidence.py`.
  - **20:00 – 21:00 ngày 22/12 (Bước 7):** Tham gia đủ 2 lượt diễn tập bấm giờ (lưu ý chuyển lời mượt cùng Duy tại Slide 11a → 11b → 12) & vấn đáp nhanh.
  - **23/12/2026:** Trình bày **Slide 4, 5, 11a, 12**, giải thích **Slide Phụ lục 18–19** khi thầy hỏi và bảo vệ Q&A phần TinyML.

> **Cập nhật 18/12/2026 (sau góp ý của thầy ở buổi 8):** số chuẩn ROI INT8 lấy từ `04_tinyml_optimization/roi_int8_evidence.py` (CSV đóng băng): Top-1 val 86,08% (−1,96 pp), test 77,74% (−4,15 pp); file 0,99 MB giảm 63,94% so với FP32 `.tflite` (không dùng 70,07% vs `.keras`). Pruning chỉ là masking một lần, chưa fine-tune, mAP SSD sụp → ghi là **chưa thành công**, không phải kết quả đã hoàn thành.
- **Lịch sử cập nhật 17/12/2026 (giữ tham chiếu):**
  - **Đã xong đến 17/12:** hợp nhất **PR #34 (`[S9]`)** đồng bộ `04_tinyml_optimization/roi_classifier_model_int8.json` (`tflm_device_verified: true` theo log 12/12 trước PR #32, `post_pr32_reverified: false`, `current_ma: null`), cập nhật `quantization_tradeoff_report.md`, `roi_int8_validation_report.md` và đối chiếu checksum SHA-256 trong gói nộp `b2ca05b` (`8400f48a...` / `6a44f2c9...`).
  - **18–19/12:** theo dõi bàn giao của Duy ngày `18/12`; chỉ cập nhật `post_pr32_reverified` hoặc `current_ma` trong JSON/báo cáo nếu có log đo thật mới (nếu không có, giữ nguyên `false`/`null`). Review chéo lần cuối Bảng 4.2 Word & Slide 11 trước `19/12`.
  - **Kiểm thử trước đóng băng (`20–22/12`):** chạy `pytest 04_tinyml_optimization/tests` và `python 05_firmware_esp32s3/tools/d8_roi_preflight.py` nếu có thay đổi metadata/header trước khi đóng băng tối `22/12`.
  - **21–22/12:** tham gia tối thiểu 2 lượt diễn tập (Slide 4, Slide 5 và phần đầu Slide 11); chuẩn bị Q&A về PTQ Full INT8, `scale/zero_point`, vì sao one-shot L1 masking làm tụt mAP, khác biệt host (`0,52 ms`) vs bo thật (`283,6 ms` Invoke / `301,7 ms` pipeline) và giới hạn chưa đo `mA`.
  - **23/12:** trình bày phần TinyML và trả lời Q&A bảo vệ.
- **Lưu ý:** Bảng công việc và lịch ngày ở các phần sau là kế hoạch nền lập trước 15/12; các đầu việc có hạn đã qua không còn là việc phải làm lại nếu đã có artefact, còn đầu việc chưa có bằng chứng được chuyển sang các hạn mới ở trên.
- **Thời gian thực hiện:** `08/12/2026` → `23/12/2026` (Bảo vệ ngày 23/12/2026).
- **Trạng thái hiện tại (cập nhật 11/12):**
  - Đã hoàn tất và merge đủ 3 PR Tuần 8 lên `main`: **`[S5]` (PR #20)** đồng bộ `tflm_device_verified: true` cho SSD INT8 theo `[D6]`; **`[S6]` (PR #22)** hoàn thành khảo sát Structured Pruning 20%–40% và Pareto trên `mobilenetv2_ssd.keras` thật; **`[S8]` (PR #23)** nén Full INT8 cho ROI Classifier 11 lớp (`0,99 MB`, giảm `63,94%` so với FP32 `.tflite`, `6/6` ops ESP-NN, val Top-1 `86,08%`, test `77,74%` theo CSV đóng băng) kèm đánh giá khả thi YOLOv8n VR-TSD.
  - **Cập nhật `11/12`:** Hôn đã xuất sẵn `roi_classifier_int8_predictions_val/test.csv` (commit `1817477`), Khang đã merge **PR #29** (`clean_val.csv`/`clean_test.csv`) và **PR #30** (Trung) đã xác nhận khớp tuyệt đối (`0,00 pp`) số tập sạch ROI INT8 với đối chiếu của `[H11]` (`68,09%` Top-1 / `66,32%` F1 trên test sạch `235` crop); nguyên nhân chênh nhẹ giữa CSV `1817477` (`quantize_tensor/lroundf` khớp firmware) và báo cáo `PIL` PR #23 đã được làm rõ ở PR #26.
  - **Việc còn lại:** phối hợp Duy nạp đo bo thật `[D8]-2` để cập nhật `tflm_device_verified: true` cùng bảng/biểu đồ Pareto cuối cùng (không cần điều tra lại chênh lệch CSV INT8, chỉ cần ghi nhận số liệu tập sạch khi chốt báo cáo TinyML).

---

## 1. Danh sách công việc còn lại

> **Làm NGAY (`11/12`, KHÔNG chờ ai):** Đồng hành hỗ trợ **Duy** nạp đo bo thật `[D8]-2` (ROI 11 lớp INT8 + `mA` + soak 30 phút). Số tập sạch ROI INT8 đã chốt thống nhất giữa PR #30 và `[H11]`. Sau khi Duy xong `[D8]-2`, cập nhật `tflm_device_verified: true` & Pareto cuối.

| Ưu tiên | Mã CV | Hạn chót | Đầu việc chi tiết | Cần chờ ai không? | Ai đang chờ mình? | Sản phẩm & Tiêu chí hoàn thành (DoD) |
| :-: | :---: | :---: | :--- | :--- | :--- | :--- |
| **P0** | `[S5]` | **09/12** *(Làm ngay)* | Đồng bộ trạng thái xác minh bo cho SSD INT8 | **Không chờ ai — làm ngay** (log `[D6]` `d6_2026-12-04_ssd.md` khớp `8aab8e5c...` đã có sẵn trên `main`) | **Hôn** (review PR & đóng mục `[S5]` trong `bang_truy_vet_so_lieu.md`) | Cập nhật `"tflm_device_verified": true` trong `04_tinyml_optimization/traffic_sign_model_int8.json` (kèm ghi chú kiểm chứng `[D6]` ngày `04/12/2026`, `ESP32-S3-CAM N16R8`) và mở PR. |
| **P1** | `[S6]` | **09–11/12** | Chạy **Structured Pruning (20%, 30%, 40%)** trên `mobilenetv2_ssd.keras` thật & dựng khung Pareto | **Không chờ ai để chạy Pruning & đo mAP** (`mobilenetv2_ssd.keras` đã có trong `Week6_T5_T6`; số đo bo `[D6]` đã có).<br>**Riêng cột dòng `mA` trên bo: chờ Duy** đo bằng USB tester (`09–13/12`). | **Hôn** (điền các ô `[CẬP NHẬT]` dòng `SSD Pruned + INT8` ở Bảng 4.2 Báo cáo) | Chạy `prune_and_tradeoff.py prune --ratios 0.2 0.3 0.4` đo độ nhạy `mAP@0.5` (và thu gọn `alpha`/fine-tune nếu làm bước vật lý), lập `tradeoff_results.csv`, chạy `pareto` xuất `pareto_tradeoff.png`, `pareto_summary.json` và điền kín bảng trong `quantization_tradeoff_report.md` (cột chưa đo thật ghi rõ `N/A`, không bịa số). |
| **P0** | `[S8]` | **10–12/12** | Nén **Full INT8 cho ROI Classifier 11 lớp** từ Trung & đối chiếu FP32/INT8 | **Có — CHỜ TRUNG** (`[T9]-1`, hạn `10/12`) bàn giao gói `saved_model/` (`batch=1`, `[1, 11]`) + `calibration/` 150 ảnh từ `train`. *(Bị chặn hoàn toàn nếu chưa có model 11 lớp từ Trung)*. | **Duy** (`[D8]-2` bị chặn 100% đến khi Sơn giao `traffic_sign_model_int8.h`) | Kiểm tra đầu vào (`SHA256SUMS.txt`, `classes.txt` 11 lớp, input `[-1, 1]`, `batch=1`, output `[1, 11]`). Chạy `quantize_real_model.py --branch tf` với **`saved_model/`** và **`calibration/`**. Kiểm tra: nén `>= 70%`, `100%` ops TFLM/ESP-NN, `dtype=int8`. Đánh giá **FP32 vs INT8 trên tập `val` của `ce340_roi_cls_v2`** (Top-1, Macro-F1, `Δ`, nhầm nền) & test bằng `tflite-micro` Python nếu có. Giao `.tflite`, `.h` (`alignas(16)`), `.json` + báo cáo sai lệch val cho Duy chậm nhất **12/12**. |
| **P1** | `[S8]` | **12–13/12** | Hỗ trợ Duy nạp & xác minh runtime trên ESP32-S3 thật | **Có — chờ Duy** nạp file `.h` lên bo thật và gửi log Serial `AllocateTensors()` / `Invoke()` (`[D8]-2`). Nếu Arena > 512 KB SRAM hoặc latency `>= 150 ms`, phối hợp **Trung** lấy bản nhẹ hơn (`α=0,35` hoặc `96×96`). | **Duy** (để chạy soak 30 phút & demo) & **Hôn** | Xác nhận bo thật cấp phát & `Invoke()` thành công, không lỗi op/shape; nếu phải đổi sang bản nhẹ hơn (`α=0,35` / `96×96`), nén lại và xuất `.h` kịp trong ngày. |
| **P2** | `[S8]` | **13–14/12** | Hoàn thiện bảng Pareto cuối, `quantization_tradeoff_report.md` & số liệu Báo cáo | **Có — chờ Duy** chốt xong số đo thật cuối (`FPS`, `Latency`, `Arena`, `mA`) của ROI Classifier 11 lớp INT8 (`[D8]-2`, `13/12`) | **Hôn** (điền kín Bảng 4.2 Báo cáo & Slide 11 trước `15/12`) | Cập nhật `tradeoff_results.csv` với đủ điểm thật, chạy lại `prune_and_tradeoff.py pareto` xuất `pareto_tradeoff.png` bản cuối; cập nhật `"tflm_device_verified": true`; gửi số liệu Bảng 4.2 cho Hôn; pass `pytest 04_tinyml_optimization/tests -v`. |

---

## 2. Lịch thực hiện theo ngày

- **Thứ Tư `09/12`:** Ngay đầu ngày sửa `"tflm_device_verified": true` trong `04_tinyml_optimization/traffic_sign_model_int8.json` (theo `[D6]`) và mở PR `[S5]`. Tham dự buổi học MS Teams nghe hướng dẫn trình bày báo cáo/slide. Chiều/tối giải nén `mobilenetv2_ssd.keras` trong `Week6_T5_T6` và chạy `prune_and_tradeoff.py prune` (mức 20%, 30%, 40%) trên Colab.
- **Thứ Năm `10/12`:** Đo `mAP@0.5` của các bản SSD Pruned 20/30/40% (chú thích rõ mức nào đo sensitivity masking trên host, mức nào thu hẹp kênh vật lý); nhận gói **ROI Classifier 11 lớp FP32** từ Trung và kiểm tra checksum/metadata đầu vào.
- **Thứ Sáu `11/12`:** Chạy `quantize_real_model.py` nén Full INT8 cho ROI Classifier 11 lớp; đánh giá chéo **FP32 vs INT8 trên tập `val` của `ce340_roi_cls_v2`** (Top-1, Macro-F1, nhầm nền→biển, bỏ sót biển→nền) và kiểm tra `tflite-micro` trên Python. Tổng hợp bước đầu bảng `quantization_tradeoff_report.md` (xóa `*TBD*`).
- **Thứ Bảy `12/12`:** Chốt bàn giao `traffic_sign_model_int8.h` (`alignas(16)`), `.tflite`, `.json` và báo cáo sai lệch val cho **Duy** (hạn chót `12/12`). Theo dõi cùng Duy lúc nạp thử lên bo ESP32-S3; nếu cần nén thêm cấu hình nhẹ (`96×96` / `α=0,35`), thực hiện ngay trong tối `12/12`.
- **Chủ Nhật `13/12`:** Nhận số đo thật từ Duy (`Arena`, `Latency`, `FPS`, `mA` của SSD & ROI Classifier INT8) → cập nhật `tradeoff_results.csv` và xuất lại `pareto_tradeoff.png` + `pareto_summary.json` bản cuối.
- **Thứ Hai `14/12`:** Hoàn thiện `04_tinyml_optimization/quantization_tradeoff_report.md`, mở PR đồng bộ lên `main` (chỉ đưa `.json`, `.md`, `.png`, `.csv`; giữ `.tflite` lớn nếu nặng hoặc theo quy ước repo), gửi Hôn số liệu điền Bảng 4.2 Báo cáo & Slide 11.
- **Thứ Ba `15/12`:** Chạy `pytest 04_tinyml_optimization/tests -v`, kiểm tra lại SHA256 của file `.h` đang nằm trong firmware khớp bản đo cuối của Duy, diễn tập bảo vệ.
- **Thứ Tư `23/12`:** Bảo vệ ngày 23/12/2026 (chuẩn bị sẵn giải thích vì sao Unstructured Pruning không tăng tốc trên SIMD `ESP-NN`, cơ chế PTQ Full INT8 `scale/zero_point` và đánh đổi Size – Accuracy – Latency – `mA`).

---

## 3. Lệnh thực thi chuẩn trong repo (chạy trên Colab / Linux khuyến nghị)

```bash
# 1. [S6] Chạy khảo sát Structured Pruning (20%, 30%, 40%) trên mobilenetv2_ssd.keras
python 04_tinyml_optimization/prune_and_tradeoff.py prune \
  --model path/to/mobilenetv2_ssd.keras \
  --ratios 0.2 0.3 0.4 \
  --out-dir 04_tinyml_optimization/pruned_models

# 2. [S8] Nén Full INT8 cho ROI Classifier 11 lớp (LƯU Ý: dùng saved_model/ và calibration/ từ gói handoff của Trung!)
python 04_tinyml_optimization/quantize_real_model.py \
  --branch tf \
  --model path/to/week8_roi_v2_handoff/saved_model \
  --calib-dir path/to/week8_roi_v2_handoff/calibration \
  --imgsz 128 \
  --max-calib 150 \
  --output-tflite 04_tinyml_optimization/traffic_sign_model_int8.tflite \
  --output-header 04_tinyml_optimization/traffic_sign_model_int8.h

# 3. [S6][S8] Sinh biểu đồ Pareto và tóm tắt JSON sau khi đủ số đo CSV thật
python 04_tinyml_optimization/prune_and_tradeoff.py pareto \
  --csv 04_tinyml_optimization/tradeoff_results.csv \
  --out-png 04_tinyml_optimization/pareto_tradeoff.png \
  --out-json 04_tinyml_optimization/pareto_summary.json

# 4. Kiểm tra unit test TinyML
python -m pytest 04_tinyml_optimization/tests -v
```

> **Lưu ý kỹ thuật quan trọng:** Không trỏ `--calib-dir` thẳng vào toàn bộ thư mục `ce340_roi_cls_v2/train` vì `quantize_real_model.py` lấy theo thứ tự sắp xếp `[:150]` sẽ chỉ lấy ảnh ở lớp `00_cam_di_nguoc_chieu`. Hãy dùng thư mục `calibration/` do `package_roi_handoff.py` tạo (đã lấy đều `150` ảnh theo từng lớp từ `train`).

- [x] PR cập nhật `tflm_device_verified: true` cho SSD INT8 (`09/12`, PR #20).
- [x] Chạy khảo sát masking Structured Pruning 20%–40% & bảng khung Pareto trên SSD (`09/12`, PR #22) — kết quả: chưa thành công (mAP sụp, chưa fine-tune).
- [x] Hoàn thành Full INT8 ROI Classifier 11 lớp + đối chứng FP32/INT8 trên val/test + xuất `.h` giao Duy (`09/12`, PR #23).
- [x] Xuất CSV dự đoán từng crop bản INT8 gửi Khang cho `[K5]-3` (PR #26) *(commit `1817477`, `11/12`)*; số tập sạch ROI INT8 đã chốt khớp tuyệt đối giữa **PR #30** và `06_reports_slides/issue25_roi_clean_split_check.md`.
- [x] Đồng bộ số đo bo thật 12/12 (pre-PR #32) vào `roi_classifier_model_int8.json` (`tflm_device_verified: true`, `post_pr32_reverified: false`, `current_ma: null`), `quantization_tradeoff_report.md` & `roi_int8_validation_report.md` (**PR #34**).
- [x] Đã hoàn tất lọc sạch `S8`/changelog trên Phụ lục, Bảng 4.2, Slide 5/11/12/18/19, chạy `pytest` + `d8_roi_preflight.py OK`, và chốt lập luận năng lượng `E = P × t` (`21/12/2026`).
- [ ] **12:00–17:00 ngày 22/12 (nếu Duy đo được `mA`):** Phối hợp Hôn cập nhật số đo thật vào Bảng 4.2/JSON/Slide 11 trước `18:00` (nếu không thì chốt Phương án B).
- [ ] **Trước 20:00 ngày 22/12:** Tự rà thuật ngữ Slide 4, 5, 11a, 12, 18, 19 (Mục 1.4.4), đọc lời thoại, ôn Q&A TinyML & năng lượng, mở sẵn thư mục `.tflite`/`.h` + lệnh `roi_int8_evidence.py`.
- [ ] **20:00 ngày 22/12 & 23/12:** Tham gia đủ 2 lượt diễn tập bấm giờ cùng nhóm và bảo vệ phần TinyML.
