# `[D8]` Kiểm tra trước ROI Classifier trên TFLite Micro (08/12/2026)

Mục đích: biết sớm ROI Classifier 11 lớp (10 biển + nền) cần bao nhiêu Tensor Arena, dùng op nào, có vừa SRAM trong không, trước khi có bản INT8 thật từ `[S8]`.

Cách làm:
- Dựng đúng kiến trúc của `build_model()` trong `03_models_benchmark/train_roi_classifier.py`: MobileNetV2 không top + GlobalAveragePooling + Dropout + Dense softmax 11 lớp, batch cố định 1.
- **Trọng số ngẫu nhiên.** Arena và danh sách op chỉ phụ thuộc kiến trúc, không phụ thuộc trọng số. Kết quả phân loại vô nghĩa, không dùng để nói về độ chính xác.
- Lượng tử full INT8 bằng `TFLiteConverter` (TensorFlow 2.20), rồi chạy bằng gói Python `tflite-micro` (TFLite Micro thật, chạy trên máy tính).
- Script: [`../../tools/make_roi_sweep_models.py`](../../tools/make_roi_sweep_models.py).

Đối chiếu độ tin cậy của cách đo arena trên máy tính: SSD035 đo bằng `tflite-micro` trên máy tính cần 663,5 KB, trên bo `[D6]` đo được 657,3 KB (lệch ~1%).

## Kết quả trên máy tính

| Cấu hình | `.tflite` INT8 | Phép nhân-cộng (MMAC) | Arena (KB) | Vừa SRAM trống trên bo? |
| :--- | ---: | ---: | ---: | :--- |
| alpha 0,5 · 128×128 (cấu hình Trung đang train) | 925 KB | 31,3 | **343,8** | Không, phải chạy PSRAM |
| alpha 0,35 · 128×128 | 591 KB | 19,0 | 310,3 | Không, phải chạy PSRAM |
| alpha 0,5 · 96×96 | 925 KB | 17,6 | 231,8 | Có thể, sát giới hạn |
| alpha 0,35 · 96×96 | 591 KB | 10,7 | 205,3 | Có thể |
| *SSD035 · 160×160 (`[D6]`, đối chiếu)* | *1.890 KB* | *101,7* | *663,5* | *Không (đo trên bo: PSRAM)* |

- Op của cả 4 cấu hình: `ADD`, `CONV_2D`, `DEPTHWISE_CONV_2D`, `FULLY_CONNECTED`, `MEAN`, `SOFTMAX`. Tất cả đã có trong `resolver()` của `traffic_sign_alert` và `mock_inference_test`, không phải sửa firmware.
- Đầu ra `[1, 11]` int8, khớp layout classifier mà firmware 10 lớp chờ.
- TFLite Micro và TFLite thường cho đầu ra giống hệt nhau (lệch 0 bước lượng tử, top-1 trùng 8/8 ảnh).
- SRAM trong còn trống trên bo (log `[D6]`): 314 KB lúc khởi động, **279 KB sau khi bật camera**. Firmware cần một khối liền mạch, thực tế còn ít hơn con số tổng.

## Nhận xét

- Phần lớn arena nằm ở tầng đầu: ảnh 128 cho tensor 64×64×48 (~192 KB). Giảm alpha từ 0,5 xuống 0,35 gần như không giảm arena vì số kênh tầng đầu đã chạm mức tối thiểu 16. **Giảm ảnh vào xuống 96 mới đưa arena xuống dưới 240 KB.**
- Cấu hình alpha 0,5 · 128 sẽ chạy trên PSRAM như SSD. Ước lượng thô theo tỷ lệ phép tính với SSD035 (719 ms cho 101,7 MMAC trên PSRAM, ~7 ms/MMAC): alpha 0,5 · 128 khoảng **220 ms/khung**, chưa đạt mục tiêu < 150 ms. Hai cấu hình 96×96 ước lượng 75 - 125 ms, và còn nhanh hơn nếu arena vào được SRAM. **Đây chỉ là ước lượng tuyến tính, chưa đo trên bo.**
- Đề xuất: ngoài bản alpha 0,5 · 128, nhánh huấn luyện xuất thêm một bản 96×96 làm phương án dự phòng, chọn theo số đo thật trên bo và độ chính xác validation.

## Đo trên bo (khi cắm bo)

Env `roi_sweep` của `mock_inference_test` nạp cả 4 cấu hình trên và đo arena, `Invoke()` ở PSRAM và SRAM, FPS pipeline (model đầu tiên alpha 0,5 · 128):

```bash
python3 05_firmware_esp32s3/tools/make_roi_sweep_models.py
```

```bash
./05_firmware_esp32s3/pio.sh mock_inference_test run -e roi_sweep -t clean
```

```bash
./05_firmware_esp32s3/pio.sh mock_inference_test run -e roi_sweep -t upload
```

Header sinh ra nằm trong `04_tinyml_optimization/roi_sweep/` (đã chặn trong `.gitignore`, mỗi file 3,7 - 5,8 MB).

Trạng thái: **chưa đo trên bo**. Kết quả trên máy tính không thay thế số đo `[D8]-2` với model INT8 thật của `[S8]`.
