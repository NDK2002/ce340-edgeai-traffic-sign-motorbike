# Rà dữ liệu ROI trước khi tối ưu tiếp (06/12)

## Đã kiểm tra

- 6.004/6.004 ảnh đọc được; không phát hiện metadata lệch ID/tên lớp/split.
- Không có cùng ảnh nguồn hoặc cùng SHA256 xuất hiện chéo các split.
- Điều này không chứng minh mọi nhãn ảnh đều đúng hoặc mọi nhóm video đều độc lập. Không tự đổi nhãn theo dự đoán model.
- Đã tạo contact sheet cho các lớp yếu để rà bằng mắt. Các ảnh được chọn ngẫu nhiên có seed cố định 42, không chỉ chọn ảnh dễ.

## Khác biệt bối cảnh quan sát được

Số crop có hơn 20% vùng viền là màu xanh theo HSV (vùng viền ngoài 10% ảnh):

| Lớp | Train | Val | Test |
|---|---:|---:|---:|
| `toc_do_40` | 1/241 | 36/67 | 0/34 |
| `toc_do_50` | 236/287 | 28/85 | 0/43 |
| `toc_do_60` | 376/588 | 20/171 | 4/83 |
| `vong_xuyen` | 0/56 | 4/18 | 12/13 |

Đây là thống kê màu và bằng chứng về khác biệt bối cảnh, **không phải bằng chứng mọi crop xanh đều sai**. Xem [contact sheet tốc độ 50](class_08_review.jpg), [tốc độ 40](class_07_review.jpg), [vòng xuyến](class_06_review.jpg). Một số ảnh mờ và có che khuất; chỉ số Laplacian trong CSV là gợi ý rà ảnh, không dùng làm ngưỡng tự loại ảnh.

## Thử nghiệm đã chuẩn bị

`augment_roi_backgrounds.py` chỉ lấy biển và crop nền `scene` từ **train**, tạo thêm 2.764 ảnh ghép. Mỗi crop nguồn được dùng tối đa hai lần; giới hạn thêm 300 ảnh/lớp để không tiếp tục tăng quá nhiều các lớp vốn đông. Không lật ảnh biển hướng trái/phải. Có xoay nhẹ, thay nền, gamma và mờ nhẹ. Bản gốc của train vẫn được giữ.

- Train: 4.166 ảnh gốc + 2.764 ảnh tăng cường = **6.930 ảnh**.
- Val: 1.238 ảnh; test: 600 ảnh, giữ nguyên nội dung từng byte và nhãn.
- Dùng contour viền màu khi đủ điều kiện để giữ cả phần bên trong chứa chữ/ký hiệu; nếu không chắc thì giữ nguyên vùng bbox chữ nhật.
- Metadata có `parent_file`, `background_source`, `augmentation`; bbox của ảnh ghép được cập nhật sang tọa độ mới.
- Ảnh ghép là tăng cường từ dữ liệu đã có, **không phải 2.764 quan sát độc lập hoặc ảnh camera mới**.
- Người dùng xác nhận chưa có ảnh OV3660 thật để bổ sung. Không thể suy ra chất lượng trên camera từ kết quả ảnh crop.

Thử hai hướng cùng kiến trúc MobileNetV2 α=0,50, 128×128: tiếp tục fine-tune checkpoint tốt nhất với loss cân bằng nhẹ và khởi tạo lại từ ImageNet trên tập tăng cường. Cả hai chọn checkpoint theo Macro-F1 validation. Bộ test là benchmark đã được quan sát ở các lần trước, không gọi là holdout mới.

## Dữ liệu vẫn cần bổ sung

- `huong_di_thang`: không có ảnh, chưa thể học lớp này.
- `giao_nhau_den_tin_hieu`: 18 ảnh train, không có val/test; không thể kết luận chất lượng độc lập.
- Cần ảnh thật đa dạng biển, nền, góc nhìn, ánh sáng và khoảng cách, đặc biệt các lớp còn bị nhầm. Chia theo cảnh/video trước khi đưa vào train/val/test; không lấy ảnh test hiện tại bổ sung vào train.

Ảnh/nhãn gốc không bị sửa. Rà nhãn theo ảnh rõ và kiến thức biển báo, thống nhất với người quản lý dữ liệu nếu có nhãn nghi sai; không sửa nhãn để khớp model hoặc tăng điểm.
