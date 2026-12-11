# Kế hoạch công việc còn lại — Phạm Thành Trung (`26410141`)

- **Vai trò:** Huấn luyện và đánh giá mô hình AI (`03_models_benchmark/`).
- **Bổ sung 11/12 — Issue #25 B:** Đã chấm lại ROI FP32/INT8 từ CSV dự đoán đã merge tại `1817477`, và YOLO epoch 17 từ cache inference đã kiểm chứng SHA256. Giữ nguyên checkpoint, ROI argmax và confidence YOLO `0,531`; không train/tune lại. Test sạch: ROI FP32 Top-1 `71,06%`, Macro-F1 `70,55%`; INT8 `68,09% / 66,32%`; YOLO mAP50 `83,07%` trên 6 lớp có mẫu (không đại diện đủ 10 lớp). Chi tiết và benchmark thời tiết tại [báo cáo mới](../03_models_benchmark/comparison/issue25_clean_weather/README.md). CSV INT8 có sai khác với số tổng hợp PR #23, cần Sơn đối chiếu; không tự thay số cũ.
- **Thời gian thực hiện:** `08/12/2026` → `16/12/2026` (Bảo vệ Đợt 1).
- **Trạng thái hiện tại (cập nhật 10/12):**
  - Đã xong `[T6-PR]` (PR #15), `[T8]` (PR #16), và **`[T9]-1` + `[T9]-2` clean (PR #21, đã merge `origin/main`)**: hoàn tất **ROI Classifier 11 lớp** trên `ce340_roi_cls_v2` (val `88,04%` / test `81,89%` Top-1), đóng gói `ROI_MobileNetV2_11classes_v2.zip` cho Sơn/Duy, và fine-tune **`YOLOv8n VR-TSD 640×640`** (test mAP@0.5 `73,69%`).
  - **Việc còn lại:** không báo số riêng `P.104` độc lập theo kết luận Issue #19 (PR #24 đã merge); xuất `roi_classifier_predictions_val/test.csv` cho Khang hoàn thiện `[K5]-3` (PR #26); **thực hiện bước B của Issue #25 (đã chốt A + B ngày 10/12)** — tính lại Top-1 / Macro-F1 (ROI FP32, phối hợp Sơn bản INT8) và mAP50 (YOLO) trên `clean_val.csv` / `clean_test.csv` từ Khang (giữ nguyên checkpoint & ngưỡng, **không** chọn lại trên tập sạch); chốt cổng `[T9]-3` và rà cuối `[T9]-4`.

---

## 1. Danh sách công việc còn lại

> **Làm NGAY (`10/12`, KHÔNG chờ ai):** `[T9]-1` & `[T9]-2` clean (PR #21) đã merge `main`! Việc làm ngay bây giờ là xuất `roi_classifier_predictions_val/test.csv` (bản FP32) cho **Khang** hoàn thiện **PR #26** (`[K5]-3`), và quyết định khóa mốc hay chạy thêm 4 tập thời tiết cho `YOLOv8n VR-TSD 640`. Khi Khang giao `clean_val.csv`/`clean_test.csv` (Issue #25 B), chấm lại ROI FP32 & YOLO (giữ nguyên checkpoint/ngưỡng).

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
- **Thứ Tư `16/12`:** Bảo vệ Đợt 1 (chuẩn bị sẵn giải thích nguyên nhân mAP toàn khung thấp do biển nhỏ `< 13 px`, chiến lược 2 nhánh P1, lý do thử chữ số tốc độ/nền khó và kết quả 11 lớp trên `ce340_roi_cls_v2`).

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
- [ ] Chốt cổng tự định vị `12/12` và hỗ trợ phương án nhẹ hơn nếu firmware cần.
- [ ] Đẩy PR CSV/báo cáo cuối, `pytest` pass, sẵn sàng bảo vệ `16/12`.
