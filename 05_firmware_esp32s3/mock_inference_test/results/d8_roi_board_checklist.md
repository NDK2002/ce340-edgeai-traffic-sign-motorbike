# `[D8]-2` Checklist đo ROI Classifier 11 lớp INT8 trên bo

Bo **ESP32-S3 WROOM N16R8 CAM + OV3660**, firmware `mock_inference_test` (đo) rồi `traffic_sign_alert` (demo).
Mục tiêu: **≥ 5 FPS**, **< 150 ms/khung** ở phương án B (QVGA + ROI 160), soak 30 phút 0 lỗi, có số `mA`.
Mọi lệnh chạy từ **gốc repo**. Ô `…` điền khi đo; mục nào không đo được thì ghi `chưa đo`, không điền ước lượng.

Dự đoán trước khi đo (máy tính, chưa phải số đo bo): arena ~344 KB, lớn hơn SRAM trống ~279 KB sau khi bật
camera, nên dự kiến chạy **PSRAM**, ước lượng tuyến tính ~220 ms/khung
([`d8_2026-12-08_roi_precheck.md`](d8_2026-12-08_roi_precheck.md), [`d8_2026-12-09_model_options.md`](d8_2026-12-09_model_options.md)).

## 0. Chuẩn bị model (không cần bo)

- [ ] Sao lưu header SSD035 cũ ra ngoài repo (cùng tên file với ROI):

```bash
mkdir -p ~/ce340-models && cp 04_tinyml_optimization/traffic_sign_model_int8.h ~/ce340-models/ssd035_traffic_sign_model_int8.h
```

- [ ] Tải gói **`ce340_week8_s8_roi11_int8_handoff.zip`** của Sơn trên Drive (thư mục `AI_Models_Handoff`, 2.010.619 B; có `.tflite`, `.h`, `.json`, `SHA256SUMS.txt`), giải nén ra thư mục riêng ngoài repo, chạy `tr -d '\r' < SHA256SUMS.txt | shasum -a 256 -c -` (file tạo trên Windows, xuống dòng CRLF nên `shasum -c SHA256SUMS.txt` trực tiếp sẽ báo "FAILED open or read"), rồi chép `traffic_sign_model_int8.h` vào `04_tinyml_optimization/traffic_sign_model_int8.h` (PR #23; `.h` SHA-256 `6a44f2c9…`, `.tflite` `8400f48a…`).
- [ ] Kiểm tra đúng bản (mã thoát 0 = bản `[S8]`; 1 = bản khác, script in ra là bản nào):

```bash
python3 05_firmware_esp32s3/tools/d8_roi_preflight.py
```

> Nếu chưa lấy được bản `[S8]`: header Duy tự nén (`.tflite` `3a2f7580…`) đang nằm ở `~/ce340-build/04_tinyml_optimization/`.
> Đo được, nhưng báo cáo phải ghi "bản tự nén, chưa phải `[S8]`" và **không** đổi `tflm_device_verified`.
> Lưu ý `pio.sh` chép đè thư mục gương từ repo, nên header phải nằm trong `04_tinyml_optimization/` của repo.

## 1. Phần cứng

- [ ] USB tester nối **giữa** MacBook và cổng USB của bo (ghi tên/model tester: `…`).
- [ ] Camera OV3660 cắm chắc; thẻ microSD (tuỳ chọn, firmware ghi thêm `/sdcard/bench.csv`).
- [ ] Bo đặt thoáng, nhiệt độ phòng: `… °C`. Không gắn OLED/buzzer cho lượt đo (đo riêng ở demo).
- [ ] Cổng serial thấy bo: `ls /dev/cu.usb*` → `…`

## 2. Lượt 1 — benchmark + 4 phương án (~2 phút)

Lần đầu đổi model phải build sạch. `-t upload -t monitor` mở Serial ngay sau khi nạp để không mất dòng đầu.

```bash
./05_firmware_esp32s3/pio.sh mock_inference_test run -t clean
```

```bash
./05_firmware_esp32s3/pio.sh mock_inference_test run -t upload -t monitor | tee 05_firmware_esp32s3/mock_inference_test/results/bench_$(date +%F)_roi11_run1.log
```

- [ ] Chờ dòng `===== Xong. Lọc số liệu` rồi đọc **mA lúc chờ** trên tester: `… mA`. Thoát monitor bằng `Ctrl+C`.
- [ ] Log có `CSV,model,traffic_sign_int8,128x128x3,INT8,…` (không phải `160x160x3` = còn SSD).
- [ ] Ghi chỗ arena của pipeline: dòng `CSV,arena,traffic_sign_int8,<sram|psram>,…` → `…`

## 3. Lượt 2 — soak 30 phút (~32 phút)

```bash
./05_firmware_esp32s3/pio.sh mock_inference_test run -e soak -t upload -t monitor | tee 05_firmware_esp32s3/mock_inference_test/results/bench_$(date +%F)_roi11_soak30m.log
```

- [ ] Đọc **mA lúc chạy pipeline** ở phút 5 / 15 / 25: `…` / `…` / `…` mA (lấy trung bình cho `--ma-run`).
- [ ] Ghi lại nếu bo reset, treo hoặc mất USB giữa chừng (thời điểm, dòng log cuối): `…`
- [ ] Chạm thử vỏ chip sau 30 phút (nóng bất thường?): `…`

## 4. Chấm kết quả và bảng cho báo cáo (không cần bo)

```bash
grep '^CSV,' 05_firmware_esp32s3/mock_inference_test/results/bench_*_roi11_soak30m.log > 05_firmware_esp32s3/mock_inference_test/results/bench_roi11_soak30m.csv
```

```bash
python3 05_firmware_esp32s3/tools/d8_roi_gate.py 05_firmware_esp32s3/mock_inference_test/results/bench_roi11_soak30m.csv --ma-idle <mA_chờ> --ma-run <mA_chạy> -o 05_firmware_esp32s3/mock_inference_test/results/d8_roi11_gate.md
```

```bash
python3 05_firmware_esp32s3/tools/bench_report.py 05_firmware_esp32s3/mock_inference_test/results/bench_roi11_soak30m.csv -o 05_firmware_esp32s3/mock_inference_test/results/bench_roi11_soak30m_report.md --charts 05_firmware_esp32s3/mock_inference_test/results/charts_roi11/
```

Làm tương tự với log lượt 1 để có bảng 4 phương án A/B/C/C2.

> **Đã đo 12/12/2026** - chi tiết, sweep và ghi chú soak: [`d8_2026-12-12_roi11.md`](d8_2026-12-12_roi11.md).

| Chỉ số | Mục tiêu | Đo được | Đạt? |
| :--- | :--- | :--- | :--- |
| Bản model (`d8_roi_preflight.py`) | `[S8]` chính thức | `[S8]`, header `6a44f2c9…` | Đạt |
| Tensor Arena / nằm ở | — | 359,7 KB (pipeline 396,6) / PSRAM | — |
| `Invoke()` | < 150 ms | 283,6 ms | Không |
| Pipeline B tổng / FPS | < 150 ms / ≥ 5 | 301,7 ms / 3,3 | Không |
| Soak 30 phút | ≥ 180 mốc, 0 lỗi, không reset | 1800 s, 178 mốc (mất 2 dòng Serial), 0 lỗi, 1 boot | Ổn định đạt; thiếu 2 mốc |
| PSRAM trống đầu → cuối | không giảm | 7469 → 7469 KB | Đạt |
| Nhiệt độ chip | — | 42,8 – 45,8 °C | — |
| Dòng chờ / chạy | — | chưa đo / chưa đo (không có USB tester) | — |

## 5. Nếu không đạt < 150 ms

- [ ] So 4 cấu hình (alpha 0,5/0,35 × 128/96, trọng số ngẫu nhiên, chỉ đo tốc độ/bộ nhớ; sinh header cần `tensorflow` + `tflite-micro` trong venv):

```bash
python3 05_firmware_esp32s3/tools/make_roi_sweep_models.py
```

```bash
./05_firmware_esp32s3/pio.sh mock_inference_test run -e roi_sweep -t clean
```

```bash
./05_firmware_esp32s3/pio.sh mock_inference_test run -e roi_sweep -t upload -t monitor | tee 05_firmware_esp32s3/mock_inference_test/results/bench_$(date +%F)_roi_sweep.log
```

- [ ] Báo Trung/Sơn số đo 96×96 để quyết định có xuất bản 96 thật hay giữ 128 và nêu giới hạn (`… FPS`).

## 6. Demo `traffic_sign_alert` (sau khi đo xong)

```bash
./05_firmware_esp32s3/pio.sh traffic_sign_alert run -e esp32s3_qvga -t clean
```

```bash
./05_firmware_esp32s3/pio.sh traffic_sign_alert run -e esp32s3_qvga -t upload -t monitor | tee 05_firmware_esp32s3/traffic_sign_alert/alert_$(date +%F)_roi11.log
```

Kịch bản bàn test: [`../../traffic_sign_alert/demo_runbook.md`](../../traffic_sign_alert/demo_runbook.md). Chấm log cảnh báo bằng `tools/alert_report.py`.

## 7. Sau khi đo — commit vào `duy/week7`

- [ ] Commit log/CSV/`d8_roi11_gate.md`/report/charts trong `results/`, kèm ghi chú `d8_<ngày>_roi11.md` (bo, tester, nguồn, model SHA từ bước 0).
- [ ] Chỉ khi là bản `[S8]` và lượt 1 nạp + `Invoke()` không lỗi: đổi `tflm_device_verified` thành `true` trong `04_tinyml_optimization/roi_classifier_model_int8.json`.
- [ ] Gửi Hôn số liệu cho bảng truy vết (`06_reports_slides/bang_truy_vet_so_lieu.md`), đúng hạn bàn giao "Log tích hợp/đo bo" trong Kế hoạch Tuần 8.
- [ ] Trả lại header SSD035 nếu cần đo bù `mA` cho `[D6]`: `cp ~/ce340-models/ssd035_traffic_sign_model_int8.h 04_tinyml_optimization/traffic_sign_model_int8.h` rồi build sạch.
