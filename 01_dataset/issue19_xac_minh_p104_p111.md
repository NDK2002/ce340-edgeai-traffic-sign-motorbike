# Issue #19 — Xác minh nhãn P.104 / P.111 trong lớp 4 `cam_xe_mo_to`

- **Người thực hiện:** Nguyễn Duy Khang (`26410055`) — `[K5]-1`
- **Ngày:** 09/12/2026
- **Dữ liệu đối chiếu:** Dataset v3 (`processed/`, 3.275 ảnh / 4.177 biển) và ROI Crop v2 (`roi_cls/manifest.csv`, 5.977 crop), sinh từ `sources.yaml` hiện tại trên `main` (`fb6b235`).
- **Bằng chứng:** [`audit/class4/bbox_provenance.csv`](./audit/class4/bbox_provenance.csv) (549 dòng, mỗi bbox lớp 4 một dòng), [`audit/class4/summary.md`](./audit/class4/summary.md). Bảng ảnh crop để rà bằng mắt sinh bằng `--sheets` (ảnh dataset, không commit).
- **Tái lập:**

```powershell
python 01_dataset/tools/audit_class_provenance.py --class-id 4 --out 01_dataset/audit/class4 --sheets <thư mục ngoài repo>
python -m pytest 01_dataset/tests -q   # 40 passed
```

Issue này không đổi số lớp, không sửa nhãn, không chia lại dữ liệu, không train lại.

## Tóm tắt

1. **Số lượng khớp tài liệu:** lớp 4 có **549 bbox = 84 `P.104` + 465 `P.111`**, khớp đúng 100% với nhãn trong `processed/labels`. Có 546 crop ROI; 3 bbox `P.104` bị bỏ vì chỉ rộng 5 px.
2. **Nhãn `P.104` đúng mẫu.** Biển tròn viền đỏ, một ký hiệu xe mô tô **có người lái**, gạch chéo. Có 3 bbox rộng 5 px không nhận ra được bằng mắt.
3. **Nhãn `P.111` của `vn_dashcam` không phải P.111a.** Cả 465 bbox đều là **biển ghép 2 ký hiệu**: xe hai bánh và xe ba bánh có động cơ (kiểu xe lam), gạch chéo. Biển có biển phụ "CẤM" / "CẤM XE 2 VÀ 3 BÁNH". Tên lớp trong nguồn là "Cấm xe hai và ba bánh". Dữ liệu **không có** biển P.111a đơn (chỉ hình xe gắn máy).
4. **Không thể đánh giá riêng P.104 một cách đáng tin cậy.**
   - 84 bbox P.104 chỉ đến từ **7 nhóm cảnh**.
   - Toàn bộ 45 bbox P.104 của `vn_dashcam` là **cùng một biển ở cùng một ngã tư**, nhưng bị chia vào cả train, val và test.
   - Phần P.104 thật sự độc lập với train chỉ còn **1 biển ở val (14 crop) và 1 biển ở test (10 crop)**.
5. **Phát hiện ngoài phạm vi issue: Dataset v3 bị rò rỉ cảnh ở `vn_dashcam`.**
   - Ít nhất 90/109 bbox lớp 4 ở val và 20/54 ở test là cùng cảnh với ảnh train (đã kiểm tra bằng mắt). Ngoài ra 22 bbox test khác có khả năng cao cũng vậy.
   - Lỗi này có thể ảnh hưởng mọi lớp lấy từ `vn_dashcam`, nên chỉ số val/test hiện tại (ROI, YOLO) có thể bị lạc quan.
   - Đề xuất tách thành issue riêng (mục 6).

## 1. Đối chiếu quy chuẩn

Quy chuẩn hiện hành là **QCVN 41:2024/BGTVT** (thay QCVN 41:2019/BGTVT). Có bản dự thảo QCVN 41:2026 nhưng chưa ban hành nên không dùng.

| Mã | Tên theo Điều 22 QCVN 41:2024 | Đặc điểm nhận dạng | Có trong dữ liệu? |
| :--- | :--- | :--- | :--- |
| P.104 | Cấm xe máy (mô tô) | 1 ký hiệu xe mô tô **có người lái** | Có: 84 bbox (`roboflow_vn` 39, `vn_dashcam` 45) |
| P.111a | Cấm xe gắn máy | 1 ký hiệu xe, **không có người lái** | **Không** có biển đơn nào |
| P.111b / P.111c | Cấm xe ba bánh loại có động cơ (xe lam, xích lô máy) | 1 ký hiệu xe ba bánh có động cơ | Chỉ xuất hiện như một nửa của biển ghép bên dưới |
| P.111d | Cấm xe ba bánh loại không có động cơ (xích lô) | — | Không |
| *(nhãn nguồn `P.111`)* | "Cấm xe hai và ba bánh" (`vn_dashcam/classes_vie.txt`) | **Ghép** xe hai bánh + xe ba bánh có động cơ trên cùng một biển, kèm biển phụ "CẤM XE 2 VÀ 3 BÁNH" | 465 bbox, 100% thuộc `vn_dashcam` |

Nguồn: [Điều 22 QCVN 41:2024/BGTVT](https://hethongphapluat.com/quy-chuan-ky-thuat-quoc-gia-qcvn-41-2024-bgtvt-ve-bao-hieu-duong-bo/dieu-22) (danh mục biển cấm); [LuatVietnam — phân biệt biển cấm xe gắn máy và cấm xe máy](https://luatvietnam.vn/giao-thong/bien-bao-cam-xe-gan-may-863-91387-article.html) (tiêu chí có/không có người lái).

**Chưa xác minh được:**
- Chưa đối chiếu trực tiếp hình mẫu ở Phụ lục của QCVN 41:2024. Tiêu chí "có/không có người lái" lấy từ nguồn thứ cấp.
- Chưa tìm thấy mã riêng trong QCVN cho biển ghép "xe 2 và 3 bánh". `vn_dashcam` gán mã cha `P.111`, có thể là cách nguồn gọi chung.
- Ở biển ghép, ký hiệu xe hai bánh có ảnh thấy rõ người lái (kiểu P.104), có ảnh không rõ (kiểu P.111a) do độ phân giải thấp. Vì vậy **không thể khẳng định** biển ghép gồm P.104 + P.111b/c hay P.111a + P.111b/c.

## 2. Kiểm tra nhãn, ảnh và bbox

Đã rà bằng mắt **toàn bộ 549 crop** (bảng ảnh 10 cột, margin 40%) và phóng to các mẫu rõ nhất hoặc đáng ngờ.

| Nhãn gốc | Kết quả rà | Ghi chú |
| :--- | :--- | :--- |
| `roboflow_vn` `P.104` (39) | 36 đúng mẫu P.104. 3 không nhận ra được | 3 bbox rộng 5 px: `roboflow_vn__IMG_4008-MOV_out0002_png.rf.9338d1ec81648afee37743da3c0e67fb#1` (train), `roboflow_vn__IMG_4010-MOV_out0032_png.rf.762cd65f7d26c5c824fcac3c24d6cad8#0` và `roboflow_vn__IMG_4010-MOV_out0034_png.rf.c2162106c8a1e3fab8996e812fa3515f#0` (**test**). Đã bị loại khỏi ROI Crop (< 12 px) nhưng **vẫn còn trong nhãn YOLO** của Dataset v3 |
| `vn_dashcam` `P.104` (45) | 45 đúng mẫu P.104 | Cùng 1 biển, có biển phụ "KHU CÔNG NGHỆ CAO", gần ngã tư có pano quảng cáo và cột điện cao thế (mục 3) |
| `vn_dashcam` `P.111` (465) | 465 là biển ghép xe hai bánh + xe ba bánh | Có 2 kiểu bố trí đối xứng: xe máy trên/xe ba bánh dưới và ngược lại. 163/465 bbox rộng < 30 px (trung vị 38 px) nên mờ, nhưng vẫn thấy đủ 2 ký hiệu. Không phát hiện bbox gán nhầm sang biển khác |

**Không phát hiện nhãn sai về loại biển.** Ánh xạ `P.104` và `P.111` vào lớp 4 đúng như `sources.yaml`. Vấn đề nằm ở cách ghi tên trong tài liệu (mục 5) và ở 3 bbox không xác minh được.

## 3. Số lượng theo nguồn và split

Mỗi ô ghi `bbox / ảnh / nhóm cảnh`. "Nhóm cảnh" là nhóm chống rò rỉ do `remap_and_split.py` tạo, **không phải** số biển vật lý.

| Nguồn | Nhãn gốc | Train | Val | Test | Tổng bbox | Crop ROI (train/val/test) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| `roboflow_vn` | `P.104` | 13 / 13 / 1 | 14 / 14 / 1 | 12 / 12 / 1 | 39 | 12 / 14 / 10 |
| `vn_dashcam` | `P.104` | 13 / 13 / 2 | 22 / 22 / 1 | 10 / 10 / 1 | 45 | 13 / 22 / 10 |
| `vn_dashcam` | `P.111` | 360 / 360 / 36 | 73 / 73 / 10 | 32 / 32 / 6 | 465 | 360 / 73 / 32 |
| **Lớp 4** | | **386** | **109** | **54** | **549** | **385 / 109 / 52** |

Số biển vật lý đã xác định bằng mắt cho P.104:

| Split | Nhóm (nguồn/nhóm) | Bbox | Biển vật lý |
| :--- | :--- | ---: | :--- |
| train | `roboflow_vn/IMG_4008` (gồm clip IMG_4008, IMG_4009) | 13 | Biển A: dưới cầu metro, cạnh công trường |
| train | `vn_dashcam/1514`, `vn_dashcam/1622` | 3 + 10 | **Biển B**: ngã tư có pano "ĐÃ UỐNG RƯỢU BIA KHÔNG LÁI XE" |
| val | `roboflow_vn/IMG_4014` | 14 | Biển C: trên trụ cầu metro (khác vị trí A) |
| val | `vn_dashcam/1681` | 22 | **Biển B** (trùng train) |
| test | `roboflow_vn/IMG_4010` | 12 | Biển D: dọc tuyến metro, cạnh khách sạn (không thấy trùng A/C) |
| test | `vn_dashcam/1537` | 10 | **Biển B** (trùng train; ảnh 1537 và 1622 gần như giống hệt, độ giống 0,996) |

Như vậy 84 bbox P.104 tương ứng với **tối đa 4 biển vật lý**. A và D cùng nằm dọc tuyến metro, chưa loại trừ hẳn khả năng là cùng một biển. Biển B có mặt ở cả 3 split.

## 4. Metadata và cách truy vết

| Tập | Giữ nhãn gốc? | Giữ định danh? | Cách truy vết |
| :--- | :--- | :--- | :--- |
| Dataset v3 (`processed/`) | **Không**, chỉ có `class_id` 0..9 | Có: tên ảnh `<nguồn>__<stem gốc>`, thứ tự dòng = thứ tự bbox | Chạy lại `collect()` với cùng `sources.yaml` + `overrides/` trên `raw/` |
| ROI Crop v2 (`manifest.csv`) | **Không** | Có: `source_image` = tên ảnh trong `processed/` và bbox theo pixel | Nối với Dataset v3 theo `source_image` và IoU bbox |

Cách bổ sung đã làm trong nhánh này, không đổi dữ liệu và không gây rò rỉ:
- `remap_and_split.py` giữ thêm `Box.source_class` trong bộ nhớ. File xuất không đổi, đã kiểm tra lại toàn bộ 549 bbox.
- `tools/audit_class_provenance.py` sinh `bbox_provenance.csv` với khóa `bbox_id = <tên ảnh processed>#<chỉ số bbox>`. File gồm nguồn, đường dẫn ảnh gốc, nhãn gốc, nhóm cảnh, kích thước bbox và tên crop ROI.
- Công cụ chạy cho lớp bất kỳ (`--class-id`). Nếu `processed/` lệch với cấu hình hiện tại thì công cụ báo lỗi (exit 1), không tự sửa.

Lọc danh sách crop P.104 cho `[T9]`:

```python
import csv
rows = [r for r in csv.DictReader(open("01_dataset/audit/class4/bbox_provenance.csv", encoding="utf-8"))
        if r["source_label"] == "P.104" and r["roi_crop"]]
# r["roi_crop"] = đường dẫn tương đối trong roi_cls/, ví dụ "val/04_cam_xe_mo_to/<...>__0.jpg"
```

## 5. Có thể tách P.104 để cân bằng train và đánh giá riêng không?

- **Đánh giá riêng: chưa đáng tin cậy, không nên báo cáo như một chỉ số.**
  - Sau khi bỏ biển B (trùng train), val còn 14 crop của 1 biển, test còn 10 crop của 1 biển.
  - Accuracy trên 10–14 frame của cùng một biển thực chất là 1 mẫu độc lập.
  - Nếu vẫn muốn nêu, ghi dạng: "x/14 crop của 1 biển (val), y/10 crop của 1 biển (test), không đủ để kết luận".
  - Nếu tính cả biển B thì phải ghi rõ biển này có trong train.
- **Cân bằng train: không giải quyết được bằng oversampling.**
  - Train chỉ có 25 crop P.104 từ 2 biển vật lý, trong đó biển B trùng val/test.
  - Lặp mẫu hoặc tăng trọng số chỉ làm model nhớ 2 biển này.
- **Các bước cần làm nếu muốn có kết quả P.104 thật:**
  1. Thu thêm ảnh P.104 từ ít nhất 8–10 vị trí khác nhau (`[K5]-2`, OV3660 hoặc video tự quay), ghi manifest và để riêng làm tập đánh giá độc lập.
  2. Chia lại `vn_dashcam` sao cho biển B nằm trọn trong một split (mục 6).
  3. Chỉ sau đó mới cân nhắc tăng trọng số P.104 khi train.

**Đề xuất cách ghi thống nhất trong Đề cương, báo cáo, slide và `classes.yaml`:**

> Lớp 4 `cam_xe_mo_to` gộp **P.104 "Cấm xe máy"** (84 bbox, tối đa 4 biển vật lý) và **biển cấm ghép xe hai bánh và xe ba bánh có động cơ** (465 bbox; nhãn nguồn `vn_dashcam`: "P.111 — Cấm xe hai và ba bánh"). Dữ liệu không có biển P.111a đơn. Gộp theo ý nghĩa (cấm người đi xe máy); 85% mẫu lớp 4 là biển ghép, nên độ chính xác lớp 4 chủ yếu phản ánh biển ghép.

Thay "P.104/P.111a" (Đề cương) và "P.104/P.111" (Dataset v3, PR #18) bằng cách ghi trên. Không ghi "P.111a" vì dữ liệu không có biển này.

## 6. Phát hiện ngoài phạm vi: rò rỉ cảnh giữa các split ở `vn_dashcam`

`sources.yaml` giả định ảnh `0001..3216` của `vn_dashcam` là frame liên tiếp, nên chỉ gộp **ảnh liền kề** giống nhau (`scene_merge: 0.6`). Thực tế số thứ tự xen kẽ nhiều đoạn video.

Ví dụ: chuỗi ảnh xe container 2068, 2081, 2092, 2103, … 2321 cách nhau 11 số là cùng một cảnh. Cùng người lái, cùng xe container và cùng biển P.111 xuất hiện ở cả 3 split: val 2068/2103/2133/2176/2187, train 2081/2092/2122/…, test 2104/2112/2144/2177/2310.

Kiểm tra bằng mắt từng nhóm val/test của lớp 4 so với ảnh train giống nhất:

| Split | Nhãn gốc | Bbox trùng cảnh train (đã xác nhận) | Có khả năng trùng | Không thấy trùng |
| :--- | :--- | ---: | ---: | ---: |
| val | P.104 | 22 (`1681` ~ train `1622`) | — | 14 (`IMG_4014`) |
| val | P.111 | 68 (`0773`, `0807` ~ train `0793`; `1952` ~ `1915`; chuỗi container 7; `1388` ~ `1389`) | — | 5 (`1383`) |
| test | P.104 | 10 (`1537` ~ train `1622`) | — | 12 (`IMG_4010`) |
| test | P.111 | 10 (chuỗi container) | 22 (`0751`: cùng cổng, cờ và tháp với train `0793`/`0797`, nhìn từ xa hơn) | — |

Trên toàn bộ ảnh val/test của `vn_dashcam`, 35/412 ảnh val và 52/195 ảnh test có một ảnh train với độ giống ≥ 0,9. Độ đo là `scene_feature` của `remap_and_split.py`; cặp ngẫu nhiên có trung vị 0,16. Ở ngưỡng ≥ 0,9, các cặp kiểm tra bằng mắt phần lớn là cùng cảnh. Ở 0,7–0,88 thì phần lớn là cảnh khác, nên con số này chỉ là chỉ báo và cần kiểm tra thêm.

**Ảnh hưởng:**
- Chỉ số val/test hiện tại có thể lạc quan với lớp 4 và có thể với các lớp khác lấy từ `vn_dashcam`. Các chỉ số này gồm ROI Classifier (test Top-1 81,89%) và YOLO VR-TSD (test mAP50 73,69%).
- Mức chênh thật chưa đo được.

**Đề xuất (cần nhóm quyết định, không làm trong issue này):**
1. Mở issue riêng: gom nhóm `vn_dashcam` bằng liên kết **mọi cặp** ảnh có độ giống ≥ 0,9 (union-find toàn cục, không chỉ ảnh liền kề), kiểm tra bằng mắt, sinh Dataset v4.
2. Vì đang sát ngày bảo vệ (đóng băng 15/12), không nên chia lại rồi train lại ngay. Thay vào đó:
   - ghi rõ giới hạn này trong báo cáo;
   - nếu kịp, báo thêm chỉ số trên **tập con val/test sạch** (bỏ các nhóm đã xác nhận trùng) để so sánh. Danh sách lấy từ bảng trên và cột `scene_group` trong `bbox_provenance.csv`.
