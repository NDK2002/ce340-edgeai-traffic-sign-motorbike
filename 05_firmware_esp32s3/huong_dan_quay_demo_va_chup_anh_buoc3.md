# HƯỚNG DẪN THỰC HIỆN BƯỚC 3 — QUAY VIDEO DEMO & CHỤP ẢNH PHẦN CỨNG THẬT

- **Phụ trách chính:** Vũ Văn Duy (`26410031`)
- **Phối hợp duyệt & ghép báo cáo/slide:** Trần Hoàng Hôn (`26410046`)
- **Hạn bàn giao:** **12:00 trưa 22/12/2026**
- **Lưu ý:** Mục **3.3 (xác nhận mốc nhiệt độ trên Slide 11 & Báo cáo)** đã được đối chiếu xong trực tiếp từ log gốc (`bench_2026-12-04_ssd_soak30m_report.md`: **38,8–39,8 °C**; `bench_roi11_soak30m_report.md`: **42,8–45,8 °C**) và đã cập nhật đồng nhất vào Word + Slide 11. Duy chỉ cần hoàn thành **Video Demo** và **2–3 ảnh chụp phần cứng thật** (cộng thêm đo `mA` ở Bước 6 nếu mượn được USB tester).

---

## 1. Kiểm tra nhanh trước khi bấm máy (5 phút)

1. **Xác nhận đúng firmware & model ROI INT8 chính (`0,99 MB`, `128×128`):**
   ```bash
   python3 05_firmware_esp32s3/tools/d8_roi_preflight.py
   ```
   - Đảm bảo bản nạp trên bo là `traffic_sign_alert` (`esp32s3_qvga`) với mô hình ROI INT8 chính (`SHA-256 .h: 6a44f2c9...`).
2. **Dọn bàn & tắt thông báo laptop:** đặt bo `ESP32-S3-CAM N16R8 + OV3660 + OLED SH1106 + LED + Buzzer + nút Mute` ngay ngắn trước màn hình (cách ~15 cm như lượt đo 12/12), bật sáng màn hình đủ rõ và không bị đèn trần chiếu lóa.
3. **Test nhanh 1 vòng `demo_playlist_1vong.csv` + nút Mute + che tay camera:**
   - Nếu có dùng `screen_bench.py` (macOS/Python 3.11):
     ```bash
     ~/ce340-viewer-venv/bin/python 05_firmware_esp32s3/traffic_sign_alert/tools/screen_bench.py calibrate --port <cổng> --out /tmp/calib_demo
     ~/ce340-viewer-venv/bin/python 05_firmware_esp32s3/traffic_sign_alert/tools/screen_bench.py run --port <cổng> --out /tmp/demo_check \
       --samples 05_firmware_esp32s3/traffic_sign_alert/demo/demo_playlist_1vong.csv \
       --images <thư_mục_ce340_k5_3_demo_bench>/images \
       --box <x1,y1,x2,y2> --hold 5 --gap 2 --label
     ```
   - Hoặc ghi log Serial song song khi demo thủ công:
     ```bash
     python3 05_firmware_esp32s3/traffic_sign_alert/tools/serial_log_recorder.py --port <cổng>
     ```
   - **Thử trước nhánh che tay (`CAMERA BI CHE`):** lấy tay che kín ống kính `OV3660` ≥ 3 giây xem OLED có lên `"CAMERA BI CHE"` và LED sáng liên tục không. Nếu có → giữ trong video; nếu chưa kích hoạt được do ánh sáng lọt → bỏ qua đoạn che tay, không nói quá.

---

## 2. Kịch bản quay Video Demo dự phòng (`2:30 – 2:50`, MP4 1080p, ~30–80 MB)

- **Tên file chốt:** `Demo_CE340_Nhom007.mp4`
- **Góc quay điện thoại:** Quay ngang (`16:9`), lấy rõ đồng thời **bộ mạch ESP32-S3 + OLED + LED** và **ảnh biển báo trên màn hình/giấy in**; giữ âm lượng điện thoại đủ gần để nghe rõ tiếng còi **Buzzer**.

| Mốc thời gian | Phân cảnh | Thao tác cần quay | Dấu hiệu cần thấy/nghe rõ |
| :---: | :--- | :--- | :--- |
| **0:00 – 0:25** | **1. Cận cảnh phần cứng** | Lia chậm toàn bộ mạch: `ESP32-S3-CAM N16R8`, camera `OV3660`, `OLED SH1106`, `LED đỏ`, `Buzzer + S8050`, nút `Mute`, tụ `470 µF`. Nói ngắn 1 câu bối cảnh bàn test ROI có kiểm soát. | Thấy rõ dây nối gọn gàng, OLED đang ở màn chờ (`DANG QUAN SAT` / FPS). |
| **0:25 – 1:45** | **2. Nhận diện thành công + HMI + Mute** | Chiếu lần lượt các biển đại diện trong `demo_playlist_1vong.csv`:<br>• `E01` (`P.102` Cấm đi ngược chiều)<br>• `E02` (`P.123b` Cấm rẽ phải) hoặc `E03` (`P.124a` Cấm quay đầu)<br>• `E08` (`P.127` Tốc độ 60) + `E06` (`P.127` Tốc độ 40)<br>• `E09` (`W.245` Đi chậm)<br>• 1 mẫu nền `N07` (biển tam giác vàng ngoài 10 lớp → không báo)<br>• **Bấm nút `Mute` (`GPIO47`)** rồi chiếu lại 1 biển cấm (ví dụ `E01` sau >10 s).<br>*(Nếu test trước đạt: che kín camera ≥ 3 s quay `CAMERA BI CHE`.)* | • OLED hiện đúng icon `32×32` + mã QCVN, biển tốc độ được nhớ ở màn chờ.<br>• LED đỏ nháy + nghe rõ tiếng còi Buzzer (3 bíp mức Cao / 1 bíp Trung bình).<br>• Mẫu nền im lặng.<br>• Sau khi bấm `Mute`: OLED + LED vẫn báo, còi tắt tiếng (`COI TAT`). |
| **1:45 – 2:25** | **3. Ca thất bại / báo nhầm (trung thực)** | Chiếu **1–2 ca lỗi thật** của mô hình, ví dụ:<br>• Mẫu `K02` (`toc_do_50` bị đọc nhầm `toc_do_40`) hoặc biển `60` nền xanh đọc nhầm `50`<br>• Hoặc 10–15 s clip đường phố tốc độ 1× (`demo_pvd_framed.mp4`) cho thấy biển lướt nhanh nên không kích hoạt cảnh báo.<br>Giải thích ngắn 1–2 câu: ảnh nén `128×128` + PTQ INT8 dễ nhầm chữ số `40/50/60`, và ở `3,3 FPS` biển chạy tốc độ thực chưa đủ 3 khung liên tiếp trong ô ROI cố định. | Thể hiện sự khách quan, trung thực kỹ thuật — khớp 100% phần Hạn chế trong Báo cáo & Slide 13. |
| **2:25 – 2:45** | **4. Quay nhanh Serial Monitor** | Quay cận màn hình Terminal/Serial log đang chạy hoặc log vừa ghi xong. | Thấy rõ dòng `CSV,model` (ROI INT8 `0,99 MB`), `CSV,status` (`~3,2–3,3 FPS`, `~284–295 ms`), `CSV,alert` (xác nhận 3 khung). |

---

## 3. Bộ ảnh chụp phần cứng thật cần gửi (2–3 ảnh JPG/PNG sắc nét, không rung mờ)

Chụp bằng điện thoại ở chế độ thường (tắt filter, đủ sáng, giữ chắc tay, ưu tiên ảnh ngang `4:3` hoặc `16:9` để dễ chèn vào Word & Slide 7):

1. **`anh_mach_toan_canh.jpg` (Bắt buộc):** Toàn cảnh bộ mạch `ESP32-S3-CAM N16R8 + OV3660 + OLED SH1106 + LED + Buzzer + nút Mute + tụ 470 µF` trên breadboard/giá đỡ (thấy rõ bố cục thực tế).
2. **`anh_oled_led_can_canh.jpg` (Bắt buộc):** Cận cảnh màn hình **OLED SH1106** đang hiển thị rõ biểu tượng một biển báo (ví dụ `P.102` hoặc `P.127 60`) kèm **đèn LED đỏ đang sáng**. *(Mẹo: giảm nhẹ độ sáng phòng hoặc lấy nét thẳng vào OLED để chữ không bị cháy sáng.)*
3. **`anh_serial_hoac_bantest.jpg` (Khuyến khích):** Toàn cảnh góc bàn test lúc bo đang chiếu trước biển mẫu + cửa sổ Serial Monitor hiện dòng `CSV,alert` / `CSV,status`.

---

## 4. Nơi nộp file bàn giao (trước 12:00 trưa 22/12/2026)

- **Video:** Đổi tên đúng `Demo_CE340_Nhom007.mp4`, tải lên Google Drive nhóm và chép vào:
  `Nộp đồ án cuối kỳ/03 Sản phẩm/03 Video demo/Demo_CE340_Nhom007.mp4`
- **Ảnh phần cứng:** Gửi ảnh gốc (không nén qua chế độ ảnh thường của Zalo — chọn gửi dạng **HD / File**) lên Drive hoặc cho Hôn để chép vào `06_reports_slides/figures/` và ghép vào **Mục 4.3.2 Báo cáo** + **Slide 7** ở Bước 5.
- **Nếu mượn được USB tester (Bước 6):** Chụp thêm 1 ảnh đồng hồ USB tester lúc đang chạy suy luận + gửi 2 số đo (`Idle mA` và `Active mA`) trước 12:00 ngày 22/12.

---

## 5. Tin nhắn mẫu gửi nhanh cho Vũ Văn Duy (copy-paste)

> Duy ơi, anh đã xong Bước 1 & 2 (lọc báo cáo/slide, chèn sơ đồ nối dây, thêm Slide 20) và đã đối chiếu lại log soak test nhiệt độ (`SSD: 38,8–39,8 °C`, `ROI INT8: 42,8–45,8 °C`) chốt luôn vào Word + Slide 11 rồi (xong Mục 3.3).
>
> Trưa mai (**trước 12:00 ngày 22/12**) Duy chốt giúp anh **Bước 3** để chiều anh ghép vào Word/Slide và xuất PDF bản cuối nhé:
> 1. **1 video demo dự phòng `Demo_CE340_Nhom007.mp4`** (2–3 phút, ngang 1080p, quay có tiếng buzzer): 0:00–0:25 cận mạch thật; 0:25–1:45 demo vài biển `demo_playlist_1vong.csv` (`P.102`, `P.123b/P.124a`, `P.127 60/40`, `W.245`, 1 nền) + bấm test nút `Mute` (có thể thêm che tay `CAMERA BI CHE` nếu test trước ăn); 1:45–2:25 quay thẳng 1–2 ca lỗi thật (`K02` 50→40 hoặc clip đường phố 1×); 2:25–2:45 quay nhanh Serial log hiện `~284–295 ms / ~3,3 FPS`.
> 2. **2–3 ảnh chụp thật gửi dạng File/HD:** (a) toàn cảnh mạch lắp hoàn chỉnh, (b) cận cảnh OLED đang hiện icon biển + LED đỏ sáng, (c) ảnh bàn test/Serial (nếu tiện).
> 3. **(Nếu mượn được USB tester trước 12:00):** đo giúp anh dòng `idle` và `inference (mA)`, còn không thì giữ nguyên `Chưa đo` như hiện tại.
>
> Kịch bản và lệnh chi tiết anh đã gom sẵn trong file `05_firmware_esp32s3/huong_dan_quay_demo_va_chup_anh_buoc3.md` trên repo rồi nhé!
