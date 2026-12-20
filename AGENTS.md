# AGENTS.md — Quy tắc dùng chung cho mọi AI (Đồ án CE340, Nhóm 007)

> Áp dụng cho mọi công cụ AI (Antigravity, Copilot, Claude, Cursor, ...). `CLAUDE.md`, `.github/copilot-instructions.md` và các tệp quy tắc ở thư mục cha chỉ trỏ về tệp này. Khi quy tắc xung đột với yêu cầu tức thời của người dùng, hỏi lại thay vì tự chọn.

## 1. Bối cảnh

- Môn *Trí tuệ nhân tạo cho Hệ thống nhúng* (`CE340.G12.LT.TTNT`), Khoa Kỹ thuật Máy tính, UIT-ĐHQG-HCM, GVHD ThS. Phan Đình Duy (`duypd@uit.edu.vn`). Nhóm 007, 5 thành viên. Ngày bảo vệ đã đăng ký: `23/12/2026`.
- Đề tài: Hệ thống nhận diện biển báo giao thông đường bộ Việt Nam cho xe máy trong điều kiện thời tiết phức tạp dựa trên Edge AI & TinyML — gồm Dataset v3 (`10` lớp QCVN 41:2019), tăng cường 4 kịch bản thời tiết bằng Albumentations, đối chứng mô hình (YOLOv8n, YOLOv5u-nano, MobileNetV2-SSD, ROI Classifier 11 lớp), tối ưu TinyML (Pruning/Pareto, PTQ Full INT8 TFLite) và firmware cảnh báo (`traffic_sign_alert`) trên ESP32-S3-CAM kết hợp OLED SH1106, LED, Buzzer, nút Mute.
- Tổng quan, vai trò, kiến trúc: [README.md](./README.md). Không chép lại số liệu từ README sang nơi khác.

## 2. Nguyên tắc cốt lõi (chống ảo giác và lệch số liệu)

1. **Không bịa.** Không tự đặt số liệu, tham số, tên thư viện, tên tệp, mã băm SHA-256 hay trích dẫn. Thiếu dữ liệu thì dừng và hỏi.
2. **Số liệu chỉ lấy từ nguồn gốc**, theo thứ tự ưu tiên:
   1. Tệp kết quả sinh bởi mã và log đo bo thật (`*.csv`, `*.json`, `*.log` trong `01_dataset/audit/`, `03_models_benchmark/`, `04_tinyml_optimization/`, `05_firmware_esp32s3/mock_inference_test/results/`, `05_firmware_esp32s3/traffic_sign_alert/results/` và `demo/`);
   2. Mã nguồn và cấu hình (`01_dataset/classes.yaml`, `01_dataset/sources.yaml`, `05_firmware_esp32s3/**/platformio.ini`, `sdkconfig.defaults`, `src/`);
   3. [06_reports_slides/bang_truy_vet_so_lieu.md](./06_reports_slides/bang_truy_vet_so_lieu.md) (bảng truy vết `[H11]`);
   4. Văn bản (README, báo cáo tuần/cuối kỳ, slide, kịch bản, đánh giá tình trạng) chỉ là **bản phái sinh**, không dùng làm nguồn để sửa văn bản khác.
   Khi hai nơi mâu thuẫn, tin mục 1–2 và báo lại chỗ lệch. Không "sửa cho khớp" bằng cách chép số từ bản phái sinh khác.
3. **Không khẳng định "xong/đạt" khi chưa chạy.** Phải chạy lệnh thật hoặc có log bo thật và dán kết quả thật (số test, đường dẫn tệp, hash commit/model). Không thay số đo trên ESP32-S3 bằng kết quả host, Wokwi hay "kỳ vọng".
4. **Phân biệt rõ trạng thái bằng chứng** khi nêu kết quả trong báo cáo/slide:
   - **Đã xác minh trên bo thật**: ghi rõ phiên bản firmware/model và điều kiện đo (ví dụ `tflm_device_verified: true` ở bản pre-PR #32 `8c72027`, còn `post_pr32_reverified: false`);
   - **Đã xác minh trên host/GPU hoặc Wokwi**: ghi rõ môi trường, không trình bày như kết quả chạy trên ESP32-S3;
   - **Chưa đo / chưa xác minh**: ghi thẳng `Chưa đo` / `null` (ví dụ dòng tiêu thụ `mA`, nhánh che tay `CAMERA BI CHE`, video demo khi thư mục còn trống); không điền số ước lượng.
5. **Giữ chặt phạm vi thực nghiệm và nhân quả:**
   - Phạm vi hiện hành là **10 lớp biển báo + 1 lớp nền** (`ce340_roi_cls_v2`). Hai lớp `R.301a` và `W.209` chưa đủ dữ liệu độc lập, chỉ nêu ở phần giới hạn và hướng phát triển.
   - Demo trên ESP32-S3 là **phân loại ROI trong môi trường bàn test có kiểm soát**, không mô tả là hệ thống tự định vị toàn khung hình hay chạy thực tế ngoài đường công cộng khi xe đang chạy (proposal màu chỉ đạt Recall@IoU≥0,5 `6,69%`).
   - `YOLOv8n VR-TSD 640` là kết quả đối chứng trên host/GPU, không gọi là mô hình đang chạy trên ESP32-S3.
   - Không dùng điểm trên tập sạch thiếu lớp (`test` sạch chỉ có `6` lớp YOLO / `7` lớp ROI, cỡ mẫu nhỏ) để kết luận đạt mục tiêu đủ 10 lớp; không báo cáo chỉ số riêng đáng tin cậy cho `P.104` (lớp 4 chỉ còn `1` biển val và `1` biển test độc lập).
6. **Phân biệt kết quả lịch sử và hiện hành:** Dataset v2 (`12` lớp) / ROI v1 (`13` lớp) là kết quả lịch sử Tuần 6–7, không gộp với Dataset v3 (`10` lớp) / ROI v2 (`11` lớp). Không mở rộng tính năng hoặc thay mô hình sát ngày bảo vệ `23/12` nếu chưa đủ thời gian kiểm thử hồi quy.

## 3. Phân vai và ranh giới chỉnh sửa

| Thành viên | MSSV | Phụ trách chính (theo [README.md](./README.md)) | Vùng mã/tài liệu chính |
| :-- | :-: | :-- | :-- |
| Trần Hoàng Hôn (trưởng nhóm) | `26410046` | Điều phối, ngoại vi HMI, kiểm tra tích hợp, báo cáo & slide | `06_reports_slides/`, `05_firmware_esp32s3/peripherals_test/`, `Nộp đồ án cuối kỳ/` |
| Nguyễn Duy Khang | `26410055` | Dataset QCVN 41:2019, chuẩn hóa nhãn, rà rò rỉ cảnh, tăng cường thời tiết | `01_dataset/`, `02_augmentation/` |
| Phạm Thành Trung | `26410141` | Huấn luyện & đánh giá YOLO, MobileNetV2-SSD, ROI Classifier, tập sạch/thời tiết | `03_models_benchmark/` |
| Hoàng Cao Sơn | `25730061` | Tối ưu TinyML: Pruning, PTQ Full INT8, phân tích Pareto, checksum/metadata | `04_tinyml_optimization/` |
| Vũ Văn Duy | `26410031` | Phần cứng ESP32-S3-CAM, firmware `traffic_sign_alert`, đo bo/soak/mA, demo | `05_firmware_esp32s3/` (trừ phần mạch ngoại vi do Hôn chủ trì) |

Quy tắc:
- Chỉ sửa trong vùng của người đang yêu cầu. Cần sửa vùng của người khác thì **đề xuất** (nêu tệp, lý do, diff dự kiến) rồi chờ xác nhận.
- Kế hoạch và tiến độ từng thành viên nằm ở [ke_hoach_ca_nhan/](./ke_hoach_ca_nhan/README.md). Khi xong việc, chỉ cập nhật đúng mục của mình, không đổi trạng thái việc của người khác.
- Không tự gán việc cho thành viên; không suy luận ai đã làm gì từ lịch sử commit.

## 4. Tệp sinh tự động và đồng bộ sản phẩm

| Sản phẩm | Sửa ở đâu | Không làm |
| :-- | :-- | :-- |
| Biểu đồ Tuần 8 (`fig_week8_*.png`) | [06_reports_slides/generate_week8_figures.py](./06_reports_slides/generate_week8_figures.py) rồi chạy lại | Sửa ảnh tay hoặc chép số không qua `summary.csv` |
| Biểu đồ tổng hợp mô hình cuối | [06_reports_slides/tools/build_final_model_panel.py](./06_reports_slides/tools/build_final_model_panel.py) | Vẽ tay rời nguồn CSV/JSON |
| Model INT8 `.tflite`, `.h` và metadata `.json` | `04_tinyml_optimization/quantize_real_model.py` và đối chiếu SHA-256 | Tự sửa tay mảng byte trong `.h` hoặc tự bật `tflm_device_verified: true` khi chưa có log bo |
| Quyển báo cáo `.docx`/`.pdf` | [06_reports_slides/Báo cáo Đồ án CE340 Nhóm 007.docx](./06_reports_slides/B%C3%A1o%20c%C3%A1o%20%C4%90%E1%BB%93%20%C3%A1n%20CE340%20Nh%C3%B3m%20007.docx), cập nhật Mục lục/Danh mục hình-bảng trong Word rồi xuất PDF | Kết luận số trang khi chưa mở PDF cuối; sửa bản trong `Nộp đồ án cuối kỳ/` mà quên bản gốc |
| Deck slide `.pptx`/`.pdf` | [06_reports_slides/Slide Báo cáo Đồ án CE340 Nhóm 007.pptx](./06_reports_slides/Slide%20B%C3%A1o%20c%C3%A1o%20%C4%90%E1%BB%93%20%C3%A1n%20CE340%20Nh%C3%B3m%20007.pptx) rồi xuất PDF | Để lệch số slide giữa `.pptx`, `.pdf` và kịch bản |
| Kịch bản 10 phút `.docx` | Sửa [06_reports_slides/kich_ban_thuyet_trinh_10_phut.md](./06_reports_slides/kich_ban_thuyet_trinh_10_phut.md) rồi đồng bộ sang `.docx` | Sửa tay `.docx` để lệch bản `.md` |

Mọi thay đổi số liệu phải đi theo chuỗi: **nguồn (CSV/JSON/log bo) → `bang_truy_vet_so_lieu.md` → hình/báo cáo → slide & Speaker Notes → kịch bản → README/gói `Nộp đồ án cuối kỳ/`**, trong cùng một lượt làm việc.

## 5. Quy trình bắt buộc sau mỗi thay đổi

1. Chạy kiểm thử liên quan (mục 7). Ghi số test thật (`passed`/`skipped`).
2. Nếu chạm số liệu: cập nhật dòng tương ứng trong `06_reports_slides/bang_truy_vet_so_lieu.md` (tệp nguồn, tập đánh giá/điều kiện đo, ngày, trạng thái).
3. Nếu chạm báo cáo/slide: đồng bộ số liệu giữa `Báo cáo Đồ án CE340 Nhóm 007.docx`, `Slide Báo cáo Đồ án CE340 Nhóm 007.pptx` (kể cả Speaker Notes), `kich_ban_thuyet_trinh_10_phut.md` (+ `.docx`), `kich_ban_demo_va_thuyet_trinh.md` và gói `Nộp đồ án cuối kỳ/`.
4. Cập nhật trạng thái công việc trong `ke_hoach_ca_nhan/` cho đúng phần việc của mình.
5. Cập nhật `README.md` chỉ khi trạng thái tổng thể đổi; dùng số đã kiểm, ghi ngày.
6. Commit nhỏ, một chủ đề, đúng quy ước mục 8. **Không tự commit/push nếu người dùng chưa yêu cầu.**

## 6. Quy tắc khi AI review

AI review có xu hướng đưa ra lỗi "ảo" (tình huống chưa xảy ra) và càng sửa càng lệch.
- Mỗi phát hiện phải kèm **bằng chứng tái hiện**: tệp, dòng, lệnh, đầu ra thật. Không có bằng chứng thì ghi là "giả thuyết", không sửa.
- Với mỗi lỗi: kiểm tra có thật không, rồi mới sửa; sửa xong chạy lại đúng kiểm thử đã phát hiện lỗi.
- Một lượt review chỉ nêu lỗi mới. Không lặp lại lỗi đã xử lý, không đảo ngược quyết định đã chốt (xem mục 10) khi chưa có người dùng đồng ý.
- Không tái cấu trúc, đổi tên, đổi định dạng hàng loạt dưới danh nghĩa review.

## 7. Môi trường và lệnh kiểm thử

- Python `3.10+` (`requirements.txt`). Chạy từ thư mục gốc `Đồ án/`, bằng `.\.venv\Scripts\python.exe`.
- Không tự ý quét toàn bộ thư mục nặng (`01_dataset/drive/`, `01_dataset/raw/`, `03_models_benchmark/runs/`, `.venv/`, `.pio/`, `Nộp đồ án cuối kỳ/`, `Backup_DoAn_*`) trừ khi được yêu cầu rõ ràng.

```powershell
$env:PYTHONUTF8 = '1'
$py = '.\.venv\Scripts\python.exe'
& $py -m pytest 01_dataset/tests 02_augmentation/tests 03_models_benchmark/tests 04_tinyml_optimization/tests -q
& $py -m pytest 05_firmware_esp32s3/tools/tests 05_firmware_esp32s3/traffic_sign_alert/host_tests -q
```

Kết quả kỳ vọng: `130 + 24 = 154 passed, 0 skipped` (xem mục 11). Firmware ESP32-S3 build và nạp bằng PlatformIO (`05_firmware_esp32s3/pio.sh` hoặc `pio run`); không coi bước build thành công là bằng chứng đã chạy trên bo thật.

## 8. Quy ước mã, dữ liệu, phần cứng và Git

- Python: `snake_case` cho tệp/hàm/biến, `PascalCase` cho lớp, `UPPER_SNAKE_CASE` cho hằng. Firmware C/C++ giữ quy ước hiện có trong `05_firmware_esp32s3/`.
- Không hard-code đường dẫn tuyệt đối của máy cá nhân trong mã nguồn/script.
- Huấn luyện, chia tập, tăng cường thời tiết và đo bo phải tái lập: ghi seed (`42`), phiên bản dataset/model, SHA-256 của `.tflite`/`.h`/`.bin`, commit firmware và điều kiện đo (bo, cảm biến camera, nguồn cấp, cấu hình ROI). Không ghi đè log đo cũ, lưu tệp mới kèm ngày và nhãn phiên bản.
- Không commit: ảnh/dataset thô (`01_dataset/raw/`, `drive/`, `roi_cls/`), tệp nén (`*.zip`, `*.7z`, `*.tar.gz`), checkpoint nặng (`*.pt`, `*.pth`, `*.onnx`, `*.pb`, `*.h5`, `*.keras`), thư mục build `.pio/`, `sdkconfig` sinh tự động (giữ `sdkconfig.defaults`), `.env`, `.venv/`, tệp Office tạm `~$*`.
- Tài liệu cá nhân dùng đuôi `.local.md` (đã bị `.gitignore`). Không đưa thông tin nhạy cảm hoặc nhận xét cá nhân vào tệp được commit.
- Commit: `feat|fix|docs|chore(<phạm vi>): <mô tả ngắn>`, một chủ đề mỗi commit. Mỗi người làm trên nhánh riêng và hợp nhất qua PR; không sửa trực tiếp `main`.

## 9. Quy tắc viết báo cáo, slide, kịch bản

- Tiếng Việt học thuật, khách quan, ngắn gọn; giữ thuật ngữ tiếng Anh chuẩn (TinyML, INT8, TFLite Micro, Tensor Arena, PSRAM, mAP@0.5, Top-1, Macro-F1, ROI). Văn phong là của sinh viên bình thường, không phải của AI (chi tiết ở mục 9.1).
- Số thập phân dùng dấu phẩy (`86,08%`, `301,7 ms`, `0,99 MB`), phân tách hàng nghìn bằng dấu chấm (`3.275`, `5.977`). Làm tròn nhất quán trong cùng bảng và ghi rõ đơn vị (`ms`, `FPS`, `KB`, `MB`, `mA`, `pp`).
- Trích dẫn IEEE; chỉ trích công trình/tài liệu có thật trong `Tham khảo/` hoặc nguồn đã xác minh.
- **Phân biệt ba loại văn bản, không trộn lẫn:**
  - *Kịch bản* = cấu trúc, thứ tự slide/thao tác, mốc thời gian.
  - *Lời thoại* = câu chữ đọc thành tiếng, giọng sinh viên, tự nhiên, đọc được thành tiếng.
  - *Ghi chú kỹ thuật* = dành cho đồng đội (checklist phần cứng, xử lý sự cố), không đưa vào lời thoại.
- Lời thoại chỉ đọc con số đang hiện trên màn hình/slide; số trong lời thoại phải khớp slide.
- **Thứ tự và số thứ tự slide trong kịch bản phải khớp deck thật.** Khung thuyết trình 10 phút dành cho Slide 1–14; các slide phụ lục Q&A chỉ mở khi được hỏi, không cộng thêm vào 10 phút.
- **Bố cục gói nộp `Nộp đồ án cuối kỳ/`:** `01 Quyển/` (`PDF/`, `Word/`), `02 Trình bày/` (`Slide/`, `Video trình bày/`), `03 Sản phẩm/` (`01 Dữ liệu/`, `02 Mã nguồn/`, `03 Video demo/`). Video demo thực tế và video trình bày tách riêng theo đúng thư mục.

### 9.1. Văn phong sinh viên, loại bỏ dấu hiệu AI

Áp dụng cho mọi nội dung AI viết hoặc sửa: báo cáo, slide, Speaker Notes, lời thoại, README, tin nhắn commit/PR. Mục tiêu: người đọc thấy đây là bài của sinh viên năm cuối viết cẩn thận, không phải văn bản máy sinh.

**Cách viết**
- Viết như sinh viên giải thích cho thầy cô: câu ngắn đến vừa, một ý một câu, nói thẳng việc nhóm đã làm, đo gì, được bao nhiêu. Dùng "nhóm", "chúng em" (lời thoại) hoặc câu bị động vừa phải (báo cáo); không dùng giọng quảng cáo hay giọng giảng giải thuyết phục.
- Câu mở đầu nêu ngay nội dung; không có câu dạo đầu hay câu tổng kết lặp lại điều vừa nói.
- Nêu số cụ thể kèm nguồn thay cho tính từ. Viết "Top-1 đạt `77,74%` trên tập test `ce340_roi_cls_v2` (CSV `1817477`)" thay vì "đạt hiệu quả vượt trội".
- Nêu hạn chế thẳng, ngắn, không bào chữa. Không khẳng định chắc chắn điều chưa đo.
- Giữ thuật ngữ tiếng Anh khi tiếng Việt không thông dụng; không dịch gượng, không chèn tiếng Anh cho "sang".
- Chấp nhận chỗ chưa trơn tru nhưng đúng. Không chau chuốt tới mức mất giọng của nhóm; không làm văn bản đều đặn một cách máy móc (mọi đoạn cùng độ dài, cùng cấu trúc).

**Dấu hiệu AI phải loại bỏ**
- Từ/cụm khoa trương hoặc sáo rỗng: "vượt trội", "đột phá", "toàn diện", "mạnh mẽ", "tối ưu hóa tối đa", "đóng vai trò then chốt", "không chỉ... mà còn...", "góp phần nâng cao", "mở ra hướng đi mới", "trong bối cảnh... ngày càng...", "Tóm lại,", "Nhìn chung,", "Có thể thấy rằng".
- Cấu trúc lặp: ba ý song song cho đủ bộ ("nhanh, chính xác và hiệu quả"), mỗi đoạn kết bằng một câu khái quát, câu hỏi tu từ, lời hứa hẹn tương lai không có bằng chứng.
- Định dạng thừa: in đậm rải rác, gạch đầu dòng cho thứ nên viết thành câu, tiêu đề phụ cho đoạn hai ba câu, biểu tượng cảm xúc, dấu gạch ngang dài (—) dùng như dấu ngắt hơi, cặp ngoặc kép nhấn mạnh tùy tiện.
- Slide: không nhồi chữ; mỗi slide một thông điệp, vài ý chính, số liệu và hình đặt đúng chỗ. Không chép nguyên đoạn báo cáo lên slide.
- Lời thoại: không đọc nguyên văn tiêu đề/gạch đầu dòng trên slide; không dùng ngôn ngữ viết (vế phụ lồng nhau, từ Hán Việt nặng) mà người nói không đọc trôi được. Đọc thử thành tiếng; chỗ nào vấp thì viết lại.
- Nội dung rỗng: đoạn "ý nghĩa", "tầm quan trọng" không gắn với số liệu hay kết quả của nhóm; mô tả công nghệ chung chung mà báo cáo không dùng.
- Lời của trợ lý trong tài liệu: "Dưới đây là...", "Hy vọng điều này giúp ích", "Lưu ý rằng", lời xin lỗi, lời khen.

**Cách kiểm tra trước khi giao**
- Rà từng đoạn: bỏ câu nào xóa đi mà nội dung không mất. Mỗi câu phải mang thông tin (số liệu, kết quả, quyết định, hạn chế).
- Tìm lại các cụm trong danh sách trên và viết lại bằng câu cụ thể.
- Khi sửa văn phong, không được đổi số liệu, thuật ngữ, trích dẫn hay thứ tự slide; chạy lại quy trình mục 5 nếu có chạm vào chúng.
- Khi không chắc một câu có "giọng AI" hay không, giữ phiên bản ngắn và cụ thể hơn, rồi báo người phụ trách chọn.

## 10. Các điểm đã chốt (không tự đảo ngược)

- Phạm vi thực nghiệm hiện hành: **10 lớp biển báo QCVN 41:2019 + 1 lớp nền** (`ce340_roi_cls_v2`). Hai lớp `R.301a`, `W.209` chuyển sang phần giới hạn/hướng phát triển.
- Mô hình triển khai chính trên ESP32-S3-CAM: **ROI Classifier 11 lớp Full INT8 (`S8`, `0,99 MB`, SHA-256 `8400f48a...`)**, chốt giữ `S8` sau đối chiếu A/B ngày `13/12` với `s9b`.
- Demo vận hành trong **môi trường bàn test có kiểm soát**; không đưa proposal màu (`6,69%` recall) vào demo tự định vị và không thử nghiệm thiết bị trên đường giao thông công cộng.
- Số liệu chuẩn ROI INT8 trên tập đầy đủ dùng từ **CSV dự đoán đóng băng (`1817477`)** (`val 86,08%` / `test 77,74%`); mốc giảm kích thước chính là **`63,94%`** so với FP32 `.tflite` (không dùng `70,07%` so với `.keras`).
- Các mục chưa có bằng chứng mới (`current_ma: null` / `Chưa đo`, `post_pr32_reverified: false`, soak 12/12 `178/180` mốc) giữ nguyên trạng thái trung thực cho đến khi có log bo thật; nếu không kịp đo lại trước hạn thì giữ nguyên cấu hình đã xác minh `8c72027` (`12/12`).

## 11. Số liệu chuẩn đã kiểm chứng (ngày `20/12/2026`)

Kiểm chứng bằng cách chạy `pytest` với `.venv` của dự án (Python `3.10.11`) và đếm slide từ tệp `.pptx` thật.

| Mục | Số chuẩn / Trạng thái |
| :-- | :-- |
| Unit test `01_dataset`–`04_tinyml_optimization` | **130/130 PASS, 0 skip** (`01`–`04`) |
| Unit test `05_firmware_esp32s3` (`tools/tests` + `host_tests`) | **24/24 PASS, 0 skip** |
| Tổng unit test Python | **154/154 PASS, 0 skip** |
| Số slide `.pptx` hiện có | **19** (`06_reports_slides/` và `Nộp đồ án cuối kỳ/02 Trình bày/Slide/`) — bản PDF slide xuất trong gói nộp đang có `18` trang và kịch bản đang ghi `18` slide, cần rà đồng bộ trước khi đóng băng |
| Số trang PDF báo cáo | Mở trực tiếp `Nộp đồ án cuối kỳ/01 Quyển/PDF/Báo cáo Đồ án CE340 Nhóm 007.pdf` để chốt trước khi nộp (không dùng ước lượng của Word) |

Quy tắc đi kèm:
- Không dùng lại số test cũ (`105 passed, 1 skipped` ngày `12/12`) hay số slide cũ (`15 slide`) khi tài liệu đã cập nhật.
- Test chỉ chạy bằng `.\.venv\Scripts\python.exe`; khi nêu số test phải ghi rõ số `skipped`.

## 12. Khi không chắc

Dừng, nêu rõ thiếu gì (tệp nào, số nào, log bo nào, quyết định nào), đề xuất tối đa 2 phương án, chờ người dùng chọn. Không đoán để "làm cho trơn tru".
