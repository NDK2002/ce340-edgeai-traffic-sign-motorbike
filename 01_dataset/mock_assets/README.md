# Mock Assets - Bộ dữ liệu và mô hình mẫu (`[H1]`)

Thư mục này chứa tài nguyên mẫu nhỏ để các thành viên chạy thử pipeline ngay trong Tuần 4 mà không phải chờ dữ liệu và trọng số thật:

1. `images/mock_01.jpg .. mock_05.jpg` và `labels/mock_01.txt .. mock_05.txt`:
   - 5 ảnh 320x320 kèm nhãn YOLO khớp 12 lớp trong [`classes.yaml`](../classes.yaml) (dùng cùng [`data_mock.yaml`](./data_mock.yaml)).
   - Dùng cho Khang (`[K2]`) thử `Albumentations` và Trung (`[T2]`) chạy thử train 2 - 5 epochs.
2. `mock_model_int8.tflite` và `mock_model_int8.h`:
   - Mô hình CNN phân loại Full INT8 đầu vào `[1, 160, 160, 3]` (`int8`) và đầu ra `[1, 12]` (`int8`) tương ứng 12 lớp biển báo.
   - Dùng cho Sơn (`[S2]`) đối chiếu định dạng `.tflite`/`.h` và Duy (`[D2]`) kiểm tra biên dịch cùng cấp phát `kTensorArenaSize` trên `tflite-micro` (`ESP32-S3-CAM N16R8`).
