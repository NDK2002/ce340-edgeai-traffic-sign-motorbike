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

Video test do trưởng nhóm chọn: [Saigon on a Rainy Morning: From the Western Gateway to Pham Van Dong Boulevard | 4K POV](https://www.youtube.com/watch?v=qXJoRxYHg5Q). Clip được mô tả là chạy xe máy buổi sáng, có mưa nhẹ; xem và ghi lại timestamp cùng lớp biển thực sự nhìn thấy trước khi tạo ground truth, không giả định clip có đủ 10 lớp.

Phát clip trên màn hình trước camera, cố định bo và căn màn hình để biển đi qua ROI góc trên-phải. Mở logger Serial và ghi lại `t_ms` (cột thứ 3 của `CSV,status`) khi biển xuất hiện / rời vùng nhận diện; mỗi biển nên ở trong ROI khoảng 5 giây. Giữ nguyên clip, tốc độ phát, vị trí màn hình và cấu hình thiết bị giữa các lần so sánh.

| Bước | Thao tác | Kỳ vọng |
| :---: | :--- | :--- |
| 1 | Chọn một đoạn đường không thấy biển thuộc lớp mục tiêu | Không cảnh báo |
| 2 | Với từng biển mục tiêu thực sự xuất hiện, ghi timestamp và class ID; chỉ tính đoạn biển nằm trong ROI | Đối chiếu `CSV,alert` với lớp và timestamp đã ghi |
| 3 | Biển ở ngoài góc trên-phải hoặc quá nhỏ / mờ để đọc | Ghi riêng là ngoài ROI / không đủ chất lượng; không chấm như lỗi phân lớp |
| 4 | Không thấy biển mục tiêu trong đoạn đã đánh dấu âm | Không cảnh báo |
| 5 | Nếu clip có cùng biển ở nhiều đoạn, ghi từng khoảng xuất hiện riêng | Không báo lặp liên tục trong cùng một lần xuất hiện |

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
