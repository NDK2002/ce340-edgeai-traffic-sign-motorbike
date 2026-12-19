# Smoke test sau PR #32 và A/B mức tối ưu compiler – 16/12/2026

- **Bo:** ESP32-S3 N16R8 + OV3660, cổng `/dev/cu.usbmodem5D2F0146331` (WCH CH343, UART0 console).
- **Firmware:** `traffic_sign_alert` env `esp32s3_qvga`, nhánh `duy/week9-demo` (từ `upstream/main` 7d9039d, có PR #32 + `CSV,pred`, chế độ ngắm, nút nhiều lần).
- **Model:** S8 ROI classifier 11 lớp INT8, header SHA256 `6a44f2c9…` (tflite `8400f48a…`), `CSV,model` 1.038.768 byte, arena 406.136 byte ở PSRAM.
- **Cảnh:** camera để trên bàn, không có biển (model trả lớp nền 10, điểm 1,00). Đo 75 giây mỗi lượt, bỏ 5 dòng `CSV,status` đầu.

## Kết quả

| Build | firmware.bin SHA256 | FPS TB | Xử lý khung TB (ms) | Max (ms) | Khung có `CSV,pred` | Lỗi / reset |
| :--- | :--- | ---: | ---: | ---: | ---: | :---: |
| `-Og` (sdkconfig cũ, 460800 baud) | `3379ab2c…` | 3,20 | 295,2 | 296,9 | 236 | 0 / 0 |
| `-O2` (`CONFIG_COMPILER_OPTIMIZATION_PERF`, 115200 baud) | `3c2d16c5…` | 3,21 | 295,4 | 296,8 | 236 | 0 / 0 |

- `-O2` của PR #32 không đổi độ trễ: thời gian nằm ở kernel ESP-NN (đã tối ưu sẵn bằng assembly) và băng thông PSRAM, không phụ thuộc mức tối ưu của phần C++ còn lại.
- So với số đo 12/12 (Pipeline B 301,7 ms, 3,3 FPS): khớp trong khoảng dao động.

## Lưu ý

- Trước lượt này, thư mục gương `~/ce340-build` giữ `sdkconfig.esp32s3_qvga` từ lần build có viewer (460800 baud, `-Og`). File này đè lên `sdkconfig.defaults`, nên PR #32 build ra vẫn là `-Og` và log ở 115200 thành ký tự rác (`serial_baud_mismatch.log`). Đã đổi tên file cũ thành `sdkconfig.esp32s3_qvga.stale-460800-Og` để build sinh lại từ `sdkconfig.defaults`. `sdkconfig_Og.txt` / `sdkconfig_O2.txt` là bản chụp cấu hình của từng lượt.
- Ai build trên máy khác: xoá `sdkconfig.<env>` một lần sau khi `sdkconfig.defaults` đổi, rồi kiểm tra `grep CONFIG_COMPILER_OPTIMIZATION_PERF sdkconfig.<env>`.

## Tệp

- `run_Og.log`, `run_O2.log`: log Serial gốc.
- `serial_baud_mismatch.log`: lượt đầu đọc sai baud, giữ lại làm bằng chứng.

## Nút bấm và chế độ ngắm (`run_buttons2.log`, bản `-O2`)

- Nhấn 2 lần → `CSV,mark,285585,2` (mốc số 1 bấm trước khi bắt đầu ghi log). Nhấn 4 lần → `CSV,aim,289475,1`. Nhấn 4 lần lần nữa → `CSV,aim,306545,0`. Nhấn 1 lần lúc đang ngắm đổi kiểu xem, theo thiết kế không ghi log.
- Lúc đang ngắm: 13 dòng status, 3,20 FPS, 297,7 ms/khung. Lúc bình thường: 85 dòng status, 3,21 FPS, 295,4 ms/khung. Tạo ảnh thu nhỏ cho OLED tốn thêm khoảng 2 ms/khung.
- `run_buttons.log`: lượt nghe đầu, không ai bấm trong lúc ghi log, giữ lại cho đủ.
