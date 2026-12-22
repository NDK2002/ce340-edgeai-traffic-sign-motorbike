# Kế hoạch công việc còn lại — Phạm Thành Trung (`26410141`)

- **Vai trò:** Huấn luyện và đánh giá mô hình AI (`03_models_benchmark/`).
- **Cập nhật phần việc còn lại — tối 21/12/2026 (chốt trước bảo vệ 23/12/2026 — ưu tiên cao nhất):**
  - **Đã xong đến tối 21/12:** Hoàn tất toàn bộ benchmark ROI FP32/INT8, 3 baseline Đợt 1, `YOLOv8n VR-TSD 640`, tập sạch & 4 thời tiết, đối chiếu 18/12; đã tái tạo sạch 2 biểu đồ Hình 4.3 & 4.4 (`generate_week8_figures.py`), đồng nhất định dạng Bảng 4.1 và hoàn thiện **Slide Phụ lục 20** (Hình 4.2 + Hình 4.4 + Speaker Notes).
  - **Trước 20:00 ngày 22/12 (Mục 1.4.4 & Bước 7):**
    1. Đọc trước lời thoại **Slide 10 (`60 giây`)** trong [kich_ban_thuyet_trinh_10_phut.md](../06_reports_slides/kich_ban_thuyet_trinh_10_phut.md), Note **Slide Phụ lục 20** và tự rà danh sách thuật ngữ phần mình (Mục 5 của [huong_dan_dien_tap_va_van_dap_buoc7.md](../06_reports_slides/huong_dan_dien_tap_va_van_dap_buoc7.md)).
    2. **Thuộc lòng 5 công thức cốt lõi** (Mục 4.1 tài liệu Bước 7 — thầy hỏi rất gắt ở Buổi 8): **`Precision`**, **`Recall`**, **`F1-Score`**, **`IoU`**, **`mAP@0.5`** kèm ví dụ minh họa bằng biển báo giao thông; ôn lý do tách 2 nhánh (SSD 160 chỉ `2,25%`, YOLO 640 tốn `4,046 G MACs`), không so trực tiếp `mAP` với `Top-1`, và vì sao **Mờ chuyển động** giảm mạnh nhất (`73,7% → 36,5%`).
    3. Mở sẵn bộ thư mục/file chứng minh **5 giây** (Mục 3 tài liệu Bước 7): `06_reports_slides/figures/`, `03_models_benchmark/comparison/`, `03_models_benchmark/week6_detection/benchmark_real_summary.csv`, `03_models_benchmark/roi_classifier/roi_classifier_report.md`, `roi_classifier_metrics.json`, `03_models_benchmark/roi_localization/roi_proposal_metrics_val.json`.
  - **20:00 – 21:00 ngày 22/12 (Bước 7):** Tham gia đủ 2 lượt diễn tập bấm giờ & kiểm tra trả lời nhanh 5 công thức + Q&A Slide 10 & Slide 20.
  - **23/12/2026:** Trình bày **Slide 10**, giải thích **Slide Phụ lục 20** khi thầy hỏi về 3 baseline / 4 kịch bản thời tiết, và trả lời Q&A phần Mô hình AI.
- **Lịch sử cập nhật 17/12/2026 (giữ tham chiếu):**
  - **Đã xong đến 17/12:** hoàn tất toàn bộ benchmark ROI FP32/INT8, `YOLOv8n VR-TSD 640`, tập sạch Issue #25 B, 4 kịch bản thời tiết (PR #21, #30) và đối chiếu tập ngoài `jbfbz` (PR #35).
  - **Đến 19/12:** review chéo lần cuối Bảng 4.1 trong Báo cáo Word, Slide 10 và Slide 16 để bảo đảm mọi metric khớp nguồn CSV/JSON, ghi rõ split/ngưỡng/số lớp và không đánh đồng kết quả crop (`ROI`), đối chứng GPU (`YOLO 640`), `s9b` (A/B test 13/12) hay `jbfbz` với benchmark 10 lớp hoặc hiệu năng trên ESP32; gửi xác nhận hoặc chỉnh sửa cho Hôn.
  - **Kiểm thử:** chạy lại `03_models_benchmark/tests` nếu có chỉnh sửa mã/script trước ngày đóng băng `22/12`; không train/tune lại sát ngày bảo vệ.
  - **21–22/12:** tham gia tối thiểu 2 lượt diễn tập (Slide 10 đúng 65 giây) và chuẩn bị Q&A về ngưỡng `0,531`, lý do tập sạch giảm/tăng theo từng lớp, lỗi chữ số tốc độ `40/50/60` và giới hạn tự định vị.
  - **23/12:** trình bày phần mô hình và trả lời Q&A bảo vệ.
- **Đối chiếu 18/12 (chờ review/merge):** đã sửa Slide 10, Bảng 4.1/nguồn ROI v1, bổ sung giới hạn VR-TSD, đo lại Conv MACs từ ONNX, rà Slide 16 với báo cáo ngoài nguồn và kiểm thử `50 passed`. Kế thừa PR #37 để giữ số FP32/INT8 chuẩn và trích dẫn của Sơn. [Biên bản và trạng thái Drive](../03_models_benchmark/comparison/final_trung_review_20261218/README.md). Chưa xác nhận dọn Drive; diễn tập/bảo vệ vẫn do Trung tham gia theo lịch.
- **Lưu ý:** Bảng công việc và lịch ngày ở các phần sau là kế hoạch nền lập trước 15/12; các đầu việc có hạn đã qua không còn là việc phải làm lại nếu đã có artefact, còn đầu việc chưa có bằng chứng được chuyển sang các hạn mới ở trên.
- **Bổ sung 11/12 — Issue #25 B (PR #30 đã merge & review):** Đã chấm lại ROI FP32/INT8 từ CSV dự đoán đã merge tại `1817477` (đã đối chiếu độc lập khớp tuyệt đối `0,00 pp`), và YOLO epoch 17 từ cache inference đã kiểm chứng SHA256. Giữ nguyên checkpoint, ROI argmax và confidence YOLO `0,531`; không train/tune lại. Test sạch: ROI FP32 Top-1 `71,06%`, Macro-F1 `70,55%`; INT8 `68,09% / 66,32%`; YOLO mAP50 `83,07%` trên 6 lớp có mẫu (không đại diện đủ 10 lớp). Chi tiết và 4 kịch bản thời tiết tại [báo cáo mới](../03_models_benchmark/comparison/issue25_clean_weather/README.md). Chênh lệch nhẹ của CSV INT8 so với PR #23 đã được giải thích ở commit `1817477` / PR #26 (`quantize_tensor/lroundf` khớp firmware); script `evaluate_clean_weather.py` đã vá thêm chuyển đổi `BGR→RGB→BGR`, xuất `summary.csv` và chuẩn hóa đường dẫn POSIX sau review.
- **Thời gian thực hiện:** `08/12/2026` → `23/12/2026` (Bảo vệ ngày 23/12/2026).
- **Trạng thái hiện tại (cập nhật 11/12):**
  - Đã xong `[T6-PR]` (PR #15), `[T8]` (PR #16), **`[T9]-1` + `[T9]-2` clean (PR #21)** và **PR #30 (`Issue #25 B` tập sạch ROI/YOLO + 4 kịch bản thời tiết YOLO v3)**: hoàn tất ROI Classifier 11 lớp (test full `81,89%` / test sạch `71,06%` Top-1), `YOLOv8n VR-TSD 640×640` (test full `73,69%` / test sạch 6 lớp `83,07%` vs full cùng 6 lớp `90,13%`, và 4 weather v3).
  - **Việc còn lại:** chốt cổng kỹ thuật `12/12` (`[T9]-3`, hỗ trợ bản nhẹ hơn nếu đo bo `[D8]-2` cần; nếu có thời gian chạy lại riêng kịch bản `rain` sau bản vá `BGR→RGB`) và rà cuối bảng số liệu/giới hạn cho Báo cáo & Slide (`[T9]-4`, `14–15/12`).

---

## 1. Danh sách công việc còn lại

> **Cập nhật `11/12`:** Đã hoàn tất PR #21, commit `1817477` và **PR #30** (`Issue #25 B` + 4 weather YOLO)! Việc còn lại của Trung là phối hợp Duy ở cổng kỹ thuật `12/12` (`[T9]-3`, sẵn sàng hỗ trợ bản ROI nhẹ hơn nếu bo cần), chạy lại kịch bản `rain` sau bản vá `BGR→RGB` (tùy chọn nếu có thời gian) và rà cuối số liệu/slide (`[T9]-4`).

| Ưu tiên | Mã CV | Hạn chót | Đầu việc chi tiết | Cần chờ ai không? | Ai đang chờ mình? | Sản phẩm & Tiêu chí hoàn thành (DoD) |
| :-: | :---: | :---: | :--- | :--- | :--- | :--- |
| **P0** | `[T9]-1` | **09–10/12** | Train lại **ROI Classifier 11 lớp** trên `ce340_roi_cls_v2` & đóng gói bàn giao cho Sơn | **Phần train & đóng gói: Không chờ ai — làm ngay** (`ce340_roi_cls_v2` đã có sẵn từ PR #18).<br>**Chỉ bước tách điểm riêng `P.104`: chờ Khang** gửi danh sách ảnh `P.104` ở `val/test` (Issue #19, `09–10/12`). | **Sơn** (`[S8]` bị chặn 100% đến khi có `saved_model/` 11 lớp), **Duy** (gián tiếp chờ Sơn), **Khang** (`[K5]-3`) & **Hôn** (Bảng 4.1) | Train `MobileNetV2` (`128×128`, `alpha=0.50`, có thể thử thêm `alpha=0.35` / `96×96` dự phòng tốc độ) bằng `train_roi_classifier.py` (**không `--warm-start`** từ bản 13 lớp `v1`). Thử `augment_roi_backgrounds.py` (chỉ từ `train`); báo cáo riêng điểm trên ảnh **`P.104`**. Đóng gói bằng `package_roi_handoff.py` tạo `mobilenetv2_roi_cls.keras`, `saved_model/` (`batch=1`, input `[-1,1]`, output `[1,11]`), `calibration/` (`150` crop từ `train`), `classes.txt`, `SHA256SUMS.txt` & metrics val/test. |
| **P1** | `[T9]-2` | **10–11/12** | Chốt trạng thái **YOLO `640×640`** (`[T7]`, Nhánh A — làm sau khi xong ROI 11 lớp) | **Không chờ thầy — tự làm sau khi giao xong `[T9]-1` cho Sơn.** Nếu còn quota GPU Colab & kịp trước `11/12` thì chạy/eval `640×640`; nếu không kịp, khóa mốc GPU tại `YOLOv5u-nano 320ft` | **Hôn** (điền hoặc đóng ô `[CẬP NHẬT]` ở Bảng 4.1 & Slide 10) | Nếu chạy `YOLO 640`: train/evaluate `YOLOv5u-nano` hoặc `YOLOv8n` ở `imgsz=640` (`erasing=0.0, fliplr=0.0, flipud=0.0, cos_lr=True, scale=0.25`, trộn thời tiết) trên clean + 4 tập thời tiết bằng `conf` chọn trên val, xuất CSV & confusion matrix. Nếu khóa scope tại `320ft`: ghi rõ lý do ưu tiên ROI/bo thật với Hôn. |
| **P1** | `[T9]-3` | **10–12/12** *(Cổng kỹ thuật)* | Đánh giá giới hạn **tự định vị** & tập camera `OV3660` độc lập *(tùy chọn)* | **Không chờ thầy.** Phần test tập `OV3660` **chờ Khang/Duy** (nếu thu thêm); phần tương thích runtime trên bo phối hợp **Duy** | **Hôn & Duy** (chốt cổng `12/12` để khóa kịch bản demo) | Chỉ đưa detector 1 lớp (`01_dataset/processed/sign_localizer/` hoặc `ESPDet-Pico`) vào demo nếu đạt đồng thời validation và `< 150 ms` trên chip. Nếu có tập `OV3660` mới, đánh giá bằng ngưỡng đóng băng từ val. Nếu chưa đạt, cùng Duy khóa demo ROI vùng kiểm soát + log `CSV,alert`. |
| **P2** | `[T9]-4` | **13–14/12** | Chốt toàn bộ bảng số liệu AI, confusion matrix & giới hạn mô hình cho Báo cáo/Slide | **Không chờ ai** sau khi chính Trung xong `[T9]-1..3` (riêng số đo sai lệch INT8 đối chiếu cùng **Sơn** `11–12/12`) | **Hôn** (cập nhật Bảng 4.1, Mục 4–5 Báo cáo & Slide 10) & **Khang** (`[K5]-3`) | Cập nhật `03_models_benchmark/roi_classifier/roi_classifier_report.md`, `roi_classifier/roi_classifier_metrics.json`, `week6_detection/benchmark_real_summary.csv` (hoặc CSV đối chứng mới); ghi rõ split, số mẫu, `conf`, lưu ý test tái sử dụng; pass `pytest 03_models_benchmark/tests`; diễn tập & bảo vệ. |

---

## 2. Lịch thực hiện theo ngày

- **Thứ Tư `09/12`:** Giải nén `ce340_roi_cls_v2.zip` trên Colab GPU và khởi chạy train ROI Classifier **11 lớp** (`train_roi_classifier.py`, kèm thử nghiệm `augment_roi_backgrounds.py` chỉ từ `train`); nghe thêm buổi hướng dẫn trình bày slide/báo cáo của thầy.
- **Thứ Năm `10/12`:** Chọn model 11 lớp tốt nhất theo `val_macro_f1`, tính thêm độ chính xác riêng trên ảnh `P.104` (từ danh sách của Khang); chạy `package_roi_handoff.py` xuất gói handoff (có `saved_model/` batch=1 và `calibration/` 150 ảnh từ `train`), upload Drive và gửi link + checksum cho **Sơn** ngay trong ngày! Sau đó nếu còn quota GPU, chạy `YOLO 640×640`.
- **Thứ Sáu `11/12`:** Hoàn tất kết quả `YOLO 640×640` (clean + 4 weather) hoặc chốt khóa mốc baseline GPU tại `320ft`; đánh giá thử detector 1 lớp nếu dự định đưa vào demo.
- **Thứ Bảy `12/12`:** Chốt **Cổng kỹ thuật `12/12`** cùng Duy & Khang (xác nhận khả năng tương thích model với firmware, hỗ trợ Sơn nếu phải xuất thêm bản `alpha=0.35` hoặc `imgsz=96` cho vừa SRAM/latency `< 150 ms`).
- **Chủ Nhật `13/12`:** Đánh giá tập ảnh `OV3660` độc lập (nếu Khang thu được); tổng hợp confusion matrix & lỗi theo lớp gửi Khang/Duy chọn ảnh demo.
- **Thứ Hai `14/12`:** Kiểm tra & gửi trọn bộ số liệu AI cuối cùng cho Hôn cập nhật `Báo cáo Đồ án CE340 Nhóm 007.docx` (Bảng 4.1) và Slide 10; rà câu chữ tránh đánh đồng kết quả crop với toàn khung hình.
- **Thứ Ba `15/12`:** Mở PR cuối các file CSV/Markdown nhẹ lên `main` (tuyệt đối không commit `.pt`/`.keras`/`.zip`), chạy `pytest 03_models_benchmark/tests -q`, tham gia diễn tập.
- **Thứ Tư `23/12`:** Bảo vệ ngày 23/12/2026 (chuẩn bị sẵn giải thích nguyên nhân mAP toàn khung thấp do biển nhỏ `< 13 px`, chiến lược 2 nhánh P1, lý do thử chữ số tốc độ/nền khó và kết quả 11 lớp trên `ce340_roi_cls_v2`).

---

## 3. Lệnh chuẩn bị & đóng gói ROI Classifier 11 lớp (trên Colab / PC)

```powershell
# 1. (Tùy chọn) Tạo bản ghép nền chỉ từ train của ce340_roi_cls_v2 (script tự đọc classes.txt 11 lớp)
python 03_models_benchmark/roi/augment_roi_backgrounds.py `
  --dataset ce340_roi_cls_v2 `
  --output 01_dataset/processed/roi_context_v2

# 2. Train ROI Classifier 11 lớp (KHÔNG dùng --warm-start từ checkpoint 13 lớp v1!)
python 03_models_benchmark/roi/train_roi_classifier.py `
  --dataset 01_dataset/processed/roi_context_v2 `
  --alpha 0.5 --imgsz 128 `
  --head-epochs 12 --fine-tune-epochs 16 --fine-tune-layers 90 --fine-tune-lr 0.00002 `
  --class-weight-power 0.25 --camera-augmentation `
  --output runs/roi_v2_a050_128

# (Phương án dự phòng nhẹ hơn cho ESP32-S3 nếu 128x128 bị chậm/vượt SRAM):
# --alpha 0.35 --imgsz 96 --output runs/roi_v2_a035_96

# 3. Đóng gói handoff chuẩn (tự kiểm tra split SHA256, xuất saved_model batch=1 + calibration 150 ảnh train)
python 03_models_benchmark/roi/package_roi_handoff.py `
  --candidates runs/roi_v2_a050_128 `
  --dataset ce340_roi_cls_v2 `
  --output runs/week8_roi_v2_handoff

# 4. Kiểm tra unit test trước khi đẩy PR
python -m pytest 03_models_benchmark/tests -q
```

- [x] Hoàn thành train ROI Classifier 11 lớp trên `ce340_roi_cls_v2` (PR #21 đã merge; theo kết luận Issue #19 / PR #24, không báo cáo riêng chỉ số `P.104` vì phần độc lập chỉ còn 1 biển val và 1 biển test).
- [x] Bàn giao gói handoff (`ROI_MobileNetV2_11classes_v2.zip` + `YOLOv8n_VRTSD_10classes_v3.zip`, chứa `saved_model/` batch=1 + `calibration/` 150 ảnh train) cho Sơn (`09/12`).
- [x] Xuất `roi_classifier_predictions_val/test.csv` (FP32) gửi Khang kiểm chứng `H1–H5` — đã có trên main tại `1817477`; việc hoàn thiện PR #26 thuộc Khang.
- [x] Chấm lại ROI 11 lớp FP32/INT8 & `YOLOv8n VR-TSD` trên `clean_val.csv` / `clean_test.csv` theo **Issue #25 bước B**; giữ checkpoint/ngưỡng và báo cáo thêm full trên cùng danh sách lớp sạch.
- [x] Chốt trạng thái `YOLO 640×640`: giữ epoch 17 đối chứng GPU/Edge mạnh; đã chấm lại tập sạch và chạy đủ 4 weather tổng hợp từ test v3, ngưỡng `0,531` giữ nguyên. Không đưa YOLO 640 vào demo ESP32-S3.
- [x] Chốt trạng thái giữ `S8` làm bản demo (không thay `s9b` sau đối chiếu A/B ngày 13/12); hoàn tất đối chiếu tập ngoài `jbfbz` (PR #35).
- [x] Đã đối chiếu số liệu 18/12, tái tạo sạch Hình 4.3 & 4.4 (`generate_week8_figures.py`), đồng nhất Bảng 4.1, hoàn thiện Slide Phụ lục 20 và kiểm thử `pytest` sạch (`21/12/2026`).
- [ ] **Trước 20:00 ngày 22/12:** Tự rà thuật ngữ Slide 10 & 20 (Mục 1.4.4), đọc lời thoại Slide 10 (`60s`), **thuộc lòng 5 công thức** `Precision / Recall / F1 / IoU / mAP@0.5` và mở sẵn bộ thư mục chứng minh 5 giây.
- [ ] **20:00 ngày 22/12 & 23/12:** Tham gia đủ 2 lượt diễn tập bấm giờ cùng nhóm và bảo vệ phần Mô hình AI.
