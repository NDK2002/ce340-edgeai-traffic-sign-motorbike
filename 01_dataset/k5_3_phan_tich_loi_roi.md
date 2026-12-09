# `[K5]-3` — Phân tích lỗi ROI Classifier 11 lớp theo lớp và theo chuỗi biển (bản đầu)

- **Người thực hiện:** Nguyễn Duy Khang (`26410055`)
- **Ngày:** 09/12/2026
- **Trạng thái:** bản đầu. Chỉ dựa trên confusion matrix của PR #21 và việc rà ảnh crop bằng mắt. **Chưa có dự đoán của từng crop**, nên chưa biết chắc crop nào sai. Các ý ghi "giả thuyết" cần kiểm tra lại khi có file dự đoán (mục 6).
- **Dùng cho:** Trung (`[T9]`), Duy (bộ mẫu test bàn `[D8]-3`), Hôn (phần Giới hạn của báo cáo và slide).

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

## 4. Giả thuyết cần kiểm tra bằng dự đoán từng crop

| # | Giả thuyết | Cách kiểm tra |
| :-: | :--- | :--- |
| H1 | Lỗi `50 → 40` ở test tập trung ở `07-test-02`. Vì chữ số đọc được, lỗi không do ảnh mờ, mà do model chưa học đủ đa dạng biển 50 | Tính accuracy theo chuỗi; xem độ tự tin của các crop sai |
| H2 | Lỗi `40 → 60` ở `06-test-02` là do model dựa vào nền giá long môn hơn là chữ số: cùng khung hình, crop 60 (`08-test-03`) vẫn được đoán đúng | So sánh dự đoán của `06-test-02` và `08-test-03` theo từng frame |
| H3 | `cam_quay_dau` sai chủ yếu ở 9 crop ngược sáng của `03-test-01` | Đếm lỗi trong `IMG_4194` `out0020`–`out0034` |
| H4 | `cam_re_phai → nền` đến từ `02-test-01` (bị che) và `02-test-03` (mờ) | Đếm lỗi theo chuỗi |
| H5 | 8 lỗi val `cam_xe_mo_to → 50` nằm ở `04-val-05` (cột `P.104` + 50 + 60). Crop có lề 15–25% nên có thể lẫn một phần biển 50 bên cạnh | Đếm lỗi theo chuỗi; xem crop |

## 5. Bộ mẫu demo (bản nháp, chờ dự đoán từng crop)

Nguyên tắc:
- Chỉ lấy từ val/test, không lấy từ train.
- Ghi rõ mẫu nào là ca dễ, mẫu nào là ca khó có chủ đích. Không chọn ảnh theo dự đoán để làm đẹp kết quả.

| Loại | Chuỗi | Lý do chọn |
| :--- | :--- | :--- |
| Dễ | `00-test-08` (`cam_di_nguoc_chieu`, `vn_dashcam__3191`–`3216`) | Lớp đạt recall test 100%, nên mọi crop đều đúng (argmax) |
| Dễ | `01-test-03` (`cam_re_trai`, `vn_dashcam__1313`–`1318`) | Recall test 100%; biển to (75–84 px) |
| Dễ | `05-test-01` (`vong_xuyen`, `vn_dashcam__1300`–`1312`) | Recall test 100% |
| Khó | `03-test-01` `out0020`–`out0034` (`cam_quay_dau` ngược sáng) | Điều kiện ánh sáng khó |
| Khó | `07-test-02` (`toc_do_50`, `IMG_4166`) | Nhầm sang 40 |
| Khó | `06-test-02` + `08-test-03` (giá long môn 40 + 60 + cấm xe hai và ba bánh, `vn_dashcam__0751`–`0772`) | Nhiều biển trong một khung hình, nhầm 40/60; hợp để thử cách firmware xử lý nhiều biển cùng lúc |
| Khó | `09-test-03` đầu chuỗi (`di_cham`, `vn_dashcam__0961`–`0975`) | Biển xa, nhỏ, mờ |

Lưu ý:
- Các mẫu "dễ" đều từ `vn_dashcam`. Theo Issue #25, có thể chúng trùng cảnh với train, nên "dễ" một phần là do model đã thấy cảnh tương tự.
- Khi có dự đoán từng crop, em sẽ thêm một mẫu dễ từ `roboflow_vn` (nguồn này gom nhóm theo clip, chưa thấy rò rỉ), ví dụ `04-test-01` (`P.104`, `IMG_4010`).

## 6. Cần từ Trung (`[T9]`) để hoàn thành `[K5]-3`

- [ ] Xuất `roi_classifier_predictions_val.csv` và `roi_classifier_predictions_test.csv` cho checkpoint của PR #21.
  - Mỗi dòng 1 crop: `file` (đường dẫn như trong `manifest.csv`, ví dụ `test/07_toc_do_50/...jpg`), `true`, `pred`, `conf` (xác suất lớn nhất), và nếu được thì `pred2`, `conf2`.
- [ ] Nếu có bản INT8 (`[S8]`): xuất cùng định dạng để so sánh FP32 và INT8 theo chuỗi.

Khi có file, em sẽ:
1. Nối file dự đoán với `sign_sequences.csv` theo cột `file`, tính accuracy theo chuỗi.
2. Kiểm tra H1–H5.
3. Chốt danh sách crop cụ thể (`CSV` + ảnh) cho bộ test bàn của Duy, trước `13/12`.

## 7. Gợi ý cho báo cáo và slide (`[K5]-4`, Hôn)

- Khi báo recall theo lớp, ghi kèm số chuỗi hoặc số biển. Ví dụ: "`toc_do_50` test: 43 crop từ 3 chuỗi". Không nên diễn giải 43 crop là 43 mẫu độc lập.
- Chênh lệch lớn giữa val và test theo lớp (mục Tóm tắt) chủ yếu do mỗi lớp chỉ có vài biển. Không nên chọn lại ngưỡng hay checkpoint theo test để "sửa" chênh lệch này.
- Số val/test còn chịu ảnh hưởng của rò rỉ cảnh `vn_dashcam` (Issue #25).

## Cách chạy lại

```powershell
python 01_dataset/tools/roi_sign_sequences.py --out 01_dataset/audit/roi_sequences
python -m pytest 01_dataset/tests -q
```
