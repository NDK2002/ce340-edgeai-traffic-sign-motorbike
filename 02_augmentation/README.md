# 02_augmentation - Tăng cường dữ liệu thời tiết phức tạp

- Phụ trách chính: Nguyễn Duy Khang (`[K2]`)
- Các file chính:
  - `augment_weather.py`: 4 kịch bản `Albumentations 2.x` với `BboxParams(format='yolo', label_fields=['class_labels'], min_visibility=0.4)`
  - `preview_samples/`: 20 ảnh vẽ bounding box kiểm chứng và `_grid_overview.jpg` (cột: gốc | mưa | mờ | che | đêm) theo danh mục **10 lớp** hiện hành (lưu ý ảnh nền `mock_01..05.jpg` vẫn là hình khối giả lập Tuần 4 nên ký hiệu số/hình trên ảnh gốc giữ nguyên theo `01_dataset/mock_assets/README.md`)
  - `preview_samples/old/`: bản lưu lịch sử 21 ảnh preview theo danh mục **12 lớp cũ** (PR #5, `19/11/2026`; không bị ghi đè khi chạy lại `--preview` vì script chỉ xóa `*.jpg` ở cấp gốc `preview_samples/`)
  - `tests/test_augment_weather.py`

## Các kịch bản thời tiết

| Kịch bản | Transform | Mô phỏng |
| :--- | :--- | :--- |
| `rain` | `RandomRain` (drizzle/heavy, vệt dài ~4% cạnh ảnh) + `Spatter(mode='rain')` | Mưa rơi và giọt nước đọng ống kính |
| `motion_blur` | `MotionBlur`, kernel 2 - 4.5% cạnh ngắn ảnh | Rung/mờ khi xe chạy 30 - 50 km/h |
| `occlusion` | `ConstrainedCoarseDropout` (1 mảng che màu ngẫu nhiên bên trong mỗi bbox, mỗi chiều 30 - 60% bbox) | Bị che khuất < 40% (cành cây, xe khác, cột điện) |
| `night` | `RandomBrightnessContrast` (tối) + `RandomGamma` + `GaussNoise` | Thiếu sáng ban đêm, nhiễu cảm biến |

Cả 4 kịch bản đều biến đổi ở mức pixel (không dịch/xoay/crop) nên tọa độ bbox không đổi. Mỗi ảnh đầu ra được tự kiểm tra: không mất nhãn, bbox không lệch quá `1.5px`, tỉ lệ che từng biển đo trên mask `< 40%`; mẫu không đạt được sinh lại (tối đa `--max-attempts`), nếu vẫn lỗi thì ghi vào `augment_summary.json` và trả mã lỗi `1`.

## Cách chạy (từ thư mục gốc repo)

```powershell
pip install -r requirements.txt

# Chạy thử trên 5 ảnh mock và sinh 20 ảnh preview
python 02_augmentation/augment_weather.py --preview 20

# Dataset thật: chạy sau remap_and_split.py, chạy riêng cho từng split để tránh rò rỉ
python 02_augmentation/augment_weather.py `
  --images <dataset>/images/train --labels <dataset>/labels/train `
  --out <dataset_aug>/train --copies 1 --preview 0

# Kiểm thử
python -m pytest 02_augmentation/tests -q
```

- Đầu ra: `<out>/images/*.jpg`, `<out>/labels/*.txt` (tên `<ảnh gốc>__<kịch bản><n>`), `<out>/augment_summary.json`.
- `02_augmentation/outputs/` đã được chặn trong `.gitignore`, ảnh tăng cường lưu trên Google Drive.
- Tập thử thách thời tiết dùng cho benchmark: chạy script trên split `test` ra thư mục riêng, không trộn vào `train`.
