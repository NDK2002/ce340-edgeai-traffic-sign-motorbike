# AI_TinyML - Xử lý dữ liệu, Huấn luyện và Tối ưu TinyML

Thư mục chứa mã nguồn Python, file cấu hình, unit tests và các mô hình đã lượng tử hóa cho bài toán nhận diện 10 lớp biển báo giao thông Việt Nam (kèm lớp nền `10_background`).

## Cấu trúc thư mục

| Thành phần | Mô tả |
| :--- | :--- |
| [`01_dataset/`](./01_dataset/README.md) | Chuẩn hóa nhãn (`remap_and_split.py`), cắt bộ ROI Crop 11 lớp (`build_roi_classifier_dataset.py`), các script kiểm tra rò rỉ cảnh và phân tích chuỗi (`tools/`), dữ liệu mẫu (`mock_assets/`), cấu hình YAML và `tests/`. |
| [`02_augmentation/`](./02_augmentation/README.md) | Script Albumentations mô phỏng 4 điều kiện thời tiết (`rain`, `motion_blur`, `occlusion`, `night`) trong `augment_weather.py`, ảnh mẫu (`preview_samples/`) và `tests/`. |
| [`03_models_benchmark/`](./03_models_benchmark/README.md) | Code huấn luyện và đánh giá trong `detection/` (YOLOv8n, YOLOv5u nano, MobileNetV2-SSD), `roi/` (ROI Classifier 11 lớp, hiệu chuẩn độ tự tin, đánh giá tập sạch và tập ngoài `jbfbz`), bảng kết quả (`comparison/`, `confusion_matrices/`, `roi_classifier/`, `roi_experiments/`, `week6_detection/`) và `tests/`. |
| [`04_tinyml_optimization/`](./04_tinyml_optimization/README.md) | Lượng tử hóa Full INT8 (`quantize_real_model.py`, `quantize_int8_mock.py`), khảo sát Structured Pruning và Pareto (`prune_and_tradeoff.py`), mô hình ROI Classifier 11 lớp INT8 (`traffic_sign_model_int8.tflite`, `traffic_sign_model_int8.h`, `roi_classifier_model_int8.json`), mô hình mock (`mock_model_int8.h`) và `tests/`. |
| [`requirements.txt`](./requirements.txt) | Danh sách thư viện Python dùng chung (Python 3.10+). |

## Cài đặt và chạy kiểm thử

```powershell
pip install -r requirements.txt
python -m pytest 01_dataset/tests 02_augmentation/tests 03_models_benchmark/tests 04_tinyml_optimization/tests -q
```
