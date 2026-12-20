# Tập kiểm tra ngoài `jbfbz` (External ROI Test)

Thư mục này lưu danh mục lớp ([`classes.txt`](./classes.txt)) và bảng ánh xạ từng crop ([`manifest.csv`](./manifest.csv)) dùng để đánh giá độc lập mô hình ROI Classifier 11 lớp đã đóng băng trên ảnh ngoài Dataset v3 (không huấn luyện, không chỉnh ngưỡng).

## 1. Nguồn dữ liệu gốc
- **Dataset:** [Vietnamese Traffic Signs Detection (`jbfbz`, v7)](https://universe.roboflow.com/vietnamese-traffic-signs-detection-jbfbz/vietnamese-traffic-signs-detection/dataset/7) trên Roboflow Universe (giấy phép CC BY 4.0, định dạng YOLOv8).
- **Quy cách cắt crop:** `128×128`, margin cố định `0,20`, tái lập bằng `02 Mã nguồn/AI_TinyML/01_dataset/tools/build_external_roi_test.py`.

## 2. Ánh xạ nhãn (đã kiểm tra trực quan từng lớp)

| Lớp nguồn (`source_class`) | Đích (`class_id` / `class_name`) | Số crop (sạch / tổng) | Ghi chú |
| :--- | :--- | ---: | :--- |
| `No going opposite` | `0` (`cam_di_nguoc_chieu`) | 75 / 265 | Biển `P.102` |
| `Roundabout ahead` | `5` (`vong_xuyen`) | 26 / 50 | Biển `R.303` |
| `Speed limit 60kmh` | `8` (`toc_do_60`) | 12 / 75 | Biển `P.127` 60 km/h |
| `No U-turn` | `10` (`background`) | 29 / 54 | Thực chất là **`P.124b` (cấm ô tô quay đầu, có hình ô tô)** → mẫu âm khó cho xe máy theo quy tắc `sources.yaml` |
| `No stopping`, `No waiting` | `10` (`background`) | 210 / 678 | Biển `P.130`, `P.131a` (ngoài 10 lớp) |

## 3. Quy tắc lọc mẫu khi đánh giá (tránh lệch do augment & trùng nhóm split)
- Toàn bộ `manifest.csv` gồm **1.122 crop** từ 844 ảnh gốc sau khi gộp các bản sao `.rf.<hash>` / `- Copy` (có 67 nhóm `group` xuất hiện trên nhiều split của bản export gốc).
- **Khi báo cáo kết quả chính, chỉ sử dụng 352 crop sạch có `augmented == 0`** (278 ảnh từ `valid`/`test`, gồm 113 crop thuộc 3 lớp biển và 239 crop nền).
- 770 crop mang cờ `augmented == 1` (chỉ có trong split `train` của Roboflow, có nhiễu muối tiêu với `noise_frac` lên tới `0,4243`) được tách riêng chỉ để tham khảo và **không dùng chung** với tập sạch cũng như không dùng để fine-tune theo cột `split`.
