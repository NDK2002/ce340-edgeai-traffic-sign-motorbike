# Truy vết nhãn gốc lớp 4 `cam_xe_mo_to`

> Sinh tự động bởi `01_dataset/tools/audit_class_provenance.py`. `nhóm` = nhóm chống rò rỉ của `remap_and_split.py` (sau `scene_merge`), không phải số biển vật lý độc lập.

## 1. Theo nguồn và nhãn gốc

Mỗi ô: `bbox / ảnh / nhóm`; cột ROI là số crop có trong `ce340_roi_cls` (biển cạnh < 12 px bị bỏ).

| Nguồn | Nhãn gốc | Train | Val | Test | Tổng bbox | Crop ROI (train/val/test) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| `roboflow_vn` | `P.104` | 13 / 13 / 1 | 14 / 14 / 1 | 12 / 12 / 1 | 39 | 12/14/10 |
| `vn_dashcam` | `P.104` | 13 / 13 / 2 | 22 / 22 / 1 | 10 / 10 / 1 | 45 | 13/22/10 |
| `vn_dashcam` | `P.111` | 360 / 360 / 36 | 73 / 73 / 10 | 32 / 32 / 6 | 465 | 360/73/32 |

## 2. Gộp theo nhãn gốc (mọi nguồn)

| Nhãn gốc | Train | Val | Test | Tổng bbox |
| :--- | ---: | ---: | ---: | ---: |
| `P.104` | 26 / 26 / 3 | 36 / 36 / 2 | 22 / 22 / 2 | 84 |
| `P.111` | 360 / 360 / 36 | 73 / 73 / 10 | 32 / 32 / 6 | 465 |

## 3. Đối chiếu processed/ và manifest ROI

* Khớp toàn bộ: mọi bbox trùng nhãn trong `processed/labels`, không có crop thừa/thiếu ngoài các biển bị bỏ vì quá nhỏ.
