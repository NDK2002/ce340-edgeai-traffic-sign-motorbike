# D8 – Ổn định bản demo trên bo (đo 12/12/2026, cho buổi báo cáo 16/12)

Mọi số dưới đây là **đo trên bo** (ESP32-S3 N16R8 + OV3660, firmware `traffic_sign_alert` env `esp32s3_qvga`,
model S8 ROI 11 lớp INT8), không phải ước lượng. Bàn test: ảnh biển của bộ K5.3 (Khang) chiếu lên màn laptop
trước camera, máy tính ghi Serial cùng lúc rồi chấm tự động.

## 1. Bản demo đã chốt

| Thành phần | Giá trị |
| :--- | :--- |
| Nhánh / commit mã nguồn | `duy/week7`, commit chứa file này |
| Model | `traffic_sign_model_int8.h` = header S8 của Sơn, SHA256 `6a44f2c9…4919d` (không nằm trong Git, lấy từ gói handoff S8) |
| Firmware đã nạp và đo | `.pio/build/esp32s3_qvga/firmware.bin`, SHA256 `f54091e8b5c85ad5beb9fbae8d2e34887ede4315168203ae6fb897922057a457` (build 12/12 18:37) |
| Viewer | Giữ nguyên thiết kế của Hôn (`tools/serial_camera_viewer.py`, `CSV,view` ~1 ảnh/s, 460800 baud) |
| Danh sách mẫu demo | `demo/demo_playlist_1vong.csv` (11 mẫu: 9 biển + 2 nền), `demo/demo_playlist_3vong.csv` (lặp 3 lần) |
| Ảnh mẫu | `images/` trong gói `ce340_k5_3_demo_bench.zip` (Drive, hoặc `python 01_dataset/tools/demo_bench_set.py --export <thư_mục>`) |

## 2. Chỗ không ổn định – đo được gì

Lượt 1 chạy đủ 63 mẫu của K5.3 (`results/bench_2026-12-12/run1_63mau/score.md`):

| Hạng mục | Kết quả đo | Kết luận |
| :--- | :--- | :--- |
| Bo khởi động lại / treo | 0 lần trong ~8 phút | Phần cứng + firmware ổn định |
| Báo nhầm "camera bị che" | 0 | Ổn |
| Dự đoán dao động giữa các khung | 0.96 số khung trùng lớp đa số | Ổn định từ khung này sang khung khác |
| Độ đúng trên bo vs offline (INT8 trên máy, Khang) | dễ 20/27 vs 18/27; khó 9/24 vs 9/24; nền 8/12 vs 7/12 | Đường camera → ROI → model trên bo **không làm giảm** độ đúng; lỗi là của model |
| FPS (có viewer) | 2.4–2.8 | Thấp hơn mục tiêu 5 FPS (xem `d8_tich_hop_va_rao_can_2026-12-12.md`) |
| Độ trễ từ lúc hiện biển → `CSV,alert` | thường 1.3–2.5 s | Do cần 3 khung liên tiếp (`confirm_frames=3`) ở ~2.7 FPS |

Phân loại 42 mẫu biển (cảnh báo):

| Loại | Số mẫu | Nguyên nhân (đo) |
| :--- | ---: | :--- |
| Đúng | 20 | |
| **Bị cooldown chặn** | 9 | Lớp đúng, score ~0.9–1.0, nhưng cùng lớp đã báo 2–5.6 s trước; `cooldown_ms = 10 s` > khoảng cách 7 s giữa hai mẫu cùng lớp của bộ test. **Đúng thiết kế**, không phải lỗi. |
| Sai lớp | 5 | `toc_do_50 → toc_do_40` (E07, K02); `cam_xe_mo_to → cam_quay_dau` (K03) |
| Sót thật | 17 | Model trả `background`: `di_cham` (E09, K05), ngược sáng K01, bị che K04, K03; E02 #5–6 |

Nền: 10 im lặng, **2 báo nhầm** – N03 → `cam_re_trai` (score 0.68), N05 → `di_cham` (score 0.92).
Nâng `min_score` không xử lý được N05 nên **không đổi ngưỡng** (đổi sẽ làm mất cảnh báo đúng mà không bỏ được lỗi).

Tóm lại: những lần demo trước chạy chập chờn là do hai lỗi firmware, cả hai đã sửa và đo lại trên nhánh này:

- ảnh OV3660 bị xoay 180° (commit `39f617b`);
- console UART không thật sự lên 460800 baud nên viewer nhận rác (commit `20b8113`).

Phần còn lại là giới hạn của model: nhầm 50/40, lớp `di_cham`, ngược sáng, bị che. Những lỗi này chỉ sửa được bằng train lại, và lần này không train lại.

## 3. Kiểm chứng bản demo đã chốt

| Lượt | Nội dung | Kết quả |
| :--- | :--- | :--- |
| `run2_demo_3vong` | 11 mẫu × 3 vòng | Cảnh báo đúng **27/27**, sai 0, sót 0; nền im lặng 6/6; ổn định 0.99; 0 khởi động lại |
| `run3_video_1vong_va_man_den` | 11 mẫu có nhãn ở đáy màn hình + 6 s màn đen | Cảnh báo đúng **9/9**, nền im lặng 2/2, ổn định 1.00, trễ 1.3–1.8 s |

Lưu ý trung thực:

- 11 mẫu demo là các mẫu **đã đúng ở lượt 1**. Đây là tập trình diễn đã lọc sẵn, không phải số đo độ chính xác. Độ chính xác thật là số của lượt 1, ở mục 2.
- **Nhánh "camera bị che" chưa được kiểm chứng trên bo.** Màn đen của laptop không kích hoạt được: brightness vẫn ~118, vì camera thấy cả phòng quanh màn hình, trong khi ngưỡng là `dark_below = 25`. Trước khi quay, phải lấy tay che kín ống kính ≥ 3 s và xem có `CSV,blocked,…,1` cùng màn "CAMERA BI CHE" hay không. Nếu không có, cắt đoạn này khỏi video.
- Hai mẫu nền liền nhau dùng khung đệm xám 2–3 s. Giữ khoảng cách giữa hai lần cùng lớp > 10 s, nếu không cooldown sẽ nuốt cảnh báo thứ hai.

## 4. Cách chạy lại

```bash
# 1 lần: venv Python 3.11 có Tk 9 (Tk 8.5 của macOS cho cửa sổ trắng)
uv venv --python 3.11 ~/ce340-viewer-venv && uv pip install --python ~/ce340-viewer-venv/bin/python pillow pyserial

# Căn vị trí: bật ô sáng từng phần màn hình, suy ra vùng màn hình nằm trong ROI của bo
~/ce340-viewer-venv/bin/python tools/screen_bench.py calibrate --port <cổng> --out out/calib

# Chạy danh sách demo rồi chấm (box lấy từ calib.json, ví dụ bàn test 12/12 là 650,165,1110,625)
~/ce340-viewer-venv/bin/python tools/screen_bench.py run --port <cổng> --out out/demo \
  --samples demo/demo_playlist_3vong.csv --images <ce340_k5_3_demo_bench>/images \
  --box 650,165,1110,625 --hold 5 --gap 2 --label
python3 tools/bench_score.py out/demo -o out/demo/score.md
```

`screen_bench.py` giữ cổng Serial nên không mở viewer cùng lúc. Bàn test 12/12: bo cách màn ~15 cm, đặt chính diện, màn MacBook 1512×949 point, độ sáng màn tối đa.

## 5. Kịch bản video demo (~3 phút 30)

Quay bằng điện thoại, khung hình thấy cùng lúc màn laptop, bo + camera, OLED và LED/buzzer. Bật tiếng để nghe buzzer.

| Thời điểm | Hình | Lời thoại / chú thích |
| :--- | :--- | :--- |
| 0:00–0:20 | Toàn cảnh bàn: laptop, bo ESP32-S3, camera OV3660, OLED, LED, buzzer, nút | "Hệ thống cảnh báo biển báo cho xe máy chạy hoàn toàn trên ESP32-S3, không cần mạng." |
| 0:20–0:50 | Mở viewer của Hôn (`serial_camera_viewer.py`): ảnh camera và khung ROI góc trên-phải | Giải thích pipeline: camera QVGA → cắt ROI 160×160 → resize 128×128 → model S8 INT8 11 lớp (~284 ms/lần) → chống báo nhầm (3 khung liên tiếp, score ≥ 0.6, cooldown 10 s) → OLED/LED/buzzer. Đóng viewer để giải phóng cổng. |
| 0:50–2:20 | Chạy `screen_bench.py run … demo_playlist_1vong.csv --label`: 9 biển + 2 nền, mỗi mẫu 6 s | Mỗi biển: OLED hiện "!! <mã QCVN>" + tên biển, LED nháy, buzzer kêu (mức cao/trung bình theo loại biển), trễ ~1.5 s. Với biển tốc độ, màn chờ ghi nhớ "GIOI HAN TOC DO HIEN TAI". Hai mẫu nền (biển 80 ngoài 10 lớp, biển tam giác vàng): **không báo**. |
| 2:20–2:40 | Bấm nút trên breadboard, chiếu lại 1 biển | Buzzer tắt (thanh trạng thái OLED "COI TAT"), OLED/LED vẫn báo. Bấm lại để bật. |
| 2:40–2:55 | Lấy tay che ống kính ≥ 3 s *(chỉ giữ đoạn này nếu đã thử thành công trước khi quay, xem mục 3)* | OLED "CAMERA BI CHE", LED sáng liên tục. |
| 2:55–3:30 | Màn hình kết quả: `score.md` lượt 1 và lượt 2, bảng invoke/FPS | Nói rõ số thật: trên 63 mẫu K5.3, độ đúng trên bo bằng hoặc hơn offline; 2.7 FPS; giới hạn còn lại là model (nhầm 50/40, `di_cham`, ngược sáng/bị che) và FPS; hướng tiếp theo là α0.35/96 (126 ms, đo roi_sweep). |

Tuỳ chọn, nếu còn thời gian (~20 s): chiếu K02 (`toc_do_50` bị đọc thành 40) để cho thấy lỗi thật của model, thay vì chỉ trình diễn mẫu đúng.

Trước khi quay:

1. Nạp đúng firmware ở mục 1 và kiểm tra SHA nếu build lại.
2. Chạy calibrate lại nếu đã dịch bo hoặc màn hình.
3. Chạy `demo_playlist_1vong.csv` một lần, `bench_score.py` phải ra 9/9 đúng và 0 báo nhầm.
4. Thử che camera bằng tay.
5. Tắt thông báo trên laptop.
