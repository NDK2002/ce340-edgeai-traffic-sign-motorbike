# Kịch bản Demo 1–2 phút, Phân công Thuyết trình & Q&A Bảo vệ (`[H12]`)

- **Phụ trách soạn:** Trần Hoàng Hôn (`26410046` — Trưởng nhóm) phối hợp Vũ Văn Duy (`[D8]-3`) và cả nhóm 007
- **Ngày cập nhật:** `22/12/2026` *(đã đồng bộ bản chốt 20 slide + Video Demo `Demo_CE340_Nhom007.mp4` dài `2:18` theo thông báo 19:42 của GVHD: bảo vệ **18:45 Thứ Tư 23/12/2026**, thứ tự **8/11**, **tổng 10 phút gồm cả trình bày + video demo**; xem [`huong_dan_do_dong_va_van_dap_buoc6.md`](../05_firmware_esp32s3/huong_dan_do_dong_va_van_dap_buoc6.md) và [`huong_dan_dien_tap_va_van_dap_buoc7.md`](./huong_dan_dien_tap_va_van_dap_buoc7.md))*
- **Nguyên tắc trình bày trung thực:** Nói rõ phạm vi demo hiện tại là **phân loại biển báo trên vùng quan tâm (ROI) trong môi trường bàn test có kiểm soát** (hoặc mô phỏng phát video trước camera), **không** đánh đồng thành hệ thống tự định vị toàn khung ngoài đường công cộng khi xe đang chạy.

---

## 1. Checklist kiểm tra phần cứng & ngoại vi trước khi quay / bảo vệ (`[H2]` + `[D8]-3`)

Thực hiện đủ 7 bước dưới đây trước khi bấm ghi hình hoặc bước lên bàn bảo vệ:

1. **Nguồn & chống sụt áp:** Cấp nguồn `5V/2A` ổn định (sạc dự phòng hoặc adapter chuẩn, **không** dùng cổng USB yếu dễ brownout), kiểm tra tụ hóa `470 µF / 16V` gắn sát cặp dây `5V–GND`, gắn **USB tester** ghi nhận dòng trung bình và dòng đỉnh (`mA`) khi bật camera + inference + buzzer.
2. **Xác nhận Serial khởi động sạch:** Mở Serial Monitor (`115200 bps`) và ghi log (`alert_demo_log.txt`) để chụp đủ 4 dòng định danh:
   - `CSV,model,...,classifier` (khớp model **ROI Classifier 11 lớp INT8**, SHA-256 `.h: 6a44f2c9...`, output `[1, 11]`)
   - `CSV,i2c,0,0x3C` (nhận đúng màn hình OLED SH1106 `128×64`)
   - `CSV,sensor,OV3660` (hoặc `OV2640` theo đúng revision bo)
   - Dung lượng PSRAM trống & cấu hình frame/ROI đã khóa tại cổng kỹ thuật `12/12`.
3. **Kiểm tra 4 ngoại vi HMI (`[H2]`):**
   - **OLED SH1106 (`SDA=GPIO41`, `SCL=GPIO42`):** hiển thị rõ chữ, icon `32×32`, FPS và trạng thái không bị lệch cột `2 px` đặc trưng của SH1106.
   - **LED đỏ (`GPIO21`):** nháy đúng nhịp với nhóm biển mức **Cao** (`P.102`, `P.123a`, `P.123b`, `P.124a`, `P.104/P.111`, `W.245`).
   - **Buzzer thụ động + NPN S8050 (`GPIO14` PWM):** phát đủ 3 bíp (mức Cao) / 1 bíp (mức Trung bình), không làm reset bo khi kêu.
   - **Nút Mute (`GPIO47`, `INPUT_PULLUP`):** bấm chuyển trạng thái tắt/bật còi mượt, màn hình vẫn hiện icon & LED vẫn báo dù đã tắt tiếng.
4. **Kiểm tra chống che/tối camera (`frame_quality.h`):** Lấy tay che kín ống kính `OV3660` trong `1–2 giây` → OLED chuyển sang cảnh báo `CAMERA BI CHE` (hoặc `THIEU SANG`), bỏ tay ra tự hồi phục bình thường.
5. **Kiểm tra ánh sáng & góc quay bàn test:** Tránh đèn trần chiếu thẳng gây lóa màn hình phát biển/ảnh in; cố định giá đỡ bo ở khoảng cách cố định để biển lọt trọn vào vùng ROI trung tâm/lề phải đã khóa.
6. **Ghi log `CSV,alert`:** Lưu trọn bộ log Serial tương ứng với clip quay để đối chiếu số ca báo đúng / báo nhầm / bỏ sót cho Báo cáo (`P206`).
7. **Bộ ảnh chụp bắt buộc cho Báo cáo (`P206`) & Slide 12 (tối thiểu 4 ảnh sắc nét):**
   - Ảnh toàn cảnh nguyên mẫu mạch / hộp cố định trên bàn test.
   - Ảnh cận cảnh màn hình **OLED SH1106** đang hiển thị icon biển báo + FPS.
   - Ảnh **USB tester** đang hiển thị rõ dòng điện (`mA`) và điện áp (`V`) khi hệ thống đang chạy inference.
   - Ảnh chụp màn hình Serial log có dòng `CSV,model` và `CSV,alert`.

---

## 2. Kịch bản quay Video Demo 1–2 phút (tổng thời lượng chuẩn: `90–110 giây`)

> Gợi ý quay một góc rõ **mạch ESP32-S3 + màn hình OLED + LED** cùng **ảnh/màn hình phát biển mẫu**, có thể ghép khung phụ (picture-in-picture) cửa sổ Serial `CSV,alert` ở góc hoặc quay lần lượt cận cảnh.

| Mốc thời gian | Phân cảnh | Thao tác thực hiện | Điều cần thấy rõ trên hình & log |
| :---: | :--- | :--- | :--- |
| **0:00 – 0:15** | **1. Giới thiệu phần cứng & khởi động** | Cấp nguồn `5V/2A` qua USB tester, quay toàn cảnh mạch `ESP32-S3-CAM N16R8`, `OV3660`, `OLED SH1106`, `LED`, `Buzzer`, `Mute`. | USB tester đọc dòng ổn định (`mA`); OLED lên màn hình chờ; Serial in `CSV,model,...,classifier`, `0x3C`, `OV3660`. |
| **0:15 – 0:45** | **2. Nhận diện biển mức Cao & Trung bình (ca chuẩn)** | Đưa lần lượt `3–4` biển đại diện (do Khang chốt ở `[K5]-3`, ví dụ `P.102 Cấm đi ngược chiều`, `P.123b Cấm rẽ phải`, `P.127 Tốc độ 60`, `R.303 Vòng xuyến`), giữ mỗi biển `2–3 giây` để qua ngưỡng xác nhận liên tiếp (`confirm_frames`: mặc định `3` khung, tự hạ còn `2` khung khi dưới `4 FPS` như ở mức `3,2–3,3 FPS` trên bo). | OLED đổi icon `32×32` tương ứng, LED chớp + Buzzer kêu 3 bíp (mức Cao) hoặc 1 bíp (Trung bình); không báo lặp liên tục nhờ `cooldown`; Serial xuất `CSV,alert`. |
| **0:45 – 1:05** | **3. Kiểm thử nền (`background`), nút Mute & ca khó** | Đưa khung nền đường phố không biển (hoặc biển ngoài danh mục) trong `5 giây`, sau đó bấm nút **Mute** (`GPIO47`) và đưa tiếp `1` biển mức Cao; nếu kịp, minh họa `1` ca khó (biển tốc độ `40/50/60` hoặc ánh sáng yếu) để thể hiện tính khách quan. | Khung nền không gây báo nhầm; sau khi bấm **Mute**, OLED + LED vẫn cảnh báo nhưng còi im lặng. |
| **1:05 – 1:25** | **4. Kiểm thử an toàn (`CAMERA BI CHE`)** | Che kín ống kính `OV3660` bằng tay/vật cản tối màu `~3 giây`, sau đó mở ra lại. | OLED lập tức cảnh báo `CAMERA BI CHE` (không treo hệ thống), mở tay ra quay lại trạng thái nhận diện bình thường. |
| **1:25 – 1:45** | **5. Tổng kết chỉ số đo thật trên bo** | Chèn khung tổng hợp ngắn cuối video: cấu hình **ROI Classifier 11 lớp INT8 (`0,99 MB`)**, tốc độ **FPS / Latency (ms)**, **Arena (KB)**, **dòng `mA`** và trạng thái **soak test 30 phút** (điền đúng số `[D8]-2`). | Khớp 100% số liệu ở Bảng 4.2 Báo cáo & Slide 11–12. |

---

## 3. Phân công thuyết trình & Demo trong TỔNG 10 phút

Sử dụng [kịch bản thuyết trình & demo tổng 10 phút](./kich_ban_thuyet_trinh_10_phut.md) và [hướng dẫn diễn tập & vấn đáp Bước 7](./huong_dan_dien_tap_va_van_dap_buoc7.md) làm bản chính thức theo thông báo lúc `19:42` ngày `22/12/2026` của GVHD (**18:45 ngày 23/12/2026**, Nhóm 007 xếp thứ **8/11**):
- **Khung thời lượng cứng:** Tổng **10 phút (`600s`) bao gồm cả Trình bày Slide và Video Demo** → phân bổ **Slide 1–12 & 14–15 trong `6:15` (`375s`) + chiếu Video Demo nhúng trên Slide 13 `Demo_CE340_Nhom007.mp4` (`2:18` = `138s`) = `8:33` (`513s`)** — dư **`57 giây`** trước mốc an toàn `9:30` và **`1 phút 27 giây`** trước trần cứng `10:00` (tuyệt đối không phát video `1,2×`, không nói đè lên tiếng còi).
- **Hình thức phối hợp:** **1 đại diện (Trần Hoàng Hôn) thuyết trình chính xuyên suốt** để giữ nhịp; khi thầy yêu cầu người phụ trách phần nào trình bày hoặc giải thích sâu, thành viên đó tiếp quản ngay theo bảng dự phòng (`≤ 4s`/lần chuyển).
- **Slide 16–20** là 5 slide phụ lục Q&A (mở nhanh bằng phím `16`..`20` + `Enter`). Bo mạch thật cắm sẵn trên máy Duy dùng kiểm chứng thêm trong phần Q&A khi Hội đồng yêu cầu.

---

## 4. Bộ câu hỏi Q&A trọng tâm cần chuẩn bị sẵn trước khi bảo vệ

| STT | Câu hỏi dự kiến từ Giảng viên | Người trả lời chính | Ý trả lời chuẩn & nguồn truy vết |
| :-: | :--- | :---: | :--- |
| **1** | *Đề cương ban đầu có 12 lớp, vì sao sản phẩm chỉ còn 10 lớp?* | **Khang / Hôn** | Trong 2 nguồn VN thu thập được, `R.301a` (`huong_di_thang`) có `0` mẫu và `W.209` (`giao_nhau_den_tin_hieu`) chỉ có `18` bbox thuộc duy nhất 1 cảnh nên val/test rỗng. Nhóm không suy diễn độ chính xác cho lớp thiếu mà loại sang mẫu âm của nền và đưa vào Hướng phát triển ([`01_dataset/dataset_summary.md`](../01_dataset/dataset_summary.md)). |
| **2** | *Lớp 4 `cam_xe_mo_to` có đúng chỉ là `P.104` không?* | **Khang** | Kiểm tra trực quan toàn bộ `549` bbox ở **Issue #19 (PR #24)** cho thấy gồm `84` bbox `P.104` (tối đa `4` biển vật lý) và `465` bbox biển ghép cấm xe 2 và 3 bánh (`P.111`, không có `P.111a` đơn). Vì `P.104` độc lập chỉ còn `1` biển val (`14` crop) và `1` biển test (`10` crop), nhóm không báo chỉ số riêng mà ghi chú minh bạch ở Bảng 1.1 và Mục 5.1. |
| **3** | *Bộ dữ liệu chia theo cụm cảnh rồi sao vẫn bị rò rỉ (Issue #25)? Mức ảnh hưởng bao nhiêu?* | **Khang / Trung / Hôn** | Bộ lọc liền kề `scene_merge` bị bỏ sót do đoạn video liên tục bị đứt ngưỡng `0,6` và số thứ tự ảnh `vn_dashcam` xen kẽ nhiều clip. Nhóm đã dùng **SIFT/FLANN + rà mắt cả 107 nhóm val/test (PR #29)** phát hiện `vn_dashcam` chỉ còn `5/57` nhóm sạch và `roboflow_vn` cũng có `1` nhóm leak + `5` nhóm unsure. Chấm song song trên tập sạch (giữ nguyên model/ngưỡng, [`issue25_roi_clean_split_check.md`](./issue25_roi_clean_split_check.md)) cho thấy điểm đầy đủ lạc quan hơn khoảng **`7–14 pp` Macro-F1** (`test` sạch 7 lớp: FP32 `71,06%` Top-1 / `70,55%` F1; INT8 `68,09%` / `66,32%`). Hướng khắc phục tận gốc là **Dataset v4** (gom nhóm toàn cục bằng SIFT/FLANN trước khi chia). |
| **4** | *Tại sao `YOLOv8n VR-TSD 640` đạt `73,69%` mAP mà không nạp lên ESP32-S3?* | **Trung / Sơn** | Bản `640×640` tốn `4,046 G MACs phần Conv` và riêng tensor đầu vào đã `~1,17 MB` (lớn hơn toàn bộ `512 KB` SRAM nội của ESP32-S3), vượt xa khả năng thời gian thực của MCU. Do đó nhóm dùng kiến trúc 2 nhánh P1: YOLO `640` làm mốc đối chứng trên GPU/Edge mạnh, còn ESP32-S3 chạy **ROI Classifier 11 lớp INT8** (`~31,93 M MACs`, `0,99 MB`, `6/6` ops ESP-NN). |
| **5** | *Tại sao không dùng luôn `MobileNetV2-SSD` trên ESP32-S3? Và vì sao Pruning 20%–40% lại tụt mAP thê thảm?* | **Sơn / Duy** | Đo thật `[D6]` cho thấy `SSD INT8` (`1,85 MB`) tốn `657 KB` Tensor Arena trên PSRAM, `Invoke()` `719 ms` (pipeline `767 ms` ≈ `1,3 FPS`), không đạt `< 150 ms`, trong khi mAP test chỉ `2,25%` do anchor nhỏ nhất `0,08` lớn hơn `87,7%` biển thật. Khi thử one-shot L1 filter masking 20%–40% (`[S6]`, chưa fine-tune) trên backbone vốn đã rất hẹp (`α=0,35`), mAP tụt xuống `0,47%–0,01%`, chứng minh cần chuyển sang bài toán phân loại ROI thay vì cắt sâu SSD. |
| **6** | *Hệ thống trên ESP32-S3 hiện tại có tự tìm được biển báo ngoài đường không?* | **Duy / Trung / Hôn** | Chưa — nhóm đo thực nghiệm bộ đề xuất vùng bằng màu `roi_proposals.h` chỉ đạt `recall@IoU0.5 = 6,69%` trên validation (`roi_proposal_metrics_val.json`) nên **không** bật ngoài đường. Demo hiện tại minh họa phân loại trên vùng ROI kiểm soát kèm lọc xác nhận (mặc định 3 khung, tự hạ còn 2 khi dưới 4 FPS) & cảnh báo HMI; bước phát triển tiếp theo là ghép bộ định vị 1 lớp siêu nhẹ hoặc HSV/MSER cải tiến + QAT. |
| **7** | *Tại sao bản ROI INT8 trên test sạch lại nhận kém lớp `toc_do_50`?* | **Trung / Sơn** | Trên test đầy đủ lẫn test sạch (`2` nhóm cảnh cho `toc_do_50`), lỗi nhầm `50 → 40` đã có sẵn từ bản FP32 (`31/43`) — nghi do lệch dữ liệu huấn luyện (ảnh lớp 50 phần lớn nằm trên bảng xanh, ít mẫu biển tròn đứng riêng lẻ), cộng thêm sự tương đồng hình dạng giữa `40 / 50 / 60`. Bổ sung dữ liệu biển tốc độ đa dạng bối cảnh kết hợp **QAT** sẽ khắc phục điểm này. |
| **8** | *Thiết bị dùng ngoài thực tế gặp rung, mưa hoặc tối thì xử lý thế nào?* | **Duy / Hôn** | Hiện tại đã có: (1) phát hiện ảnh quá tối/bị che/quá mờ ở `frame_quality.h` để cảnh báo `CAMERA BI CHE` thay vì đoán bừa; (2) lọc xác nhận mặc định `3` khung, tự hạ còn `2` khi dưới `4 FPS` + `cooldown` ở `alert_policy.h` để chống báo nhầm do rung; (3) tụ `470 µF` chống sụt áp; (4) các phần hộp chống nước IP65 và nguồn hạ áp ắc-quy được định nghĩa rõ ở Hướng phát triển, phạm vi đồ án dừng ở nguyên mẫu demo bàn. |
| **9** | *Tại sao chưa đo dòng tiêu thụ (`mA`)? Dòng lúc `idle` và lúc chạy suy luận khác nhau thế nào, và INT8 có giúp tiết kiệm năng lượng không?* | **Duy / Sơn** | Khai báo trung thực *"Chưa đo"* vì chưa có USB tester (nếu có sẽ cắm nối tiếp đo tách 3 mức: `Idle` bo+OLED không camera/AI, `Active` camera+ROI INT8 khi bật `Mute`, và `Peak` khi còi+LED kêu). Theo **ESP32-S3 Datasheet v2.2 (Bảng 5-9)** với Wi-Fi/BLE tắt ở 240 MHz: lõi chip `WAITI` dùng `32,9–47,6 mA`, chạy vector 128-bit ESP-NN dùng `72,4–107,9 mA`; cộng PSRAM, OV3660, OLED và mạch nền qua LDO `5V → 3,3V`, ước tính `Idle ~60–110 mA` (`~0,3–0,55 W`), `Active ~180–280 mA` (`~0,9–1,4 W`), `Peak Buzzer+LED ~210–330 mA` (`~1,05–1,65 W`, khớp mức `~1–2 W`). Nén INT8 giúp `Invoke()` nhanh hơn **16,7 lần** (`4.745,5 → 283,7 ms`), nhờ đó **năng lượng trên mỗi lần suy luận (`E = P × t`) giảm tương ứng ~15–17 lần** ([`huong_dan_do_dong_va_van_dap_buoc6.md`](../05_firmware_esp32s3/huong_dan_do_dong_va_van_dap_buoc6.md)). |
| **10** | *Vì sao lúc ghi `3,3 FPS`, lúc ghi `3,2 FPS`? Và vì sao có `ESP-NN 1.6.0` (`5,6 FPS`) với `Student KD 64×64` (`19,9 FPS`) mà bản demo vẫn giữ `S8`?* | **Duy / Sơn / Hôn** | **`3,3 FPS` vs `3,2 FPS`** là hai cách đo cùng một cấu hình `S8` INT8 + `ESP-NN 1.5.0`: `3,3 FPS` (`301,7 ms`) đo trên firmware benchmark `mock_inference_test` (Pipeline B), còn `3,2 FPS` (`295,4 ms` xử lý + chu trình camera/HMI) đo trên firmware cảnh báo đầy đủ `traffic_sign_alert` (`-O2`). **Về lý do giữ `S8` cho demo:** (1) `ESP-NN 1.6.0` khớp từng bit `13/13` khung và lên `5,59 FPS`, nhưng `172,2 ms` vẫn chưa dưới `150 ms`, mới soak `15 phút` và repo đã khóa `dependencies.lock` ở `1.5.0` (đã soak đủ `30 phút`); (2) `Student KD 64×64` đạt `40,2 ms / 19,9 FPS / 182 KB SRAM`, test sạch `88,5%`, `10/13` PVD tĩnh và `43/63` trên bàn test 63 mẫu ở `20 cm` (tốt hơn `39,5/63` của `S8`), nhưng trên playlist trình diễn 3 vòng ở `20 cm` chỉ đạt `24/27` (sót `W.245` đi chậm `3/3` vòng, báo nhầm biển `80` `3/3` vòng) và mới soak `10 phút`. Nhóm giữ `S8` (`30 phút 0 lỗi`, `27/27` trên playlist bàn thử của nhóm) cho demo và báo cáo hai hướng kia làm tối ưu bổ sung. |

---

## 5. Phương án dự phòng (Fallback) cho ngày bảo vệ

1. **Dự phòng mất ổn định nguồn/mạch:** Mang theo ít nhất `2` cáp USB truyền dữ liệu tốt, `1` pin dự phòng `5V/2A` đã sạc đầy, tua-vít/dây jumper dự phòng và file binary firmware đã build sạch (`traffic_sign_alert`) sẵn trên laptop.
2. **Dự phòng ánh sáng phòng học / góc camera khó:** Mang theo cả **bộ biển báo in màu trên giấy nhám (chống lóa)** bên cạnh màn hình phát video/ảnh.
3. **Dự phòng phần cứng sự cố đột xuất:** Mở sẵn **video demo 1–2 phút** kèm file log `CSV,alert` gốc trong cùng thư mục slide để chiếu ngay mà không gián đoạn phần bảo vệ.

---

## 6. Dự thảo Checklist chốt Cổng kỹ thuật `12/12/2026` (`[H11]` + `[T9]-3` + `[D8]-2`)

> Áp dụng cho buổi chốt nội bộ ngày `12/12/2026` giữa Hôn, Duy, Sơn, Trung và Khang (xem Mục 5 của [`Kế hoạch thực hiện Tuần 8.md`](../Kế%20hoạch%20thực%20hiện%20Tuần%208.md)). Các quyết định có đủ bằng chứng đến `11/12` được đề xuất chốt sẵn; riêng cấu hình chạy trên bo sẽ khóa ngay sau khi có log `[D8]-2`.

| Hạng mục cổng kỹ thuật | Bằng chứng đến `11/12/2026` | Quyết định đề xuất tại cổng `12/12` | Điều kiện xác nhận / Người chốt |
| :--- | :--- | :--- | :--- |
| **1. Phạm vi lớp biển** | Dataset v3 (`3.275` ảnh / `4.177` biển, PR #18) có đủ `10/10` lớp ở 3 split; `R.301a` (`0` mẫu) và `W.209` (`18` mẫu 1 cảnh) đã loại sang lớp nền | **Khóa 10 lớp biển + 1 lớp nền (`[1, 11]`)**; ghi rõ `12` lớp dự kiến và đưa `R.301a`, `W.209` vào Hướng phát triển | Đã thống nhất toàn nhóm (`Hôn`, `Khang`) |
| **2. Mô hình chạy trên ESP32-S3** | `ROI Classifier 11 lớp Full INT8` (`0,99 MB`, `6/6` ops ESP-NN, SHA-256 `.h: 6a44f2c9...`, PR #23); `YOLOv8n VR-TSD 640` tốn `4,046 G MACs phần Conv` / `1,17 MB` input | **Khóa demo ESP32-S3 bằng `ROI Classifier 11 lớp INT8`**; giữ `YOLOv8n VR-TSD 640` làm đối chứng GPU/Edge mạnh | Chờ log `AllocateTensors()` + `Invoke()` + FPS `< 150 ms` từ `Duy` (`[D8]-2`); nếu vượt SRAM/`>= 150 ms`, `Trung` + `Sơn` xuất bản `α=0,35` hoặc `96×96` trong tối `12/12` |
| **3. Nhánh tự định vị (`esp32s3_auto_roi` / `ESPDet-Pico`)** | `roi_proposals.h` chỉ đạt `recall@IoU0.5 = 6,69%` trên val (`roi_proposal_metrics_val.json`); `ESPDet-Pico` mới đạt `18,71%` test mAP@0.5 và chưa đo bo | **KHÔNG bật tự định vị khi bảo vệ**; khóa demo ở phân loại vùng ROI kiểm soát trên bàn + `CSV,alert` và nêu minh bạch giới hạn | Chốt `12/12` (`Hôn`, `Trung`, `Duy`) |
| **4. Cấu hình camera (`kFrame` / `kRoiSide`)** | `[D6]` đã chốt Phương án B (`FRAMESIZE_QVGA`, `28 ms/frame` vs `119 ms` VGA); tuy nhiên `traffic_sign_alert/src/main.cpp` đang để `kFrame = FRAMESIZE_VGA` | Đối chiếu kết quả đo A/B/C/C2 của ROI INT8 ở `[D8]-2` rồi khóa `kFrame` (`FRAMESIZE_QVGA` nếu VGA kéo tụt FPS/tranh PSRAM) | Xác nhận bằng log `mock_inference_test` (`Duy`) |
| **5. Số liệu tập sạch & thời tiết (Issue #25 B)** | PR #29 (`clean_val`/`clean_test`) & PR #30 (ROI sạch + YOLO sạch + 4 weather) đã merge và khớp `0,00 pp` | **Đóng nhánh đánh giá tập sạch & thời tiết** (không train/tune lại); báo cáo song song tập đầy đủ và tập sạch trong Word/Slide | Đã hoàn tất (`Khang`, `Trung`, `Hôn`); riêng chạy lại `rain` sau vá `BGR→RGB` là tùy chọn |
| **6. Thủ tục buổi hướng dẫn `09/12` & ngày bảo vệ** | Lịch bảo vệ đã đăng ký ngày `23/12/2026`; cần điền đầy đủ ghi chú buổi `09/12` vào checklist phát hành | Hôn cập nhật ghi chú `09/12`, xác nhận lịch `23/12/2026` và chốt lịch diễn tập `14–15/12` | `Trần Hoàng Hôn` (`[H11]`) |
