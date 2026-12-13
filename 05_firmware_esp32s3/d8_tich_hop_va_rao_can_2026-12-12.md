# `[D8]` Tích hợp model `[S8]` lên bo và rào cản phần cứng / phần mềm - 12/12/2026

Người viết: Vũ Văn Duy (`[D8]`). Mục đích: cả nhóm cùng một góc nhìn về **cái gì đã chạy thật trên bo**,
**cái gì còn chặn**, và **quyết định nào nhóm cần chốt** trước buổi bảo vệ đã đăng ký ngày 23/12/2026.
Mỗi số ghi rõ là **đo trên bo** hay **ước tính**. Số đo chi tiết: [`mock_inference_test/results/d8_2026-12-12_roi11.md`](mock_inference_test/results/d8_2026-12-12_roi11.md).

## 1. Hiện trạng tích hợp

```mermaid
flowchart LR
    CAM["OV3660<br/>QVGA 320x240 RGB565<br/>chụp 90 ms"] --> ROI["Cắt ô 160x160<br/>góc trên-phải<br/>+ resize 128x128 (~4 ms)"]
    ROI --> M["ROI Classifier 11 lớp INT8 [S8]<br/>arena 397 KB ở PSRAM<br/>Invoke ~298 ms"]
    M --> P["AlertPolicy<br/>3 khung liên tiếp, score ≥ 0,6"]
    P --> OUT["OLED SH1106 + LED + buzzer"]
    M -. "CSV,view ~1 khung/s<br/>460800 baud" .-> V["serial_camera_viewer.py<br/>trên laptop"]
```

| Khối | Trạng thái | Bằng chứng |
| :--- | :--- | :--- |
| Model `[S8]` (Sơn, PR #23) trên bo | **Chạy được**, `tflm_device_verified = true` | Preflight header `6a44f2c9…` / `.tflite` `8400f48a…`; log `bench_2026-12-12_roi11_run1.log` |
| Pipeline B (QVGA + ROI 160) | 301,7 ms/khung = **3,3 FPS** (mục tiêu < 150 ms, ≥ 5 FPS: **chưa đạt**) | Đo trên bo, `d8_roi11_gate.md` |
| Soak 30 phút | 0 lỗi, không reset, PSRAM không giảm, 42,8-45,8 °C; 178/180 mốc (2 dòng mất trên đường USB-Serial) | Đo trên bo |
| Demo `traffic_sign_alert` | OLED (I2C 0x3C, GPIO41/42), LED 21, nút 47, buzzer khởi động OK | `alert_2026-12-12_roi11.log` |
| Chiều ảnh camera | **Đã sửa**: OV3660 trên bo nhóm bị xoay 180° (biển "60" hiện thành "09") | Commit `fix(D8): rotate OV3660 image 180 degrees` |
| Viewer ảnh camera (Hôn, `4be9784`) | **Chạy được sau khi sửa baud** (24 khung / 30 s) | Commit `fix(viewer): select custom UART console…` |

## 2. Rào cản phần cứng

| # | Rào cản | Số liệu | Hệ quả |
| :---: | :--- | :--- | :--- |
| H1 | **Arena không vừa SRAM trong** | Arena 397 KB > khối SRAM trống lớn nhất 216 KB (sau khi bật camera) | Model buộc chạy PSRAM (chậm hơn). Ngay cả bản α 0,35 / 96 (arena 240 KB) vẫn không vừa |
| H2 | **Tốc độ suy luận** | Invoke 283,6 ms (benchmark) / ~298 ms (trong pipeline) | Đây là nút thắt chính, không phải camera |
| H3 | **Camera không phải nút thắt** | Chụp QVGA 90 ms (~11 FPS), VGA 180 ms (~5,5 FPS), chạy song song với Invoke | Có tăng tốc model thì QVGA còn dư đến ~11 FPS; VGA tự giới hạn ~5,5 FPS |
| H4 | **Độ phân giải → tầm nhận biển** | *Ước tính* (FOV ~66°, biển Ø70 cm): QVGA ~39 px ở 5 m, ~19 px ở 10 m, ~10 px ở 20 m; VGA gấp đôi | Ở QVGA chỉ nhận chắc biển trong vài mét; chữ số 40/50/60 nhỏ dễ nhầm. Chưa đo trên bo |
| H5 | **ROI cố định** | Ô 160×160 góc trên-phải ≈ 33% diện tích khung QVGA | Biển ngoài ô = không thấy. Demo phải đặt biển đúng ô (dùng viewer để căn) |
| H6 | **Ống kính lấy nét cố định, màn trập cuộn** | Ảnh màn laptop ở ~15 cm có lúc mờ; chưa đo rung trên xe | Demo bàn: giữ khoảng cách và biển đủ lớn; gắn xe: dễ nhoè |
| H7 | **Chiều ảnh phụ thuộc bo** | OV3660 bo nhóm: cần `vflip=0, hmirror=1` (ví dụ Espressif dùng `vflip=1`) | Đổi bo/camera phải kiểm tra lại bằng viewer |
| H8 | **Chưa có số đo dòng điện** | Không có USB tester trong lượt 12/12 | Mục `mA` trong báo cáo vẫn "chưa đo" |

## 3. Rào cản phần mềm / tích hợp

| # | Rào cản | Chi tiết | Cách xử lý |
| :---: | :--- | :--- | :--- |
| S1 | **Viewer làm chậm demo** | Viewer luôn bật trong mọi env: FPS 3,3 → **2,5** (đo trên bo), vì mỗi giây nén JPEG + gửi Serial | Đề xuất tách thành env riêng (`-DCE340_VIEWER=1`); số D8 (3,3 FPS) là **không bật viewer**. Cần Hôn đồng ý |
| S2 | **Baud 460800 không ăn** | ESP-IDF chỉ dùng `CONFIG_ESP_CONSOLE_UART_BAUDRATE` khi chọn console UART *custom*; mặc định khóa 115200 → viewer chỉ thấy rác | Đã sửa trong `sdkconfig.defaults` |
| S3 | **`sdkconfig.<env>` cũ không tự sinh lại** | `pio run -t clean` **không** xóa `sdkconfig.<env>`, nên đổi `sdkconfig.defaults` không có tác dụng | Xóa `sdkconfig.<env>` một lần (trên Mac/`pio.sh`: trong `~/ce340-build/05_firmware_esp32s3/<project>/`) |
| S4 | **Viewer trên macOS** | Python hệ thống (`/usr/bin/python3`) đi kèm Tk 8.5 → cửa sổ trắng | Dùng Python ≥ 3.11 (Tk 8.6/9.0), xem README `traffic_sign_alert` |
| S5 | **SHA256SUMS từ Windows** | Xuống dòng CRLF → `shasum -c` báo "FAILED open or read" dù file đúng | `tr -d '\r' < SHA256SUMS.txt \| shasum -a 256 -c -` |
| S6 | **Header model không nằm trong git** | `04_tinyml_optimization/traffic_sign_model_int8.h` bị bỏ qua; thiếu file thì firmware tự dùng model mock (build vẫn thành công!) | Kiểm tra Flash ~1,6 MB (có model thật) chứ không phải ~0,6 MB (mock); chạy `tools/d8_roi_preflight.py` trước khi nạp |
| S7 | **Đường dẫn có dấu cách** | ESP-IDF không build được trong thư mục có dấu cách | `pio.sh` build ở thư mục gương `~/ce340-build` |
| S8 | **Dòng Serial bị mất** | 2/180 mốc soak mất trên đường USB-Serial, bo không reset | Trích CSV bằng `grep -ao 'CSV,.*'`; cần đủ 180 mốc thì chạy lại soak |

## 4. Hướng tăng tốc đã đo (`roi_sweep`, trọng số ngẫu nhiên, chỉ đo tốc độ)

| Cấu hình | Invoke PSRAM | Arena | Ghi chú |
| :--- | ---: | ---: | :--- |
| α 0,5 / 128 (= kiến trúc `[S8]`) | 283,9 ms | 359,6 KB | Khớp `[S8]` 283,6 ms → phép đo đáng tin |
| α 0,35 / 128 | 214,0 ms | 342,2 KB | |
| α 0,5 / 96 | 169,4 ms | 266,1 KB | Vẫn chưa < 150 ms |
| α 0,35 / 96 | **126,0 ms** | 239,7 KB | Cấu hình duy nhất < 150 ms; ~7 FPS pipeline (ước tính) |

Đánh đổi của 96×96: mất ~44% số pixel so với 128 (đúng chỗ chi tiết chữ số 40/50/60 và mũi tên rẽ trái/phải - cũng là điểm yếu `toc_do_50` mà K5-3 của Khang đã chỉ ra), **chưa có số accuracy**, cần train + lượng tử hoá + đo lại trên bo trong ~4 ngày.

## 5. Nhóm cần chốt

1. **Model cho demo/báo cáo:** giữ `[S8]` 128 (3,3 FPS, có số accuracy) và nêu giới hạn, hay thử α 0,35/96 làm phương án phụ (Trung/Sơn)? Đề xuất: giữ 128 làm bản chính.
2. **Viewer:** tách khỏi env demo mặc định (Hôn) để không kéo FPS xuống 2,5?
3. **`confirm_frames` 3 → 2?** Cảnh báo nhanh hơn (~0,9 s → ~0,6 s ở 3,3 FPS) nhưng có thể nhầm nhiều hơn; chưa đo.
4. **Đo `mA`:** ai mượn được USB tester?

## 6. Cách tái hiện

Các lệnh viewer dưới đây ghi lại trạng thái tại thời điểm đo 12/12. Sau đó viewer đã được thay bằng logger chỉ ghi Serial, không truyền ảnh; hướng dẫn hiện tại nằm trong [`traffic_sign_alert/README.md`](traffic_sign_alert/README.md).

```bash
python3 05_firmware_esp32s3/tools/d8_roi_preflight.py                    # đúng model [S8]?
./05_firmware_esp32s3/pio.sh mock_inference_test run -t upload            # benchmark (baud 115200)
./05_firmware_esp32s3/pio.sh traffic_sign_alert run -e esp32s3_qvga -t upload   # demo + viewer (baud 460800)
python3 05_firmware_esp32s3/traffic_sign_alert/tools/serial_camera_viewer.py --port <cổng>
```
