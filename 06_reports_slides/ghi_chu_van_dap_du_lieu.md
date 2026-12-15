# `[K6]` Ghi chú vấn đáp: Dữ liệu và giới hạn đánh giá

- **Người soạn:** Nguyễn Duy Khang (`26410055`). **Trạng thái:** bản nháp ngày 15/12/2026, chờ nhóm review chéo.
- **Dùng cho:** buổi bảo vệ ngày 23/12 và hai lượt diễn tập ngày 21–22/12. Người trả lời chính là Khang. Các thành viên khác dùng để trả lời thống nhất khi bị hỏi chéo.
- **Nguồn:** mọi số liệu dưới đây lấy từ repo. Nếu khác với Báo cáo Word hoặc Slide, phải đối chiếu [`bang_truy_vet_so_lieu.md`](./bang_truy_vet_so_lieu.md) trước khi sửa bên nào.

**Nguyên tắc trả lời**
- Nói số kèm phạm vi: tập nào (đầy đủ hay sạch), bao nhiêu lớp, đơn vị là crop, ảnh hay chuỗi biển.
- Chưa đo hoặc chưa kiểm chứng thì nói thẳng là chưa. Không ước lượng thay.
- Không gọi kết quả trên crop là kết quả nhận diện khi xe chạy.

## 1. Số cần nhớ

| Nội dung | Số | Nguồn |
| :--- | :--- | :--- |
| Dataset v3 | 3.275 ảnh, 4.177 biển, 349 nhóm cảnh; chia train/val/test 2.293 / 655 / 327 ảnh | [`dataset_summary.md`](../01_dataset/dataset_summary.md) |
| Hai nguồn | `roboflow_vn`: giữ 1.175/3.680 ảnh. `vn_dashcam` (Kaggle): giữ 2.100/3.216 ảnh | như trên |
| ROI v2 (11 lớp) | 5.977 crop 128×128 (4.154 / 1.221 / 602); bỏ 193 biển nhỏ hơn 12 px | [`01_dataset/README.md`](../01_dataset/README.md) (bảng `roi_cls_v2`) |
| Lớp 4 | 549 bbox = 84 P.104 + 465 biển ghép "cấm xe hai và ba bánh" (nhãn nguồn P.111) | [Issue #19](../01_dataset/issue19_xac_minh_p104_p111.md) |
| Tập sạch | Val 208/655 ảnh (332 crop, 9/11 lớp); test 149/327 ảnh (235 crop, 7/11 lớp) | [Issue #25](../01_dataset/issue25_tap_val_test_sach.md) |
| Chênh đầy đủ → sạch (test) | ROI FP32 Macro-F1 78,03% → 70,55%; INT8 73,51% → 66,32%; YOLO mAP@0.5 90,13% → 83,07% (so trên cùng tập lớp) | [`issue25_clean_weather/README.md`](../03_models_benchmark/comparison/issue25_clean_weather/README.md) |
| Dữ liệu ngoài (jbfbz) | ROI INT8 đúng 93/113 crop biển (82,3%, 3 lớp); 25/239 crop nền (10,5%) bị nhận thành biển | [`external_jbfbz/summary.md`](../03_models_benchmark/comparison/external_jbfbz/summary.md) |
| Bộ 63 mẫu demo | 27 dễ / 24 khó / 12 nền, từ 15 chuỗi biển và 19 nhóm cảnh. Trên bo: 20/27, 9/24, 8/12 | [`k5_3_bo_mau_demo_ban_test.md`](../01_dataset/k5_3_bo_mau_demo_ban_test.md), [`run1_63mau/score.md`](../05_firmware_esp32s3/traffic_sign_alert/results/bench_2026-12-12/run1_63mau/score.md) |

## 2. Nguồn và quy mô dữ liệu

**H1. Dữ liệu lấy từ đâu?**
- Hai bộ ảnh biển báo Việt Nam công khai:
  - Roboflow "Vietnam Traffic Sign Detection" v6: 3.680 ảnh, phần lớn là frame cắt từ 217 clip.
  - Một bộ dashcam trên Kaggle: 3.216 ảnh.
- Nhóm không train lại nguyên bộ mà ánh xạ nhãn nguồn về 10 lớp. Mỗi ánh xạ được kiểm tra bằng mắt trên ảnh cắt bbox (18–19/11).
- Sau khi bỏ các lớp ngoài phạm vi, còn 3.275 ảnh.

**H2. Nhóm có tự quay dữ liệu không?**
- Chưa. Toàn bộ là dữ liệu công khai.
- Dữ liệu tự quay, gồm cả trời mưa và ban đêm thật, nằm trong Hướng phát triển (Dataset v4).

**H3. Giấy phép dữ liệu?**
- `roboflow_vn` là Public Domain (ghi trong `sources.yaml`).
- `vn_dashcam`: tải từ Kaggle (`archive.zip`, 19/11/2026). Lúc tải, nhóm **không lưu lại** URL và giấy phép, và gói tải về cũng không kèm file giấy phép.
  - Nếu bị hỏi, trả lời đúng như vậy. Không nêu tên giấy phép.
  - Ghi nhận đây là thiếu sót trong khâu quản lý nguồn: Dataset v4 sẽ lưu URL và giấy phép ngay khi tải.
- Vì vậy, ảnh minh họa trên slide nên lấy từ `roboflow_vn`.

**H4. Có ảnh ban đêm hoặc mưa thật không?**
- Không đủ để đánh giá riêng.
- Bốn kịch bản thời tiết (mưa, mờ chuyển động, che khuất, đêm) là **ảnh biến đổi tổng hợp** bằng Albumentations từ ảnh test. Chúng dùng để khảo sát độ bền, không thay cho kiểm thử thực địa.

## 3. Danh mục lớp

**H5. Đề cương ghi 12 lớp, sao chỉ còn 10?**
- **R.301a (đi thẳng):** không có mẫu phù hợp. Các biển R.301c/d/e trong nguồn là mũi tên rẽ.
- **W.209 (đèn tín hiệu):** chỉ có 18 bbox, đều từ một cảnh, nên không thể đánh giá độc lập.
- Nhóm bỏ hai lớp này (chốt 06/12) và đưa chúng thành mẫu âm. ROI Classifier có 11 đầu ra: 10 lớp biển và 1 lớp nền.

**H6. Lớp 4 "cấm xe mô tô" gộp những biển nào?**
- Gồm 84 biển P.104 và 465 biển ghép "cấm xe hai và ba bánh" (100% từ `vn_dashcam`). Dữ liệu **không có** biển P.111a đơn.
- Nhóm gộp theo ý nghĩa: cả hai biển đều cấm người đi xe máy. Nếu bỏ biển ghép, 465 biển có hình xe máy sẽ thành mẫu âm và model càng khó nhận P.104.
- Đã rà nhãn từng bbox ở Issue #19.

**H7. Độ chính xác riêng của P.104 là bao nhiêu?**
- **Không báo được số đáng tin.**
- 84 bbox P.104 chỉ đến từ 7 nhóm cảnh, trong đó 45 bbox là cùng một biển ở một ngã tư. Phần độc lập với train chỉ còn 1 biển ở val (14 crop) và 1 biển ở test (10 crop).
- Trên 10 crop test sạch, cả FP32 và INT8 đều đúng 6/10. Chỉ nên nêu như một ví dụ.

**H8. Biển tốc độ 40/50/60 được tách thế nào?**
- Nguồn Roboflow gộp mọi biển tốc độ chung một nhãn P.127, nhiều clip có 2–5 biển cạnh nhau.
- Nhóm tách theo track và đọc số bằng mắt 383 track. Biển 30 và 80 được đưa thành mẫu âm. Ảnh không đọc được số thì loại.

**H9. Lớp nền gồm gì?**
- Gồm 998 crop biển ngoài 10 lớp (cấm dừng đỗ, tốc độ 80, biển tam giác khác...) và 995 vùng đường không có biển.
- Lớp nền giúp model học không cảnh báo khi gặp biển ngoài phạm vi hoặc cảnh đường. Trên dữ liệu ngoài, báo nhầm chủ yếu đến từ biển ngoài phạm vi trông giống biển trong 10 lớp (xem H20).

**H10. Theo QCVN 41:2019 hay 41:2024?**
- Danh mục 10 lớp lập theo 41:2019.
- Lớp 4 đã đối chiếu lại theo 41:2024 (Issue #19). Các lớp còn lại **chưa** đối chiếu từng mã theo 41:2024. Nói đúng như vậy, không khẳng định mã không đổi.

## 4. Chia dữ liệu và rò rỉ cảnh

**H11. Chia train/val/test thế nào?**
- Chia 70/20/10 theo **nhóm cảnh** (349 nhóm), seed 42, không chia theo từng ảnh. Không có ảnh trùng pixel giữa các split.
- Frame của cùng một clip Roboflow luôn nằm cùng một split. Ảnh liền kề giống nhau được gộp nhóm (`scene_merge`).

**H12. Rò rỉ cảnh là gì, phát hiện thế nào?**
- Cùng một biển, cùng một xe xuất hiện ở cả train lẫn val/test, dù không có ảnh nào trùng pixel.
- Nhóm phát hiện khi rà lớp 4 (Issue #19). Ở `vn_dashcam`, rò rỉ xảy ra theo hai cơ chế: phổ biến nhất là một đoạn video liên tục bị cắt thành nhiều nhóm khi `scene_merge` đứt chuỗi dưới ngưỡng 0,6 (xe rẽ, bị che); ngoài ra số thứ tự ảnh còn xen kẽ nhiều đoạn video nên frame cùng cảnh không nằm liền nhau.
- Ví dụ: chuỗi xe container có ảnh 2068 ở val, ảnh 2081 ở train và ảnh 2104 ở test.

**H13. Tập sạch là gì?**
- Nhóm tìm ứng viên trùng cảnh bằng đặc trưng SIFT, rồi **xem bằng mắt cả 107 nhóm cảnh val/test**. Chỉ giữ nhóm không trùng với train, bỏ cả nhóm "chưa chắc".
- Kết quả: `vn_dashcam` chỉ còn 5/57 nhóm sạch, `roboflow_vn` còn 44/50.
- Tập sạch còn 32% ảnh val và 46% ảnh test (theo ảnh; theo crop biển là 23% và 37%).

**H14. Trên tập sạch kết quả giảm bao nhiêu?**
- Trên test, giảm khoảng **7 điểm %** ở cả ba model, so trên cùng tập lớp:
  - ROI FP32 Macro-F1: 78,03% → 70,55%;
  - ROI INT8: 73,51% → 66,32%;
  - YOLO mAP@0.5: 90,13% → 83,07%.
- Giữ nguyên checkpoint và ngưỡng, không chọn lại theo tập sạch.
- Không khẳng định toàn bộ mức giảm là do rò rỉ: tập sạch có phân bố cảnh và lớp khác.

**H15. YOLO đạt 83,07% trên tập sạch, cao hơn 73,69% trên tập đầy đủ. Vì sao?**
- Hai số không cùng tập lớp. 83,07% chỉ tính trên 6 lớp còn mẫu sạch.
- Trên cùng 6 lớp đó, tập đầy đủ đạt 90,13%, tức tập sạch **giảm** 7,06 điểm %. Mức giảm gần như toàn bộ đến từ lớp 4.
- Con số 83,07% **không** chứng minh đạt mục tiêu 10 lớp.

**H16. Đã biết rò rỉ, sao không chia lại và train lại?**
- Làm lại kéo theo train lại ROI, lượng tử hóa INT8, đo lại trên bo và cập nhật toàn bộ báo cáo, không kịp trước ngày đóng băng.
- Nhóm chọn ghi rõ giới hạn (phương án A) và đo thêm trên tập sạch (phương án B). Chia lại dữ liệu (phương án C, Dataset v4) chuyển sang Hướng phát triển.

**H17. Vậy số nào là số chính?**
- Số trên tập đầy đủ vẫn là số chính, nhưng luôn ghi kèm số tập sạch và lưu ý có thể lạc quan.
- Thêm hai điểm cần nói rõ:
  - Val sạch vẫn thuộc tập val đã dùng chọn checkpoint, nên không phải holdout độc lập.
  - Tập test đã được xem trong quá trình phát triển, không phải tập holdout mới.

## 5. Tính đại diện và giới hạn

**H18. Mỗi lớp có bao nhiêu mẫu độc lập?**
- Ít. Ở test, mỗi lớp chỉ gồm 1–8 chuỗi frame, phần lớn 2–4 biển thật. Ở tập sạch, mỗi lớp còn 1–4 nhóm cảnh.
- `cam_re_trai` không còn mẫu sạch ở cả val lẫn test. Test sạch thiếu thêm `vong_xuyen`, `toc_do_40` và `di_cham`.
- Vì vậy recall theo lớp dao động mạnh giữa val và test (ví dụ `toc_do_50`: 81% ở val, 23% ở test). Một biển sai thì cả chuỗi frame sai theo.

**H19. Mất cân bằng lớp xử lý thế nào?**
- Với ROI Classifier, nhóm gán trọng số theo lớp khi train: `(trung vị số mẫu / số mẫu của lớp)^0,25`, giới hạn tối đa 4, rồi chuẩn hóa về trung bình trọng số mẫu bằng 1. Lớp hiếm nhất, `vong_xuyen`, có trọng số khoảng 1,42.
- Thêm 2.728 crop ghép biển lên nền ảnh **train** (`roi_context_v2`), chỉ dùng cho train. Val/test giữ nguyên.
- Không lật ảnh, vì nhiều biển có hướng (cấm rẽ trái/phải).
- Ảnh ghép chỉ tăng đa dạng nền, không tạo thêm quan sát đường thật.

**H20. Model có chạy được trên dữ liệu khác không?**
- Nhóm thử model INT8 đã đóng băng trên ảnh valid/test của một bộ Roboflow độc lập (jbfbz):
  - 3 lớp có trong bộ này đúng 93/113 crop (82,3%); cấm đi ngược chiều đúng 75/75.
  - 25/239 crop nền (10,5%) bị nhận thành biển, chủ yếu do nhóm biển cấm ô tô quay đầu (`No U-turn`, P.124b) có 22/29 crop bị nhận thành biển (trong đó 14 lần thành cấm quay đầu, 5 lần thành tốc độ 50).
- **Giới hạn:** chỉ 3 lớp; ảnh nguồn đã qua tăng tương phản của Roboflow; crop lấy từ bbox có sẵn. Đây không phải chạy toàn pipeline trên bo.

**H21. Model hay sai ở đâu?**
- Rà bằng mắt toàn bộ 401 crop biển test không thấy nhãn sai, nên lỗi nằm ở model và điều kiện ảnh. Các lỗi chính (phân tích `[K5]-3`):
  - Biển 50 bị đọc thành 40: trên test sạch, FP32 chỉ đúng 4/35.
  - P.104 đứng riêng: đúng 9/24 crop sạch (gộp val + test).
  - Ngược sáng: sai 8/9 crop.
  - Biển bị che: sai 4/4 crop.
- Trên crop biển test, FP32 đúng 62% crop sạch so với 88% crop trùng cảnh với train.

**H22. Biển nhỏ thì sao?**
- ROI v2 bỏ 193 biển có cạnh dài nhỏ hơn 12 px trên ảnh gốc, vì quá mờ khi phóng lên 128×128.
- Hệ thống trên bo chỉ phân loại vùng ROI cố định, không tự tìm biển trong toàn khung hình.

## 6. Bộ mẫu demo bàn test

**H23. Mẫu demo chọn thế nào, có chọn mẫu dễ để đẹp số không?**
- 63 crop đều lấy từ tập val/test sạch, nên model chưa thấy các cảnh này khi train.
- Mẫu được chốt ngày 10/12, **trước khi có dự đoán**. "Dễ" hay "khó" chỉ nói về điều kiện ảnh (kích thước, ánh sáng, che khuất, độ nét). Ngày 11/12 nhóm thêm cột dự đoán nhưng không đổi mẫu nào.
- Ngày 15/12 đã kiểm tra lại: cả 63 mẫu truy được ảnh gốc và nhãn gốc.

**H24. Kết quả trên bo so với offline?**

| Nhóm | Trên bo (lớp chiếm đa số khung) | Offline INT8 |
| :--- | ---: | ---: |
| Dễ | 20/27 | 18/27 |
| Khó | 9/24 | 9/24 |
| Nền | 8/12 | 7/12 |

- Đây là crop **chiếu qua màn hình trước camera**, không phải chạy trên đường.
- 63 crop chỉ đến từ 15 chuỗi biển. E03/K01 và E06/K08 là cùng một biển chụp ở hai điều kiện, nên không cộng thành 63 mẫu độc lập.
- Kết quả giữa các lượt đo màn hình có dao động theo môi trường: ở lượt đo lặp lại ngày 13/12 ([`bench_2026-12-13_ab_s8_s9b/README.md`](../05_firmware_esp32s3/traffic_sign_alert/results/bench_2026-12-13_ab_s8_s9b/README.md)), cùng bản S8 đạt 18–22/27 dễ, 11–12/24 khó và 8/12 nền.

**H25. Sao demo không có biển cấm rẽ trái?**
- Lớp này không còn crop sạch nào. Mọi crop có sẵn đều trùng cảnh với train, nên không đưa vào để tính kết quả.

## 7. Hướng phát triển dữ liệu

**H26. Nếu làm tiếp thì làm gì với dữ liệu?**
- **Dataset v4:** gom nhóm cảnh toàn cục (không chỉ ảnh liền kề) trên cả hai nguồn, rà bằng mắt, rồi chia lại.
- **Thêm nguồn:** đã khảo sát sơ bộ 3 bộ độc lập trên Roboflow ([`khao_sat_nguon_du_lieu_v4.md`](../01_dataset/khao_sat_nguon_du_lieu_v4.md)), ưu tiên biển 50, P.104 đứng riêng, vòng xuyến. Khi tải sẽ kiểm tra, lưu giấy phép và khử ảnh trùng giữa các nguồn trước khi chia.
- Thu thêm ảnh ban đêm và mưa thật, R.301a, W.209.
- Sau đó train, lượng tử hóa và đo lại trên bo.

## 8. Không nói

- "Model đạt 83% trên tập sạch nên đạt mục tiêu." Con số này chỉ tính trên 6 lớp.
- "Tập test là dữ liệu chưa từng thấy." Test đã được xem trong quá trình phát triển và có rò rỉ cảnh.
- "Mô hình nhận diện được biển khi xe chạy." Mới kiểm thử bàn test với crop chiếu qua màn hình.
- "Thời tiết đã được kiểm thử." Các kịch bản thời tiết chỉ là ảnh mô phỏng.
- Tỉ lệ chính xác riêng cho P.104 như một kết quả. Chỉ có 1 biển ở val và 1 biển ở test.
