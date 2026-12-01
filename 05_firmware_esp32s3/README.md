# 05_firmware_esp32s3 - Phần cứng, Ngoại vi và Firmware TFLite Micro

- Phụ trách chính: Vũ Văn Duy (`[D1]`, `[D2]`), Trần Hoàng Hôn (`[H2]` ngoại vi `OLED`, `Buzzer`, `LED`)
- Phương án phần cứng đã chọn: bản tối giản trên breadboard, cảnh báo bằng OLED, LED và buzzer passive (không làm hộp chống nước, không dùng motor rung). Demo chính bằng cách phát lại video đường phố trước camera đặt trên bàn; chỉ gắn tạm lên xe để quay clip khi trời khô.

## Danh sách sản phẩm

| File / thư mục | Nội dung | Trạng thái |
| :--- | :--- | :--- |
| [`bom_and_hardware_specs.md`](./bom_and_hardware_specs.md) | `[D1]` Chọn bo `ESP32-S3-CAM N16R8`, BOM tối giản, bảng chân (né `GPIO 33-37` PSRAM), ngân sách bộ nhớ, cách lắp tạm và demo | Đã duyệt chốt (1 bo, breadboard 830 lỗ, tụ lọc nguồn, ~380k - 450k) |
| [`images/`](./images/) | Sơ đồ đấu dây, hướng dẫn chọn bo/camera, hình minh họa linh kiện nhóm B/C | Hoàn thành |
| [`mock_inference_test/`](./mock_inference_test/README.md) | `[D2]` Firmware benchmark: Flash/PSRAM, Tensor Arena và `Invoke()` của mọi model trong `models.h` (PSRAM vs SRAM), thời gian chụp QVGA/VGA, pipeline đầu-cuối theo phương án A/B/C/C2, soak 30 phút (mA, nhiệt độ, FPS), ghi số liệu ra `/sdcard/bench.csv` | Đã chạy trên bo thật 28/11 (model giả): Flash 16 MB, PSRAM 8 MB, OV3660, QVGA ~11,7 FPS / VGA ~5,6 FPS ([kết quả](./mock_inference_test/results/smoke_2026-11-28.md)). Chờ model thật để soak 30 phút |
| [`traffic_sign_alert/`](./traffic_sign_alert/README.md) | Firmware demo: camera -> cắt ROI -> model phân loại/SSD -> chống báo nhầm (3 khung, mỗi biển 1 lần) -> OLED + LED + buzzer; tự báo "camera bị che"; log `CSV,alert` để đếm báo đúng / báo nhầm; có bản mô phỏng trên máy tính và Wokwi | Đã chạy trên bo thật 28/11 (model giả): OLED `0x3C` hiện màn hình chờ và "camera bị che", ~5,6 FPS. Mạch đầy đủ chạy ổn định 29/11. Logic đạt 10/10 kiểm thử |
| [`giai_thich_phan_viec_duy.md`](./giai_thich_phan_viec_duy.md) | Tài liệu tóm tắt phần `[D1]` - `[D4]`: chọn phần cứng, chương trình đo, chương trình cảnh báo, mô phỏng và thuật ngữ | Cập nhật 24/11 |
| [`tools/bench_report.py`](./tools/bench_report.py) | Chuyển `bench.csv` hoặc log Serial thành bảng Markdown và biểu đồ PNG cho báo cáo | Đã thử trên log thật |
| [`pio.sh`](./pio.sh) | Script build/nạp firmware khi repo nằm ở đường dẫn có dấu cách | Hoàn thành |
| [`peripherals_test/`](./peripherals_test/README.md) | `[H2]` Driver kiểm thử OLED SH1106, buzzer PWM, LED đỏ và nút mute | Hoàn thành |
