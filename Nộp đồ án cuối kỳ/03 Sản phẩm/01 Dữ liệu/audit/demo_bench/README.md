# Bộ mẫu demo bàn test (`demo_bench` — 63 mẫu sạch)

Thư mục này chứa danh sách lựa chọn ([`selection.csv`](./selection.csv)), danh sách đầy đủ theo thứ tự phát kèm dự đoán offline ([`demo_samples.csv`](./demo_samples.csv)) và ảnh tổng quan ([`contact_sheet.jpg`](./contact_sheet.jpg)) dùng cho kiểm thử trên bàn (bench test) hệ thống ESP32-S3.

## 1. Cơ cấu bộ mẫu
- **Tổng số:** **63 crop** (từ 29 nhóm mẫu trong `selection.csv`), chia thành 3 nhóm theo điều kiện ảnh (chọn trước khi chấm dự đoán):
  - **27 mẫu dễ (`de`):** 9 lớp biển × 3 frame rõ nét, đủ sáng (`E01–E09`).
  - **24 mẫu khó (`kho`):** 8 tình huống thực tế (`K01–K08`: ngược sáng, che khuất một phần, biển nhỏ 8–16 px, mờ tương phản thấp, biển treo sát nhau trên giá long môn).
  - **12 mẫu nền (`nen`):** 8 biển ngoài 10 lớp (`N01–N08`, mẫu âm khó như tốc độ 80, cấm ô tô, tam giác vàng khác) và 4 cảnh đường không có biển (`N09–N12`).
- **Chống rò rỉ dữ liệu:** **63/63 crop** đều nằm trong tập sạch [`../issue25/clean_val.csv`](../issue25/clean_val.csv) / [`../issue25/clean_test.csv`](../issue25/clean_test.csv) (mô hình chưa từng thấy các cảnh này khi huấn luyện).
- **Lý do thiếu lớp `1: cam_re_trai`:** theo kiểm định Issue #25, lớp `cam_re_trai` có **0 nhóm sạch** ở cả `val` lẫn `test`, nên không đưa vào bộ 63 mẫu chuẩn để bảo đảm nguyên tắc không dùng ảnh rò rỉ.

## 2. Kết quả đối chiếu offline trên crop gốc (argmax)
Số liệu trong `demo_samples.csv` (mô hình ROI Classifier 11 lớp `128×128`):

| Nhóm mẫu | FP32 đúng | INT8 đúng | Ghi chú |
| :--- | :---: | :---: | :--- |
| Dễ (`de`) | 18 / 27 | 18 / 27 | Model yếu trên cảnh mới ở `E04` (`P.104`), `E07` (`toc_do_50`), `E09` (`di_cham`) |
| Khó (`kho`) | 12 / 24 | 9 / 24 | Sụt giảm mạnh khi ngược sáng (`K01`), bị che (`K04`) và `toc_do_50` (`K02`, `K06`) |
| Nền (`nen`) | 7 / 12 | 7 / 12 | 5 biển ngoài danh mục (`N01`, `N03–N06`) dễ bị báo nhầm |
| **Tổng** | **37 / 63 (58,7%)** | **34 / 63 (54,0%)** | Dùng làm mốc đối chiếu với kết quả quay qua camera ESP32-S3 |

## 3. Chú giải `contact_sheet.jpg`
- Dòng 1–2 dưới mỗi ô: số thứ tự, mã mẫu (`E*`/`K*`/`N*`), nhóm (`DE`/`KHO`/`NEN`) và nhãn đúng.
- Dòng 3: dự đoán offline dạng `F:<FP32> I:<INT8>` (`OK` = dự đoán đúng nhãn; `bg` = dự đoán thành nền `background`; các mã khác là tên viết tắt lớp bị dự đoán nhầm).
