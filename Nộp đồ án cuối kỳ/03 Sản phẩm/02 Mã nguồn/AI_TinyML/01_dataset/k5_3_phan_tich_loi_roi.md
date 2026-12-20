# `[K5]-3` — Phân tích lỗi ROI Classifier 11 lớp theo lớp và theo chuỗi biển

- **Người thực hiện:** Nguyễn Duy Khang (`26410055`)
- **Ngày:** 09/12/2026 (bản đầu), 11/12/2026 (kiểm chứng H1–H5 bằng dự đoán từng crop)
- **Trạng thái:** đã kiểm chứng. Mục 1–3 dựa trên confusion matrix của PR #21 và việc rà ảnh bằng mắt. Mục 4 dùng dự đoán từng crop FP32 + INT8 (commit `1817477`), nối với chuỗi biển và tập sạch của Issue #25.
- **Dùng cho:** anh Trung (`[T9]`), anh Sơn (`[S8]`), anh Duy (bộ mẫu test bàn `[D8]-3`), anh Hôn (phần Giới hạn của báo cáo và slide).

## Tóm tắt

1. **Test có 109/602 crop sai.**
   - 53 lỗi (49%) là nhầm giữa 3 lớp tốc độ, chủ yếu `50 → 40` (31) và `40 → 60` (19).
   - 43 lỗi liên quan đến nền: 20 biển bị coi là nền, 23 crop nền bị coi là biển.
2. **Mỗi lớp ở test chỉ gồm 1–8 chuỗi frame**, phần lớn là 2–4 biển thật. Mỗi biển được cắt ở nhiều frame liên tiếp, nên một lỗi thường lặp lại trên cả chuỗi. Vì vậy recall theo lớp chênh rất mạnh giữa val và test:

   | Lớp | Recall val | Recall test |
   | :--- | ---: | ---: |
   | `cam_re_trai` | 44% | 100% |
   | `cam_quay_dau` | 100% | 50% |
   | `toc_do_50` | 81% | 23% |

3. **Nhiều ảnh chứa nhiều biển cùng lúc.** Ví dụ: giá long môn có biển 40 + 60 + cấm xe hai và ba bánh; cột có biển 50 + 60 + `P.104`. Cùng một khung hình vì thế góp crop cho 2–3 lớp.
4. **Không thấy nhãn sai** khi rà bằng mắt toàn bộ 401 crop biển ở test và 52 crop `cam_re_trai` ở val. Lỗi nằm ở model và ở điều kiện ảnh (ngược sáng, mờ, xa), không phải ở nhãn.
5. **Kết quả kiểm chứng (mục 4):**
   - H1 và H3 đúng. H4 đúng một nửa: che khuất gây lỗi, ảnh mờ thì không. H2 loại được một nguyên nhân nhưng chưa xác định được nguyên nhân thật. **H5 sai.**
   - Phát hiện chính: trên crop biển, **model đúng ít hơn hẳn ở crop sạch so với crop trùng cảnh với train**. Ở test, FP32 đúng 62,0% crop sạch so với 88,4% crop trùng; INT8 là 57,3% so với 80,5%.
   - Hai lớp yếu nhất trên dữ liệu chưa thấy:
     - `toc_do_50`: test sạch FP32 đúng 4/35 crop;
     - `P.104` (lớp 4): 9/24 crop sạch.
   - Các chuỗi trùng cảnh của hai lớp này gần như đúng hết.

## 1. Nguồn số liệu

| Dữ liệu | Tệp |
| :--- | :--- |
| Confusion matrix val/test (PR #21): MobileNetV2 `α=0,5`, `128×128`, chọn checkpoint theo Macro-F1 val, lấy argmax không áp ngưỡng | [`roi_classifier_confusion_matrix_val.csv`](../03_models_benchmark/roi_classifier/roi_classifier_confusion_matrix_val.csv), [`roi_classifier_confusion_matrix_test.csv`](../03_models_benchmark/roi_classifier/roi_classifier_confusion_matrix_test.csv) |
| Chuỗi biển của từng crop val/test | [`audit/roi_sequences/sign_sequences.csv`](./audit/roi_sequences/sign_sequences.csv), [`audit/roi_sequences/summary.md`](./audit/roi_sequences/summary.md) (sinh bởi [`tools/roi_sign_sequences.py`](./tools/roi_sign_sequences.py)) |
| Ảnh crop | `ce340_roi_cls_v2` (Drive). Bảng ảnh dùng để rà được để ngoài repo |

- Số crop từng lớp trong confusion matrix khớp đúng `ce340_roi_cls_v2`: val `1.221`, test `602`.
- Do đó val/test là bộ gốc. Chỉ có train được thêm ảnh tăng cường ngữ cảnh.

**Chuỗi** là các crop cùng lớp lấy từ cùng một clip (`roboflow_vn`), hoặc từ các ảnh có số thứ tự liền nhau, cách nhau tối đa 3 (`vn_dashcam`). Đây là cách gom tự động nên có thể lệch với số biển thật:
- Chuỗi `04-test-04` đến `04-test-07` thực ra là **một** biển `P.111` ở đoàn xe container (xem Issue #19). Số thứ tự `vn_dashcam` xen kẽ nhiều video nên biển này bị tách ra.
- Ba biển 60 theo làn trong cùng ảnh `vn_dashcam__2487` được tính là một chuỗi.

## 2. Lỗi theo nhóm

| Nhóm lỗi | Test (109 lỗi) | Val (146 lỗi) |
| :--- | :--- | :--- |
| Nhầm giữa 3 lớp tốc độ | **53**: `50→40` 31, `40→60` 19, `60→40` 2, `50→60` 1 | **36**: `50→60` 15, `60→40` 12, `40→60` 5, `60→50` 4 |
| Biển → nền (bỏ sót) | **20**: `re_phai` 7, `di_cham` 7, `quay_dau` 2, `xe_mo_to` 2, `50` 1, `60` 1 | **52**: `re_trai` 27, `60` 7, `re_phai` 6, `di_cham` 5, `xe_mo_to` 4, `40` 2, `50` 1 |
| Nền → biển (báo nhầm) | **23**: `di_cham` 11, `40` 4, `re_phai` 3, `xe_mo_to` 2, `di_nguoc` 1, `re_trai` 1, `60` 1 | **47**: `di_cham` 11, `re_phai` 10, `60` 7, `re_trai` 6, `xe_mo_to` 4, `40` 4, `quay_dau` 3, `di_nguoc` 1, `50` 1 |
| Biển → biển khác (ngoài nhóm tốc độ) | **13**: `quay_dau→40` 4, `quay_dau→60` 2, `re_phai→re_trai` 2, `xe_mo_to→40` 2, `quay_dau→re_trai/re_phai/vong_xuyen` 1 mỗi lớp | **11**: `xe_mo_to→50` 8, `re_trai→re_phai` 1, `re_trai→quay_dau` 1, `re_phai→di_nguoc` 1 |

Nhận xét:
- Ở test, model **đoán `toc_do_40` quá nhiều**: 58 lần đoán 40 nhưng chỉ 15 lần đúng. Ngược lại, `toc_do_50` chỉ được đoán 10 lần (đúng cả 10).
- `di_cham` là lớp bị **báo nhầm từ nền nhiều nhất** ở cả val và test (11 + 11). Lớp nền có nhiều biển tam giác vàng ngoài 10 lớp, nên đây là ca cần chú ý khi chạy ngoài đường.

## 3. Theo lớp (test)

Cột "Lỗi tối thiểu trong chuỗi lớn nhất" suy ra từ số đếm: nếu số lỗi của lớp lớn hơn tổng số crop của các chuỗi còn lại, thì phần dư chắc chắn nằm trong chuỗi lớn nhất.

| Lớp | Recall test (val) | Crop / chuỗi | Lỗi chính | Lỗi tối thiểu trong chuỗi lớn nhất | Quan sát khi rà ảnh |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `cam_di_nguoc_chieu` | 50/50 (124/124) | 50 / 8 | — | — | Chuỗi `00-test-01`, `04`–`06` rất nhỏ (6–12 px) và mờ nhưng vẫn đúng |
| `cam_re_trai` | 26/26 (23/52) | 26 / 3 | — | — | Ở val, `01-val-02` (43 crop) có nhiều frame rất mờ; **ít nhất 20/29 lỗi val nằm ở chuỗi này** |
| `cam_re_phai` | 18/27 (44/51) | 27 / 3 | → nền 7, → `re_trai` 2 | 0 | `02-test-01` bị xe buýt chắn phía dưới; `02-test-03` mờ |
| `cam_quay_dau` | 11/22 (45/45) | 22 / 2 | → tốc độ 6, → nền 2 | **7/18** ở `03-test-01` | `03-test-01` (`IMG_4194`): khi xe đến gần, biển bị **ngược sáng**, 9 crop cuối (`out0020`–`out0034`) gần như đen |
| `cam_xe_mo_to` | 48/52 (97/109) | 52 / 7 (4 biển) | → 40: 2, → nền 2 | 0 | Ở val, 8 crop bị đoán là `toc_do_50`. Chuỗi val duy nhất có biển 50 cùng ảnh là `04-val-05` (cột `P.104` + 50 + 60) — giả thuyết |
| `vong_xuyen` | 13/13 (18/18) | 13 / 1 | — | — | Chỉ 1 biển ở test |
| `toc_do_40` | 15/34 (60/67) | 34 / 3 | → 60: 19 | **7/22** ở `06-test-02` | `06-test-02`: biển 40 trên cùng giá long môn với biển 60, rõ nét (35–50 px). `06-test-01` tối và mờ |
| `toc_do_50` | 10/43 (70/86) | 43 / 3 | → 40: 31 | **19/29** ở `07-test-02` | `07-test-02` (`IMG_4166`): chữ "50" đọc rõ ở đa số crop, vậy mà model vẫn sai. `07-test-03` mờ (21 px) |
| `toc_do_60` | 80/83 (144/167) | 83 / 6 | → 40: 2 | 0 | `08-test-06` là biển 60 theo làn, nền xanh, có hình xe máy, khác mẫu `P.127` tròn thường |
| `di_cham` | 44/51 (90/95) | 51 / 3 | → nền 7 | 0 | `09-test-03` bắt đầu từ rất xa (13–22 px, mờ) |

## 4. Kiểm chứng bằng dự đoán từng crop

**Nguồn dự đoán:** 4 file của anh Hôn (commit `1817477`), lấy argmax, không áp ngưỡng.
- FP32 (PR #21): [`roi_classifier_predictions_val.csv`](../03_models_benchmark/roi_classifier/roi_classifier_predictions_val.csv), [`roi_classifier_predictions_test.csv`](../03_models_benchmark/roi_classifier/roi_classifier_predictions_test.csv). Khớp 100% confusion matrix.
- INT8 (PR #23): [`roi_classifier_int8_predictions_val.csv`](../04_tinyml_optimization/roi_classifier_int8_predictions_val.csv), [`roi_classifier_int8_predictions_test.csv`](../04_tinyml_optimization/roi_classifier_int8_predictions_test.csv).

Kết quả theo từng chuỗi ở [`audit/roi_sequences/errors_by_sequence.csv`](./audit/roi_sequences/errors_by_sequence.csv). Bảng theo lớp, tách crop sạch và crop trùng, ở [`audit/roi_sequences/errors_by_sequence.md`](./audit/roi_sequences/errors_by_sequence.md). Cả hai sinh bởi [`tools/roi_error_by_sequence.py`](./tools/roi_error_by_sequence.py).

### 4.1. Kết luận từng giả thuyết

| # | Giả thuyết (tóm tắt) | Kết luận | Bằng chứng (FP32; INT8 trong ngoặc) |
| :-: | :--- | :--- | :--- |
| H1 | `50 → 40` ở test tập trung ở `07-test-02`, không do ảnh mờ | **Đúng, và rộng hơn dự đoán** | 30/31 lỗi `50 → 40` nằm ở 2 clip `roboflow_vn` sạch: `07-test-02` có 25, `07-test-01` có 5. Cả hai clip đều rõ nét. Model sai với độ tự tin cao (trung bình 0,88 và 0,91). Chỉ 4/35 crop đúng (INT8 0/35). |
| H2 | `40 → 60` ở `06-test-02` do model dựa vào nền giá long môn | **Chưa kết luận được nguyên nhân; loại được một khả năng** | 19/22 crop bị đoán 60 (INT8 13/22), trong khi crop biển 60 ở cùng các frame (`08-test-03`) đúng 22/22. Crop 40 chỉ chứa biển 40 rõ nét, không lẫn biển 60, nên **loại được khả năng crop lẫn biển bên cạnh**. Các frame train cùng giá long môn (`vn_dashcam` 0793–0806) chỉ có crop biển `P.111` và crop nền; biển 40/60 không nằm trong train, nên lỗi này cũng không phải do model "nhớ" sai cảnh. |
| H3 | `cam_quay_dau` sai chủ yếu ở 9 crop ngược sáng của `03-test-01` | **Đúng** | 8/9 crop ngược sáng (frame 20–34) bị sai (INT8 9/9), bị đoán thành 40, `vong_xuyen`, nền, cấm rẽ. Phần thuận sáng (frame 2–16) sai 3/9. |
| H4 | `cam_re_phai → nền` do `02-test-01` (bị che) và `02-test-03` (mờ) | **Đúng một nửa** | 4/7 lỗi ở `02-test-01`: 4 frame bị nóc xe buýt che, model chắc chắn là nền (0,96–1,00). `02-test-03` (mờ) **không sai crop nào**. 3 lỗi còn lại ở `02-test-02` (frame 75, 87, 92), độ tự tin thấp (0,39–0,52). |
| H5 | 8 lỗi val `cam_xe_mo_to → 50` ở `04-val-05` (crop lẫn biển 50) | **Sai** | Cả 8 lỗi nằm ở `04-val-01` (`IMG_4014`): biển `P.104` đứng một mình trên trụ cầu, không có biển 50 trong crop, độ tự tin thấp (0,39–0,63). `04-val-05` chỉ sai 1 crop (thành nền). |

### 4.2. Phát hiện thêm: model kém hẳn trên crop sạch

Độ chính xác trên crop biển (lớp 0–9), tách theo tập sạch của Issue #25:

| Split | Crop sạch: FP32 / INT8 | Crop trùng hoặc chưa chắc: FP32 / INT8 |
| :--- | :---: | :---: |
| test | **62,0% / 57,3%** (150 crop, 10 chuỗi) | 88,4% / 80,5% (251 crop, 29 chuỗi) |
| val | **80,0% / 77,3%** (185 crop, 18 chuỗi) | 90,1% / 86,0% (629 crop, 42 chuỗi) |

Mỗi lớp chỉ có 1–3 chuỗi sạch, nên chênh lệch theo lớp dao động mạnh. Dù vậy, hai lớp sau lặp lại ở cả val lẫn test:

- **`toc_do_50`:**
  - Crop sạch: test 4/35, val 9/23 (FP32).
  - Crop trùng: val 61/63.
  - Chuỗi val đúng nhiều nhất, `07-val-04` (43/43), chính là clip `IMG_4110` mà Issue #25 đã xác định là trùng giá long môn với train `IMG_4112`.
  - Biển 50 sạch ở test (biển tròn) bị đoán thành 40. Biển 50 sạch ở val (biển theo làn trên bảng xanh) bị đoán thành 60.
- **`cam_xe_mo_to`, biển `P.104` đứng riêng:**
  - Hai chuỗi sạch `04-val-01` và `04-test-01` chỉ đúng 9/24 crop.
  - Các chuỗi trùng cảnh đúng 136/137.
  - **Giả thuyết:** theo Issue #19 (`audit/class4/summary.md`), lớp 4 trong train có 360 crop biển ghép `P.111` nhưng chỉ 25 crop `P.104` từ 3 biển thật, nên model học `P.104` đứng riêng chưa đủ.

Nghĩa là số Top-1 / Macro-F1 trên tập đầy đủ phản ánh khá nhiều khả năng **nhận lại cảnh đã thấy**, nhất là ở `toc_do_50` và `P.104`. Bảng chấm lại trên tập sạch của anh Hôn ở Issue #25 ([`06_reports_slides/issue25_roi_clean_split_check.md`](../06_reports_slides/issue25_roi_clean_split_check.md)) cho cùng kết luận — lưu ý khi trích dẫn: bảng trên chỉ tính **crop biển** (`150` crop test: FP32 `62,0%` / INT8 `57,3%`), còn bảng tổng hợp Issue #25 tính Top-1 chung trên **cả biển + nền** (`235` crop test gồm thêm `85` crop nền: FP32 `71,06%` / INT8 `68,09%`; hai số khớp toán học 100%).

## 5. Bộ mẫu demo

Bộ mẫu ở [`k5_3_bo_mau_demo_ban_test.md`](./k5_3_bo_mau_demo_ban_test.md) gồm 63 crop: 27 ca dễ, 24 ca khó và 12 crop nền, tất cả lấy từ tập val/test sạch của Issue #25. Bộ mẫu này thay cho bản nháp cũ, vì 5 chuỗi của bản nháp (`01-test-03`, `05-test-01`, `06-test-02`, `08-test-03`, `09-test-03`) nằm trong nhóm cảnh trùng với train.

Từ 11/12, bộ mẫu có thêm cột dự đoán FP32/INT8. Các mẫu **không** được chọn lại theo dự đoán.



## 6. Gợi ý cho báo cáo và slide (`[K5]-4`, anh Hôn)

- Khi báo recall theo lớp, ghi kèm số chuỗi hoặc số biển. Ví dụ: "`toc_do_50` test: 43 crop từ 3 chuỗi". Không nên diễn giải 43 crop là 43 mẫu độc lập.
- Chênh lệch lớn giữa val và test theo lớp (mục Tóm tắt) chủ yếu do mỗi lớp chỉ có vài biển. Không nên chọn lại ngưỡng hay checkpoint theo test để "sửa" chênh lệch này.
- Số val/test còn chịu ảnh hưởng của rò rỉ cảnh (Issue #25). Có thể dẫn bảng ở mục 4.2: trên crop biển test, FP32 đúng 62% crop sạch và 88% crop trùng cảnh.
- Nên ghi `toc_do_50` và `P.104` đứng riêng là hai điểm yếu đã biết khi chạy với cảnh mới, kèm hướng xử lý cho phần Hướng phát triển: thêm dữ liệu biển 50 và `P.104` từ những tuyến đường khác (Dataset v4).
- Ngược sáng (H3) và bị che (H4) là các ca thực tế nên nêu trong mục Giới hạn.

## Cách chạy lại

```powershell
python 01_dataset/tools/roi_sign_sequences.py --out 01_dataset/audit/roi_sequences
python 01_dataset/tools/roi_error_by_sequence.py
python -m pytest 01_dataset/tests -q
```
