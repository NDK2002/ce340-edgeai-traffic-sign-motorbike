# `[D8]` Kịch bản kiểm thử bàn và demo `traffic_sign_alert`

Dùng cho `[D8]-2` (kiểm thử trên bàn), `[D8]-3` (log `CSV,alert`, video) và `[D8]-4` (diễn tập, firmware dự phòng). Không chạy thử trên đường công cộng.

## 1. Chọn cấu hình (cổng kỹ thuật 12/12)

| Env | Khung chụp | Vùng đưa vào model | Khi nào dùng |
| :--- | :--- | :--- | :--- |
| `esp32s3_n16r8` (mặc định) | VGA 640×480 | Ô 160×160 cố định góc trên-phải | Phương án C |
| `esp32s3_qvga` | QVGA 320×240 | Ô 160×160 cố định góc trên-phải | Phương án B: chụp nhanh hơn ~4 lần, ô cắt bao vùng rộng gấp đôi nên biển nhỏ hơn trong ảnh vào |
| `esp32s3_auto_roi` | VGA | Tối đa 3 vùng tìm theo màu | Chỉ bật nếu qua cổng 12/12 |

- Nạp cả `esp32s3_n16r8` và `esp32s3_qvga` với cùng model INT8 thật, chạy cùng kịch bản mục 3, chọn bản có FPS cao hơn mà không tăng sót/nhầm.
- Dòng `CSV,cfg` đầu log ghi cấu hình đang chạy (`VGA`/`QVGA`, cạnh ROI, `auto_roi`). Giữ dòng này trong mọi log nộp nhóm.
- Model phải là classifier `[1, 11]` (10 biển + nền) hoặc `[1, 10]`. Model SSD035 cũ (13 đầu ra lớp) bị từ chối lúc khởi động, OLED báo `LOI MODEL`. Muốn chạy thử trước khi có model thật thì tạm chuyển `04_tinyml_optimization/traffic_sign_model_int8.h` ra ngoài và build sạch, firmware sẽ dùng model mock.

## 2. Checklist trước khi chạy

- [ ] Nguồn 5V/2A (sạc dự phòng hoặc cục sạc), cáp USB ngắn, cáp dự phòng.
- [ ] Tụ 470 µF trên đường 5V, GND breadboard thông suốt cả hai thanh.
- [ ] Log khởi động có `rst:0x1 (POWERON)` một lần, `CSV,i2c,0,0x3C`, `CSV,sensor,OV3660`, `CSV,model,...,classifier`.
- [ ] OLED hiện `DANG QUAN SAT`, còi kêu chào.
- [ ] Camera cố định, biển in đặt đúng vùng góc trên-phải khung hình (xem cột `top` trong `CSV,status` đổi khi đưa biển vào).
- [ ] Ánh sáng phòng đều, không chói thẳng vào biển in.

## 3. Kịch bản kiểm thử bàn

Mở Serial monitor và ghi lại `t_ms` (cột thứ 3 của `CSV,status`) lúc đưa biển vào và lấy ra. Mỗi biển giữ khoảng 5 giây.

| Bước | Thao tác | Kỳ vọng |
| :---: | :--- | :--- |
| 1 | Không có biển, để nền phòng 10 giây | Không cảnh báo |
| 2 | Lần lượt 10 biển, lớp 0 → 9, mỗi biển trong vùng ROI | Mỗi biển một cảnh báo đúng lớp sau 3 khung, OLED hiện icon, LED nháy, còi kêu |
| 3 | Giữ nguyên một biển 15 giây | Chỉ báo 1 lần |
| 4 | Biển tốc độ 40 rồi 60 | OLED giữ biển tốc độ mới nhất |
| 5 | Biển đặt ngoài vùng ROI (góc trái) | Không cảnh báo |
| 6 | Vật màu đỏ/xanh không phải biển trong vùng ROI | Không cảnh báo |
| 7 | Lấy tay che camera | OLED `CAMERA BI CHE`, có `CSV,blocked,...,1` |
| 8 | Bấm nút Mute rồi đưa biển vào | Dòng cuối OLED chuyển `COI TAT`, có cảnh báo nhưng còi im |

Ghi kịch bản thực tế vào file CSV (class_id theo `01_dataset/classes.yaml`, `none` cho đoạn không được báo):

```csv
start_ms,end_ms,expect
3000,13000,none
15000,20000,0
21000,26000,1
```

Lưu log và tính đúng/nhầm/sót:

```bash
./05_firmware_esp32s3/pio.sh traffic_sign_alert device monitor | tee alert_demo_log.txt
```

```bash
python3 05_firmware_esp32s3/tools/alert_report.py alert_demo_log.txt --expect kich_ban.csv -o alert_report.md
```

Sót nhiều thì hạ `min_score` hoặc `confirm_frames` trong `src/alert_policy.h`. Nhầm nhiều thì tăng. Báo che camera sai thì chỉnh `dark_below`, `flat_below` trong `src/frame_quality.h` theo cột `brightness`, `sharpness` của `CSV,status`.

## 4. Firmware dự phòng

Sau khi chốt cấu hình, lưu 3 file `.bin` của bản đã chạy đạt ra ngoài Git (USB, Drive), lấy từ thư mục build ở gương:

```
~/ce340-build/05_firmware_esp32s3/traffic_sign_alert/.pio/build/<env>/bootloader.bin
~/ce340-build/05_firmware_esp32s3/traffic_sign_alert/.pio/build/<env>/partitions.bin
~/ce340-build/05_firmware_esp32s3/traffic_sign_alert/.pio/build/<env>/firmware.bin
```

Nạp lại không cần build (máy nào có `esptool` cũng được):

```bash
esptool.py --chip esp32s3 --port <cổng> --baud 460800 write_flash 0x0 bootloader.bin 0x8000 partitions.bin 0x10000 firmware.bin
```

Không nhận cổng thì giữ nút BOOT, nhấn RST rồi nạp lại.
