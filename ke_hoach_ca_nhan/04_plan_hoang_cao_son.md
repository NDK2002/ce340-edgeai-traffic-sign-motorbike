# Kế hoạch công việc còn lại — Hoàng Cao Sơn (`25730061`)

- **Vai trò:** Tối ưu hóa TinyML (`04_tinyml_optimization/`: PTQ Full INT8, Structured Pruning 20%–40% và phân tích Pareto).
- **Cập nhật phần việc còn lại — 15/12/2026 (ưu tiên hơn các mốc đã qua bên dưới):**
  - **Đến 18/12:** đối chiếu checksum, kích thước, input/output shape, dtype và danh sách toán tử của ROI INT8 với đúng artefact được Duy dùng; xác nhận riêng trạng thái model đã chạy trên bo trước PR #32 và trạng thái sau PR #32.
  - **Đến 19/12:** rà báo cáo lượng tử hóa/Pareto và bàn giao cho Hôn. Chỉ cập nhật `tflm_device_verified` hoặc các số device/Pareto mới nếu có log bo gốc tương ứng; nếu chưa có, giữ nguyên trạng thái đã được chứng minh và ghi rõ mA/chạy sau PR #32 chưa đo/chưa xác minh.
  - **21–22/12:** chuẩn bị giải thích đánh đổi kích thước–độ chính xác–tốc độ, khác biệt host/device và giới hạn; review chéo slide, tham gia diễn tập.
  - **Kiểm thử:** chạy `04_tinyml_optimization/tests` nếu có sửa mã/metadata; xác nhận checksum model trong firmware khớp bản phát hành trước khi đóng băng.
- **Lưu ý:** Bảng công việc và lịch ngày ở các phần sau là kế hoạch nền lập trước 15/12; các đầu việc có hạn đã qua không còn là việc phải làm lại nếu đã có artefact, còn đầu việc chưa có bằng chứng được chuyển sang các hạn mới ở trên.
- **Thời gian thực hiện:** `08/12/2026` → `23/12/2026` (Bảo vệ ngày 23/12/2026).
- **Trạng thái hiện tại (cập nhật 11/12):**
  - Đã hoàn tất và merge đủ 3 PR Tuần 8 lên `main`: **`[S5]` (PR #20)** đồng bộ `tflm_device_verified: true` cho SSD INT8 theo `[D6]`; **`[S6]` (PR #22)** hoàn thành khảo sát Structured Pruning 20%–40% và Pareto trên `mobilenetv2_ssd.keras` thật; **`[S8]` (PR #23)** nén Full INT8 cho ROI Classifier 11 lớp (`0,99 MB`, giảm `70,07%` vs `.keras`, `6/6` ops ESP-NN, val Top-1 `86,40%`, test `77,57%`) kèm đánh giá khả thi YOLOv8n VR-TSD.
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
- [x] Hoàn thành Structured Pruning 20%–40% & bảng khung Pareto trên SSD (`09/12`, PR #22).
- [x] Hoàn thành Full INT8 ROI Classifier 11 lớp + đối chứng FP32/INT8 trên val/test + xuất `.h` giao Duy (`09/12`, PR #23).
- [x] Xuất CSV dự đoán từng crop bản INT8 gửi Khang cho `[K5]-3` (PR #26) *(commit `1817477`, `11/12`)*; số tập sạch ROI INT8 đã chốt khớp tuyệt đối giữa **PR #30** và `06_reports_slides/issue25_roi_clean_split_check.md`.
- [ ] Bổ sung số đo bo thật ROI 11 lớp INT8 + `mA` vào `roi_classifier_model_int8.json` (`tflm_device_verified: true`), `pareto_tradeoff.png` & `quantization_tradeoff_report.md` khi Duy xong `[D8]-2` (`13–14/12`).
- [ ] `pytest 04_tinyml_optimization/tests` pass 100%, đồng bộ SHA256 cuối với firmware (`15/12`).
