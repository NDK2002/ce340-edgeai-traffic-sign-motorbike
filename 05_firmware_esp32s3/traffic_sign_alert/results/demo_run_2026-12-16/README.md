# Chạy bo trước màn laptop, clip PVD đã căn khung (16–17/12)

Bo: ESP32-S3 N16R8 + OV3660, firmware `esp32s3_qvga` (S8, ROI cố định góc trên phải 160 px → 128), log `CSV,pred` bật.
Video: 13 biển phía phải từ clip YouTube qXJoRxYHg5Q (GT kiểm bằng mắt), dựng bằng `tools/compile_framed.py`: mỗi đoạn cắt phóng để biển rơi vào giữa ROI, cỡ ~60% ô.
HUD: `tools/demo_hud.py --canvas 1512x945 --hud-width 420 --fullscreen`, cửa sổ thường (macOS bỏ qua fullscreen khi chạy nền), chấm GT cửa sổ [-2, +3] s.

## Căn khung

- `aim_z7f_calib.png`: ảnh camera (DUMP) khi HUD đứng ở khung 1299 của demo_right, zoom 7 tâm (0.647, 0.077) — biển 50 giữa ROI.
- `aim_framed_43.8.png`: ảnh camera ở giây 43.8 của clip đã căn — biển 50 giữa ROI, ~55% ô.
- `framing.csv`: zoom và tâm cắt từng đoạn.

## Kết quả

| Lượt | Clip | FPS | ms/khung | Đúng | Sai lớp | Sót | Báo nhầm |
|---|---|---|---|---|---|---|---|
| `realtime_hud_235343` | phát thường 151.6 s | 3.24 | 295.4 | 0 | 0 | 13 | 1 |
| `freeze_hud_235808` | dừng hình 3 s tại khung biển to nhất | 3.49 | 287.7 | 3 | 1 | 9 | 2 |

- Phát thường: biển chỉ nằm trong ROI dưới 1 s (xe chạy, biển lướt ra mép khung) → 2–3 lần suy luận, không đủ 2 khung xác nhận ≥ 0.6. Toàn bộ dự đoán quanh mốc GT là nền.
- Dừng hình: đúng W.245, P.102, 50 (2:16.9). Sai lớp: biển 60 đọc thành 50. Báo nhầm: 40 (biển 50 đọc nhầm, lỗi đã biết của S8) và P.102.
- Lỗi đọc 50 → 40 lặp ở 51.8 s và 80.6 s (pred lớp 6 điểm cao), khớp lỗi đã thấy trên tập clean-63.

## Lỗi đã sửa trong lượt này

- `demo_hud.py`: zoom 1 vẫn cắt quanh `--center` mặc định (0.70, 0.35) sau khi thêm viền đen → khung bị dời trái/xuống, lượt chấm đầu 0/13 không hợp lệ. Sửa: zoom ≤ 1 trả nguyên khung (test `test_crop_zoom_1_ignores_center`).
- `demo_hud.py`: tự ghi `summary.md/json` khi hết video, không cần bấm q.
- Nhiều HUD mở cùng lúc cùng đọc một cổng serial và chồng cửa sổ → trước mỗi lượt phải tắt hết HUD cũ.
