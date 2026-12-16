# 02 Mã nguồn - Đồ án CE340 Nhóm 007

Đề tài: **Hệ thống nhận diện biển báo giao thông đường bộ Việt Nam cho xe máy trong điều kiện thời tiết phức tạp dựa trên Edge AI & TinyML**.

- Kho mã nguồn GitHub: https://github.com/mrkiss-it/ce340-edgeai-traffic-sign-motorbike
- Bộ dữ liệu ảnh và trọng số: xem [`../01 Dữ liệu/LINK_TAI_DU_LIEU.txt`](../01%20D%E1%BB%AF%20li%E1%BB%87u/LINK_TAI_DU_LIEU.txt)

## Cấu trúc thư mục

| Thư mục | Nội dung |
| :--- | :--- |
| [`AI_TinyML/`](./AI_TinyML/README.md) | Code xử lý dữ liệu (`01_dataset/`), tăng cường thời tiết (`02_augmentation/`), huấn luyện và đánh giá mô hình (`03_models_benchmark/`), tối ưu hóa TinyML Pruning và lượng tử hóa INT8 (`04_tinyml_optimization/`), file mô hình ROI Classifier 11 lớp INT8 (`traffic_sign_model_int8.tflite` / `.h`) và `requirements.txt`. |
| [`Firmware_ESP32S3/`](./Firmware_ESP32S3/README.md) | Firmware ESP32-S3-CAM N16R8 (`traffic_sign_alert/`, `mock_inference_test/`, `peripherals_test/`), công cụ kiểm thử và phân tích log (`tools/`), sơ đồ đấu dây phần cứng (`images/`, `bom_and_hardware_specs.md`) và file bin Wokwi (`release_artifacts/`). |

## Kiểm thử nhanh

```powershell
python -m pytest AI_TinyML/01_dataset/tests AI_TinyML/02_augmentation/tests AI_TinyML/03_models_benchmark/tests AI_TinyML/04_tinyml_optimization/tests Firmware_ESP32S3/tools/tests Firmware_ESP32S3/traffic_sign_alert/host_tests -q
python Firmware_ESP32S3/tools/d8_roi_preflight.py
```
