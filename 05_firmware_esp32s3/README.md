# 05_firmware_esp32s3 - Phần cứng, Ngoại vi và Firmware TFLite Micro

- Phụ trách chính: Vũ Văn Duy (`[D1]`, `[D2]`), Trần Hoàng Hôn (`[H2]` ngoại vi `OLED`, `Buzzer`, `LED`)
- Phương án phần cứng đã chọn: bản tối giản trên breadboard, cảnh báo bằng OLED, LED và buzzer passive (không làm hộp chống nước, không dùng motor rung). Demo chính bằng cách phát lại video đường phố trước camera đặt trên bàn; chỉ gắn tạm lên xe để quay clip khi trời khô.

## Danh sách sản phẩm

| File / thư mục | Nội dung | Trạng thái |
| :--- | :--- | :--- |
| [`bom_and_hardware_specs.md`](./bom_and_hardware_specs.md) | `[D1]` Chọn bo `ESP32-S3-CAM N16R8`, BOM tối giản, bảng chân (né `GPIO 33-37` PSRAM), ngân sách bộ nhớ, cách lắp tạm và demo | Đã duyệt chốt (1 bo, breadboard 830 lỗ, tụ lọc nguồn, ~380k - 450k) |
| [`images/`](./images/) | Sơ đồ đấu dây, hướng dẫn chọn bo/camera, hình minh họa linh kiện nhóm B/C | Hoàn thành |
| [`mock_inference_test/`](./mock_inference_test/README.md) | `[D2]` Firmware benchmark: Flash/PSRAM, Tensor Arena và `Invoke()` của mọi model trong `models.h` (PSRAM vs SRAM), thời gian chụp QVGA/VGA, pipeline đầu-cuối theo phương án A/B/C/C2, soak 30 phút (mA, nhiệt độ, FPS), ghi số liệu ra `/sdcard/bench.csv` | Đã xong `[D5]` (28/11, model giả: QVGA ~11,7 FPS / VGA ~5,6 FPS, [smoke](./mock_inference_test/results/smoke_2026-11-28.md)) và **`[D6]` (04/12, PR #17, SSD INT8 thật 1,85 MB)**: Arena `657 KB` PSRAM, `Invoke 719 ms`, Pipeline B `767 ms` (`1,3 FPS`), soak 30 phút `0` lỗi/reset (`38,8–39,8 °C`), chưa đo `mA` ([kết quả `[D6]`](./mock_inference_test/results/d6_2026-12-04_ssd.md)). **Sẵn sàng `[D8]-2` (10/12):** nạp đo **ROI Classifier 11 lớp INT8** (`0,99 MB`, PR #23) + USB tester `mA` |
| [`traffic_sign_alert/`](./traffic_sign_alert/README.md) | Firmware demo: camera -> cắt ROI -> model phân loại/SSD -> chống báo nhầm (3 khung, mỗi biển 1 lần) -> OLED + LED + buzzer; tự báo "camera bị che"; log `CSV,alert` để đếm báo đúng / báo nhầm; có bản mô phỏng trên máy tính và Wokwi | Đã chạy ổn định ngoại vi trên bo thật 28–29/11 (OLED `0x3C`, LED, buzzer, mute), cập nhật decoder sang **10 lớp biển / `[1, 11]`** (PR #18) và đạt 10/10 logic tests. Chờ tích hợp `traffic_sign_model_int8.h` 11 lớp (`[S8]`, PR #23), xuất log `CSV,alert` và quay video demo `[D8]-3` |
| [`giai_thich_phan_viec_duy.md`](./giai_thich_phan_viec_duy.md) | Tài liệu tóm tắt phần `[D1]` - `[D4]`: chọn phần cứng, chương trình đo, chương trình cảnh báo, mô phỏng và thuật ngữ | Cập nhật 24/11 |
| [`tools/bench_report.py`](./tools/bench_report.py) | Chuyển `bench.csv` hoặc log Serial thành bảng Markdown và biểu đồ PNG cho báo cáo | Đã thử trên log thật |
| [`pio.sh`](./pio.sh) | Script build/nạp firmware khi repo nằm ở đường dẫn có dấu cách | Hoàn thành |
| [`peripherals_test/`](./peripherals_test/README.md) | `[H2]` Driver kiểm thử OLED SH1106, buzzer PWM, LED đỏ và nút mute | Hoàn thành |
