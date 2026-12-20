# Kiểm tra esp-nn 1.6.0 trên `traffic_sign_alert` – 18/12/2026

Lý do: `mock_inference_test` ngày 18/12 cho INT8 `Invoke` 283,7 ms với esp-nn 1.5.0 (bản khoá trong repo) và 161,4 ms với esp-nn 1.6.0 (`../../../mock_inference_test/results/fp32_vs_int8_2026-12-18/README.md`). Trước khi đề xuất dùng, kiểm 4 điểm trên firmware demo.

- Bo: ESP32-S3 N16R8 + OV3660. Model S8 INT8 (`.tflite` 1.038.768 B). Firmware nhánh `duy/week9-demo`, env `esp32s3_qvga` (QVGA, ROI 160 góc trên-phải → 128).
- Hai bản chỉ khác thư viện:
  - `nn150`: esp-nn 1.5.0, esp-tflite-micro 1.4.3, esp32-camera 2.1.9 (`dependencies.lock` của repo).
  - `nn160`: esp-nn 1.6.0, esp-tflite-micro 1.4.4, esp32-camera 2.2.0 (`dependencies_nn160.lock`).
- SHA firmware: `firmware_sha256.txt`.

## 1. Đầu ra có giữ nguyên không (`nn150/`, `nn160/`)

Env `esp32s3_qvga_dumpin` in tensor đầu vào thật (`DUMPIN`) và đầu ra int8 thô của chính khung đó (`DUMPOUT`). Đứng hình HUD ở 13 mốc biển của clip PVD (`collect_dumpin.py`), so với TFLite kernel tham chiếu trên máy tính bằng `tools/dumpout_exact.py`.

| Bản | Khung | Khớp từng giá trị đầu ra | Cùng top-1 | Lệch tối đa |
| :--- | ---: | ---: | ---: | ---: |
| nn150 | 13 | 13/13 | 13/13 | 0 |
| nn160 | 13 | 13/13 | 13/13 | 0 |

Cùng đầu vào cho cùng đầu ra bit-by-bit, nên độ chính xác của model không đổi. Không cần chạy lại 63 mẫu để kiểm độ chính xác.

## 2. Tốc độ trên firmware demo, 3. Chạy liên tục

`soak_alert.py`, camera nhìn màn hình laptop, bỏ 5 dòng `CSV,status` đầu.

| | nn150 (150 s) | nn160 (900 s) |
| :--- | ---: | ---: |
| FPS trung bình (min–max) | 3,21 (3,2–3,3) | 5,59 (5,5–5,6) |
| ms/khung trung bình (max), `CSV,pred` | 295,4 (297,5) | 172,2 (174,1) |
| Số khung | 485 | 5.000 |
| Reset / panic / task_wdt / stack overflow | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |

- Nhanh hơn 1,72 lần (−41,7% ms/khung). Task `infer` stack 16 KB đủ cho yêu cầu thêm ~1 KB của 1.6.0.
- Ở ≥ 4 FPS firmware tự dùng xác nhận 3 khung (dưới 4 FPS là 2 khung): độ trễ cảnh báo ~3 × 172 ≈ 0,52 s, so với ~2 × 295 ≈ 0,59 s của nn150.

## 4. Clip PVD phát thường (`pvd_realtime/`)

`pvd_realtime_ab.sh`: clip đã căn khung `demo_pvd_framed.mp4`, 13 biển GT, cửa sổ [−2, +3] s.

| | FPS | ms/khung | Đúng / sai lớp / sót / báo nhầm |
| :--- | ---: | ---: | :--- |
| nn160 | 5,64 | 171,6 | 0 / 0 / 13 / 0 |
| nn150 | 3,26 | 295,4 | 0 / 0 / 13 / 0 |

- Cả 2 bản: toàn bộ dự đoán là nền (nn160: 765/765 khung). Tăng FPS không cứu được clip phát thường.
- Clip phóng 4–10 lần để biển to trong ROI, nên chuyển động của biển cũng nhanh lên chừng ấy lần. Biển lướt qua ROI trong một hai khung và bị nhoè. Khi dừng hình, cùng biển đó được nhận (mục 1).

## Kết luận

- esp-nn 1.6.0: đầu ra giữ nguyên từng bit, firmware demo nhanh 1,72 lần (3,2 → 5,6 FPS, đạt chỉ tiêu ≥ 5 FPS), 15 phút không lỗi. Chưa đạt < 150 ms.
- Dùng cho bản nộp cần nhóm quyết: đổi `dependencies.lock`, các số 283,6 / 301,7 ms trong quyển giữ làm "trước", thêm dòng "sau cập nhật ESP-NN". Nếu dùng cho demo phải chạy lại playlist và 63 mẫu vì nhịp cảnh báo đổi (3 khung thay vì 2).
