# `05_firmware_esp32s3/peripherals_test` - Kiểm thử ngoại vi ghi-đông (OLED, Buzzer, LED)

- Phụ trách: Trần Hoàng Hôn (`MSSV: 26410046`, `[H2]`)
- Nền tảng: `ESP32-S3-CAM N16R8` (`PlatformIO` + `ESP-IDF`) hoặc mô phỏng trên `Wokwi`
- Mục tiêu: kiểm thử độc lập khối cảnh báo trên ghi-đông (màn hình hiển thị icon biển báo, còi PWM, đèn LED đỏ và nút tắt còi) trước khi ghép vào pipeline camera AI.

## 1. Sơ đồ đấu nối chân (Pinout)

Lưu ý phần cứng: tất cả chân ngoại vi được chọn tránh các chân camera OV2640 và dải chân `GPIO 33-37` của Octal PSRAM trên module `ESP32-S3-WROOM-1 N16R8`.

| Ngoại vi | Linh kiện | Chân GPIO | Cách đấu nối và nguyên lý |
| :--- | :--- | :---: | :--- |
| Màn hình OLED | 1.3" I2C SH1106 (128x64) | `SDA = 41`<br>`SCL = 42` | `VCC` -> `3.3V`, `GND` -> `GND`, địa chỉ I2C `0x3C`. Driver căn đúng offset 2 cột của chip SH1106 (tránh lệch viền phải như driver SSD1306). |
| Còi cảnh báo | Buzzer passive 5V (12 mm) | `PWM = 14` | GPIO 14 xuất xung PWM `LEDC` -> trở 1 kOhm -> chân B transistor S8050; chân E -> `GND`; chân C -> cực (-) còi; cực (+) còi -> `5V` (có thể mắc nối tiếp thêm trở 100 Ohm cho còi 16 Ohm). |
| Đèn LED đỏ | LED siêu sáng 5 mm | `LED = 21` | GPIO 21 -> trở 220 - 330 Ohm -> Anode (+); Cathode (-) -> `GND`. |
| Nút bấm | Tact switch 6x6 | `BTN = 47` | Chân 1 -> GPIO 47, chân 2 -> `GND` (bật điện trở kéo lên nội bộ `GPIO_PULLUP_ENABLE`). |

![Sơ đồ đấu nối dây SVG](../images/wiring_diagram.svg)

## 2. Chính sách cảnh báo và mô phỏng 12 biển báo

Chương trình lần lượt hiển thị 12 lớp biển báo trong [`01_dataset/classes.yaml`](../../01_dataset/classes.yaml):

| Class ID | Mã QCVN | Tên biển báo | Nhóm | Mức độ | LED | Buzzer (LEDC PWM) |
| :---: | :--- | :--- | :---: | :---: | :--- | :--- |
| 0 | `P.102` | Cấm đi ngược chiều | Cấm | High | Chớp nhanh 3 nhịp | 3 tiếng bíp dồn dập (2.7 kHz, 80 ms on / 40 ms off) |
| 1 | `P.123a` | Cấm rẽ trái | Cấm | High | Chớp nhanh 3 nhịp | 3 tiếng bíp dồn dập (2.7 kHz) |
| 2 | `P.123b` | Cấm rẽ phải | Cấm | High | Chớp nhanh 3 nhịp | 3 tiếng bíp dồn dập (2.7 kHz) |
| 3 | `P.124a` | Cấm quay đầu | Cấm | High | Chớp nhanh 3 nhịp | 3 tiếng bíp dồn dập (2.7 kHz) |
| 4 | `P.104` | Cấm xe mô tô | Cấm | High | Chớp nhanh 3 nhịp | 3 tiếng bíp dồn dập (2.7 kHz) |
| 5 | `R.301a` | Hướng đi thẳng | Hiệu lệnh | Medium | Sáng giữ 180 ms | 1 tiếng bíp ngắn (2.2 kHz, 120 ms) |
| 6 | `R.303` | Vòng xuyến | Hiệu lệnh | Medium | Sáng giữ 180 ms | 1 tiếng bíp ngắn (2.2 kHz) |
| 7 | `P.127` | Tốc độ tối đa 40 | Tốc độ | Medium | Sáng giữ 180 ms | 1 tiếng bíp ngắn (2.2 kHz) |
| 8 | `P.127` | Tốc độ tối đa 50 | Tốc độ | Medium | Sáng giữ 180 ms | 1 tiếng bíp ngắn (2.2 kHz) |
| 9 | `P.127` | Tốc độ tối đa 60 | Tốc độ | Medium | Sáng giữ 180 ms | 1 tiếng bíp ngắn (2.2 kHz) |
| 10 | `W.209` | Giao nhau đèn tín hiệu | Cảnh báo | Medium | Sáng giữ 180 ms | 1 tiếng bíp ngắn (2.2 kHz) |
| 11 | `W.245` | Đi chậm | Cảnh báo | High | Chớp nhanh 3 nhịp | 3 tiếng bíp dồn dập (2.7 kHz) |

Khi nhấn nút trên `GPIO 47`, trạng thái còi chuyển qua lại giữa `MUTE: BAT` và `MUTE: TAT`; lúc tắt tiếng thì OLED và LED vẫn hiển thị bình thường.

## 3. Cấu trúc thư mục mã nguồn

```text
05_firmware_esp32s3/peripherals_test/
  CMakeLists.txt           File build gốc ESP-IDF
  platformio.ini           Cấu hình PlatformIO cho ESP32-S3
  sdkconfig.defaults       Cấu hình Flash 16 MB và Octal PSRAM
  diagram.json             Sơ đồ mạch mô phỏng Wokwi
  wokwi.toml               Cấu hình firmware cho Wokwi
  README.md                Tài liệu hướng dẫn
  src/
    CMakeLists.txt         Đăng ký component và include headers
    font5x7.h              Bảng font ASCII 5x7
    sign_icons.h           Bitmap 32x32 pixel cho 12 lớp biển báo
    sh1106_oled.h          Driver I2C màn hình SH1106 1.3" (128x64)
    buzzer_alert.h         Driver còi Buzzer PWM LEDC
    led_alert.h            Driver LED đỏ và nút bấm chống dội
    main.cpp               Chương trình kiểm thử lần lượt 12 biển báo
```

## 4. Biên dịch và chạy thử

### Cách 1: PlatformIO

Mở terminal tại thư mục `05_firmware_esp32s3/peripherals_test/`:

```powershell
# 1. Biên dịch
pio run

# 2. Cắm cáp USB Type-C vào cổng UART và nạp code
pio run -t upload

# 3. Xem log Serial
pio device monitor
```

### Cách 2: Mô phỏng Wokwi trong VS Code

1. Cài tiện ích mở rộng **Wokwi for VS Code**.
2. Mở file `diagram.json`.
3. Bấm **Play** để quan sát OLED hiển thị icon, LED chớp và còi kêu trên trình duyệt.
