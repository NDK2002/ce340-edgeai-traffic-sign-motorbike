# Đối chiếu đầu vào S8 ngày 17/12

Mục tiêu là xem S8 trên máy tính phân loại thế nào khi nhận đúng tensor camera
của bo. Mỗi tệp gtNN tương ứng một mốc trong clip PVD dừng hình. Xem nhãn theo
thứ tự trong [gt_freeze.csv](../demo_run_2026-12-16/gt_freeze.csv).

Trong 13 log, gt00–gt10 có 11 tensor DUMPIN hoàn chỉnh. Chỉ gt10 có thêm
CSV,pred trùng t_ms. Ô bo trống trong compare.csv cho biết thiếu dự đoán tương
ứng. Không lấy dòng của khung kế tiếp. gt11 và gt12 không đủ dữ liệu để so sánh.
compare_sheet.jpg minh họa các crop và dự đoán. Cột bão hòa ×1,8 là thử nghiệm
trên ảnh dựng lại. Phép thử này không loại trừ ảnh hưởng của camera hoặc ánh sáng.

Để tái lập từ traffic_sign_alert, dùng bản sao log để giữ nguyên kết quả gốc.
Cần Python với TensorFlow, NumPy, Pillow và header S8. Thêm --keras với đường
dẫn model FP32 nếu muốn tính cột FP32.

```bash
mkdir -p /tmp/ce340-dumpin-check
cp results/dumpin_2026-12-17/gt*.log /tmp/ce340-dumpin-check/
python3 tools/dumpin_compare.py --logs /tmp/ce340-dumpin-check \
  --header ../../04_tinyml_optimization/traffic_sign_model_int8.h \
  --gt results/demo_run_2026-12-16/gt_freeze.csv
```

Phép so sánh từng giá trị INT8 trên 13/13 khung dùng cặp DUMPIN và DUMPOUT
cùng mốc trong [lượt ngày 18/12](../espnn160_check_2026-12-18/README.md).
