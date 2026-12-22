# HƯỚNG DẪN THỰC HIỆN BƯỚC 6 — ĐO DÒNG ĐIỆN (`mA`) & CHỐT VẤN ĐÁP NĂNG LƯỢNG

- **Phụ trách chính:** Vũ Văn Duy (`26410031`)
- **Phối hợp cập nhật bảng số liệu / Q&A:** Hoàng Cao Sơn (`25730061`), Trần Hoàng Hôn (`26410046`)
- **Hạn chốt phương án (có hay không có USB tester):** **12:00 trưa 22/12/2026**
- **Nguyên tắc bắt buộc (bài học từ Nhóm 8 — Buổi 8):**
  1. **Tuyệt đối không bịa hoặc ước đoán thành số đo thật** trong Báo cáo/Slide. Không đo được thì giữ nguyên khai báo trung thực *"Chưa đo (do thiếu đồng hồ USB tester)"*.
  2. Nếu đo được, **bắt buộc tách rõ tối thiểu 2 trạng thái** (*Idle không chạy AI* vs. *Active đang chụp camera + suy luận INT8*) — **không** ghi một con số chung chung dễ bị giảng viên bắt bẻ *"mô hình chạy có làm thay đổi dòng điện không?"*.
  3. **Không sửa firmware đang chạy ổn định** (`traffic_sign_alert` / `mock_inference_test`).

---

## 1. Phương án A — Nếu mượn được USB tester (hoặc đồng hồ vạn năng) trước 12:00 ngày 22/12

### 1.1. Cách đấu nối dụng cụ đo đúng kỹ thuật

- **Dùng USB tester (ví dụ KWS-V20, TC66, FNB58):** Cắm nối tiếp giữa nguồn `5V/2A` (adapter hoặc pin dự phòng) và cáp USB-C cấp nguồn cho bo `ESP32-S3-CAM`. Đọc trực tiếp điện áp `V` và dòng `A` (`1 A = 1.000 mA`).
  - *Lưu ý độ phân giải:* USB tester phổ thông (như KWS-V20) hiển thị bước `0,01 A` (`10 mA`) và làm mới ~1–2 lần/giây, nên cần chờ ổn định `30–60 giây` để ghi dải dao động (min–max) và mức ổn định trung bình.
- **Dùng đồng hồ vạn năng (multimeter, nếu mượn thay USB tester):** **Bắt buộc mắc nối tiếp** trên đường dây dương `5V`, vặn thang đo dòng điện một chiều **`DCA` (`mA` hoặc `10A`)**, cắm que đỏ đúng lỗ `mA/10A`. *Tuyệt đối không chấm song song 2 que vào nguồn (gây chập nguồn/đứt cầu chì).*

### 1.2. Quy trình đo 3 mức tách biệt (không sửa firmware)

| Mức đo | Trạng thái hệ thống | Cách thực hiện nhanh trên phần cứng hiện có | Chỉ số cần ghi nhận |
| :---: | :--- | :--- | :--- |
| **Mức 1 — Idle (Nền)** | Bo `ESP32-S3-CAM` + `OLED SH1106` bật màn tĩnh; **không khởi tạo camera, không chạy AI** | Chạy bản `peripherals_test` lúc màn OLED đứng yên (hoặc ghi rõ nếu đo lúc `mock_inference_test` vừa kết thúc `===== Xong =====` — lưu ý khi đó camera đã init nên dòng cao hơn idle sạch). | Điện áp `V_idle`, dòng `I_idle (mA)`, công suất `P_idle = V × I (W)` |
| **Mức 2 — Active Inference** | **Camera `OV3660` + suy luận `ROI INT8` liên tục (`3,3 FPS`) + OLED**, không kêu còi | Chạy `traffic_sign_alert` (`esp32s3_qvga`), hướng camera vào vùng nền hoặc bấm nút `Mute`, chờ chạy ổn định `60 giây` (hoặc đo trong pha `soak` của `mock_inference_test`). | Điện áp `V_act`, dòng trung bình & dải dao động `I_act (mA)`, công suất `P_act (W)` |
| **Mức 3 — Peak Alert (Tùy chọn)** | **Active + LED đỏ sáng + Buzzer PWM `2,7 kHz` (3 bíp)** | Giữ `Mute = BAT`, đưa biển mức Cao (`P.102`) để kích hoạt 3 bíp còi + LED chớp; quan sát đỉnh dòng trên đồng hồ. *(Ghi chú: xung còi chỉ kéo dài `80 ms` nên USB tester lấy mẫu chậm có thể làm mịn bớt đỉnh.)* | Dòng đỉnh quan sát được `I_peak (mA)` và kiểm chứng áp `5V` không sụt quá `4,75 V` (không Brownout). |

### 1.3. Bằng chứng & danh sách vị trí cập nhật trước 18:00 ngày 22/12

- **Ảnh minh chứng bắt buộc (gửi dạng HD/File cho Hôn & Sơn):**
  1. `anh_usb_tester_idle.jpg`: chụp rõ màn hình USB tester ở **Mức 1 (Idle)**.
  2. `anh_usb_tester_active.jpg`: chụp rõ màn hình USB tester ở **Mức 2 (Active Inference)** cùng bo đang chạy.
- **Nếu có số đo thật trước 12:00 ngày 22/12, Hoàng Cao Sơn & Trần Hoàng Hôn cập nhật đồng bộ đúng 7 vị trí sau trước khi xuất PDF lượt cuối lúc 18:00:**
  1. **Báo cáo Mục 4.1** *(môi trường đo đạc)*: đổi cụm *"riêng dòng tiêu thụ (mA) chưa đo..."* thành model USB tester đã dùng và điều kiện đo (`5V`).
  2. **Báo cáo Mục 4.3.1 & Bảng 4.2** *(cột `Dòng (mA)` dòng `ROI Classifier 11 lớp INT8`)*: điền rõ dạng `Idle: X mA / Active: Y mA (5V)` *(giữ `Chưa đo` cho `SSD Full INT8` nếu chỉ đo bản ROI chính)*.
  3. **Báo cáo Mục 4.3.2**: thay câu *"Dòng tiêu thụ (mA) hiện chưa được đo..."* bằng số đo `Idle / Active / Peak`, công suất `W` và năng lượng suy luận `E = P_act × 0,3017 s (mJ/khung)`.
  4. **Báo cáo Mục 5.1**: bỏ dòng liệt kê hạn chế *"chưa đo dòng tiêu thụ (mA)"*.
  5. **Slide 11** *(mặt slide & Speaker Notes)*: thay `"chưa đo mA"` bằng số đo `Idle / Active (mA)` ngắn gọn.
  6. **Slide 13** *(mặt slide & Speaker Notes)*: bỏ `"chưa đo mA"` ở mục hạn chế và hướng phát triển.
  7. Đồng bộ lại vào `Nộp đồ án cuối kỳ/01 Quyển/` và `02 Trình bày/Slide/` ở Bước 5.

---

## 2. Phương án B — Nếu KHÔNG mượn được USB tester (Chốt kịch bản vấn đáp)

Giữ nguyên khai báo trung thực **"Chưa đo (do thiếu đồng hồ USB tester)"** xuyên suốt Báo cáo Word và Slide 11, 13. Tuy nhiên, **Vũ Văn Duy** (chính) và **Hoàng Cao Sơn** (phối hợp) nắm vững toàn bộ cơ sở kỹ thuật từ **ESP32-S3 Series Datasheet v2.2** (Tài liệu tham khảo `[8]`, Bảng 5-7 đến 5-10, tr. 66–68) và sơ đồ phần cứng thực tế của nhóm để trả lời thuyết phục Hội đồng.

### 2.1. Phân rã dòng điện ước tính theo Datasheet & sơ đồ mạch thật của Nhóm 007

> **Điểm mấu chốt cần nhấn mạnh:** Hệ thống của Nhóm 007 chạy **100% ngoại tuyến (offline)**, **tắt hoàn toàn Wi-Fi và Bluetooth LE** (không khởi tạo RF — tránh hẳn dòng xung TX `283–340 mA` ở Bảng 5-7/5-8 Datasheet). Vi điều khiển vận hành ở chế độ **Modem-sleep @ 240 MHz** (`CONFIG_ESP_DEFAULT_CPU_FREQ_MHZ_240=y`).

| Thành phần mạch | Chế độ hoạt động | Dòng ước tính | Nguồn cơ sở |
| :--- | :--- | :---: | :--- |
| **ESP32-S3 (Modem-sleep, 240 MHz, Wi-Fi/BLE tắt)** | • `WAITI` (2 nhân nghỉ, ngoại vi tắt/bật)<br>• `1 nhân chạy lệnh vector 128-bit (ESP-NN)`, 1 nhân nghỉ<br>• `2 nhân chạy lệnh 128-bit` | • **32,9 – 47,6 mA**<br>• **72,4 – 87,9 mA**<br>• **91,7 – 107,9 mA** | **ESP32-S3 Datasheet v2.2**, Bảng 5-9 (tr. 67–68, đo tại `3,3 V`) `[8]` |
| **Octal PSRAM 8 MB + Flash 16 MB QIO + mạch nền bo** *(USB-UART, LED nguồn, LDO quiescent)* | Đọc/ghi tensor arena (`396,6 KB`) trên PSRAM & nạp trọng số từ Flash | **~15 – 35 mA** | Datasheet `[8]` chú thích Bảng 5-9 (Flash SPI ~10 mA + Octal PSRAM) |
| **Camera `OV3660`** | Chụp liên tục `QVGA RGB565` (đối lập trạng thái không khởi tạo `~0 mA`) | **~40 – 90 mA** | Đặc tính cảm biến CMOS `OV3660` ở chế độ streaming |
| **OLED 1.3" `SH1106` (`128×64` đơn sắc)** | Hiển thị màn chờ ít pixel sáng vs. màn cảnh báo có icon `32×32` | **~5 – 15 mA** | Tài liệu kỹ thuật module OLED `SH1106` cấp `3,3 V` |
| **LED đỏ 5 mm (`GPIO21` + trở `220–330 Ω`)** | Sáng khi cảnh báo (`(3,3 − 2,0) V / 220–330 Ω`) / tắt | **~4 – 6 mA** *(0 mA khi tắt)* | Định luật Ohm theo sơ đồ mạch Mục 3.2 |
| **Buzzer thụ động `5V` (`16 Ω`) + trở `100 Ω` + `S8050`** | PWM `2,2–2,7 kHz`, duty `50%` trong `80–120 ms` | Đỉnh dẫn **~41 mA**; trung bình lúc kêu **~20 – 25 mA** *(0 mA khi im/Mute)* | Tính theo mạch thật: `(5 − 0,2) V / (16 + 100) Ω ≈ 41 mA` |

#### Tổng hợp dòng trên đường USB `5V` *(LDO tuyến tính `5V → 3,3V` có `I_5V ≈ I_3.3V_tổng + I_nhánh_5V`)*:

- **Trạng thái Idle (bật bo + OLED, không camera/AI):** ước tính **~60 – 110 mA @ 5V** (**~0,30 – 0,55 W**).
- **Trạng thái Active (Camera `OV3660` + suy luận `ROI INT8` + OLED, không còi):** ước tính **~180 – 280 mA @ 5V** (**~0,90 – 1,40 W**).
- **Trạng thái Peak cảnh báo (Active + LED đỏ + Buzzer 3 bíp):** ước tính **~210 – 330 mA @ 5V** (**~1,05 – 1,65 W**) trong thời đoạn ngắn `~320 ms` (tụ hóa `470 µF / 16V` mắc song song `5V–GND` bù xung dòng tức thời để tránh sụt áp Brownout).
- **Đối chiếu nhất quán với Báo cáo:** Mức ước tính **~1 – 2 W** khớp hoàn toàn với Mục 2.1 và Bảng 4.7 của Báo cáo (thấp hơn **5–8 lần** so với máy tính nhúng Jetson Nano `5–10 W`), đồng thời cho thấy bộ nguồn `5V/2A` (`10 W`) có hệ số dự phòng rất lớn. Với pin dự phòng `10.000 mAh` (`3,7 V ≈ 37 Wh`, hiệu suất tăng áp ~80% → ~`29,6 Wh` hữu ích), thiết bị ước tính hoạt động liên tục được khoảng **18 – 25 giờ** ở tải Active `~1,2–1,5 W`.

---

### 2.2. Bộ 5 câu hỏi vấn đáp tủ về năng lượng & dòng điện (Duy + Sơn chuẩn bị)

| STT | Câu hỏi dự kiến từ Giảng viên | Người trả lời | Câu trả lời mẫu ngắn gọn, đúng trọng tâm |
| :-: | :--- | :---: | :--- |
| **1** | *Tại sao Bảng 4.2 ghi dòng tiêu thụ `(mA)` là "Chưa đo"? Nhóm có ước tính và phân biệt được dòng lúc idle và lúc chạy suy luận không?* | **Vũ Văn Duy** | *"Thưa thầy, nhóm chưa trang bị đồng hồ USB tester nên khai báo trung thực là chưa đo trực tiếp, không tự điền số ước đoán vào bảng đo thật. Tuy nhiên nhóm đã đối chiếu Datasheet ESP32-S3 v2.2 (Bảng 5-9) và mạch thực tế: vì hệ thống chạy hoàn toàn offline, tắt Wi-Fi/BLE, nên ở 240 MHz riêng lõi chip ở trạng thái nghỉ `WAITI` chỉ khoảng `32,9–47,6 mA`, còn khi chạy lệnh vector 128-bit của ESP-NN tăng lên `72,4–107,9 mA`. Cộng thêm Octal PSRAM, mạch nền bo và màn OLED (chưa bật camera), dòng **idle** trên cổng 5V ước khoảng `60–110 mA` (`~0,3–0,55 W`). Khi bật camera OV3660 và chạy suy luận INT8 liên tục (**active**), dòng tăng lên khoảng `180–280 mA` (`~0,9–1,4 W`), và khi phát còi buzzer PWM + LED (**peak**) tăng thêm khoảng `25–45 mA` trong nhịp ngắn `80–120 ms`."* |
| **2** | *Nếu có thiết bị đo (USB tester hoặc đồng hồ vạn năng), các bạn đo bằng cách nào để chứng minh sự khác biệt giữa idle và chạy model?* | **Vũ Văn Duy** | *"Thưa thầy, em sẽ cắm **nối tiếp** USB tester giữa nguồn `5V/2A` và cổng USB-C của bo (hoặc mắc nối tiếp đồng hồ vạn năng trên dây `+5V` ở thang `DCA`), đo tách biệt 3 chế độ, mỗi chế độ chờ ổn định 30–60 giây: (1) chế độ nền chỉ bật bo và OLED (`peripherals_test`, chưa khởi tạo camera/AI), (2) chế độ suy luận liên tục camera + ROI INT8 (`traffic_sign_alert` đang bấm `Mute`), và (3) đỉnh dòng khi kích hoạt cảnh báo Buzzer + LED. Khi báo cáo sẽ ghi đủ cả 2 mức `Idle` và `Active` kèm độ phân giải của đồng hồ chứ không ghi một con số đơn lẻ."* |
| **3** | *Việc nén mô hình từ FP32 xuống INT8 có làm giảm dòng điện hay năng lượng tiêu thụ không?* | **Hoàng Cao Sơn** *(Duy bổ sung)* | *"Thưa thầy, xét **dòng tức thời** (`mA`), cả FP32 lẫn INT8 đều kéo CPU ESP32-S3 chạy ở 240 MHz nên công suất tức thời (`W`) chênh nhau không lớn (INT8 thậm chí kích hoạt tập lệnh vector 128-bit). Nhưng xét **năng lượng tiêu thụ trên mỗi khung hình suy luận** (`E = P × t`), do INT8 chạy `Invoke()` nhanh hơn FP32 **16,7 lần** (`283,7 ms` so với `4.745,5 ms`), nên năng lượng cần để nhận diện một biển báo giảm tương ứng khoảng **15–17 lần**. Nếu dùng thêm bản tối ưu bổ sung Student KD (`40,2 ms`, chạy trên SRAM nội không phải truy cập PSRAM liên tục) thì năng lượng mỗi khung còn giảm sâu hơn và CPU có thời gian nhàn rỗi để vào chế độ ngủ tiết kiệm điện (`Light-sleep ~240 µA`)."* |
| **4** | *Tại sao trên mạch phải gắn thêm tụ hóa `470 µF` và dùng transistor `S8050` cho còi Buzzer?* | **Vũ Văn Duy / Trần Hoàng Hôn** | *"Thưa thầy, chân GPIO của ESP32-S3 chỉ xuất `3,3 V` và dòng hạn chế, trong khi còi thụ động `16 Ω` dùng nguồn `5V` có dòng đỉnh khoảng `41 mA` (qua trở hạn dòng `100 Ω`), nên cần transistor `S8050` làm khóa đóng cắt và cách ly dòng khỏi chân GPIO. Tụ hóa `470 µF / 16V` mắc sát đường `5V–GND` đóng vai trò bể tích điện bù xung dòng tức thời khi camera chụp đồng thời với lúc còi Buzzer phát xung PWM, giúp điện áp `3,3 V` sau LDO không tụt xuống ngưỡng Brownout Detector gây reset bo."* |
| **5** | *Gắn lên xe máy dùng sạc dự phòng `10.000 mAh` thì chạy được bao lâu? Có nóng quá không?* | **Vũ Văn Duy** | *"Thưa thầy, với công suất tải Active ước tính khoảng `1–1,5 W` ở cổng `5V`, một pin dự phòng `10.000 mAh` (`~37 Wh`, hiệu suất chuyển đổi ~80% còn `~29,6 Wh`) có thể cấp nguồn liên tục ước tính trên `18–25 giờ`, dư cho nhiều ngày đi lại. Về nhiệt độ, nhóm đã chạy soak test liên tục 30 phút không tản nhiệt ngoài: cảm biến nhiệt độ bên trong chip ESP32-S3 ổn định ở `42,8–45,8 °C` với bản ROI INT8 (và `38,8–39,8 °C` với bản SSD INT8), rất xa ngưỡng giới hạn hoạt động `85–125 °C` của chip và không ghi nhận bất kỳ lỗi hay reset nào."* |

---

## 3. Tin nhắn mẫu gửi nhanh cho Vũ Văn Duy & Hoàng Cao Sơn (copy-paste)

> Duy & Sơn ơi, anh đã soạn xong hướng dẫn **Bước 6** (đo dòng `mA` + bộ câu hỏi vấn đáp năng lượng lấy số trực tiếp từ Datasheet ESP32-S3 v2.2) tại file `05_firmware_esp32s3/huong_dan_do_dong_va_van_dap_buoc6.md` và cập nhật thêm nhắc bài vào Speaker Note Slide 11 rồi nhé!
>
> Trưa mai (**trước 12:00 ngày 22/12**) Duy chốt giúp anh 1 trong 2 phương án:
> - **Phương án A (nếu mượn được USB tester hoặc đồng hồ vạn năng):** đo nhanh 2 mức tách biệt **(1) Idle** (bo + OLED, không camera/AI — dùng `peripherals_test`) và **(2) Active** (camera + ROI INT8 + OLED — dùng `traffic_sign_alert` bật `Mute`, chờ 30–60s) + chụp 2 ảnh đồng hồ gửi anh & Sơn điền vào Bảng 4.2 trước 18:00.
> - **Phương án B (nếu không mượn được):** giữ nguyên khai báo trung thực `Chưa đo`, Duy và Sơn xem kỹ **Mục 2.1 & 2.2** trong file trên để trả lời mạch lạc câu hỏi phân biệt `Idle` vs `Active` vs `Peak` và ý *"INT8 giảm năng lượng/khung ~16,7 lần"* (câu thầy hỏi rất kỹ Nhóm 8 ở Buổi 8).
