# Kế hoạch công việc còn lại — Vũ Văn Duy (`26410031`)

- **Vai trò:** Phần cứng, firmware `ESP32-S3-CAM N16R8` (`05_firmware_esp32s3/`) và thực nghiệm bo thật / demo.
- **Thời gian thực hiện:** `08/12/2026` → `16/12/2026` (Bảo vệ Đợt 1).
- **Trạng thái hiện tại (08/12):**
  - Đã xong `[D5]` và `[D6]` (PR #17, log `04/12`): nạp `SSD INT8` (`1,85 MB`) trên `ESP32-S3-CAM N16R8 + OV3660`, đo `Arena 657 KB` (PSRAM), `Invoke 719 ms`, Pipeline B `767 ms` (`1,3 FPS`), soak test 30 phút đạt `180` mốc, `0` lỗi, `0` reset, `38,8–39,8 °C`, PSRAM trống `7.142 KB`; đã chốt `CE340_SOAK_CFG = 1` (Phương án B: QVGA + ROI 160).
  - **Còn thiếu & chờ chuyển sang Tuần 8:** chưa có **USB tester** để đo dòng tiêu thụ (`mA`), chưa có model **ROI Classifier 11 lớp INT8** từ Sơn (`[S8]`) để đo `[D8]-2` (kỳ vọng Arena vừa SRAM 512 KB, `< 150 ms`, `>= 5 FPS`), và chưa hoàn thiện giá đỡ/hộp bảo vệ + video demo 1–2 phút (`[D8]-3`).

---

## 1. Danh sách công việc còn lại

> **Làm NGAY (`08–10/12`, KHÔNG chờ ai):** Chuẩn bị **USB tester**, rà dây breadboard, build sạch baseline 10 lớp + host tests, đo bù `mA` cho `SSD INT8` (`[D6]`) và chuẩn bị khung/hộp bảo vệ demo. Chỉ khâu nạp & đo model ROI 11 lớp mới phải chờ Sơn (`[S8]`).

| Ưu tiên | Mã CV | Hạn chót | Đầu việc chi tiết | Cần chờ ai không? | Ai đang chờ mình? | Sản phẩm & Tiêu chí hoàn thành (DoD) |
| :-: | :---: | :---: | :--- | :--- | :--- | :--- |
| **P0** | `[D8]-1` | **09–10/12** | Chuẩn bị **USB tester**, rà phần cứng & build sạch baseline 10 lớp | **Không chờ ai — làm ngay** (phần cứng, firmware 10 lớp & `SSD INT8` đã có sẵn) | **Hôn & Sơn** (chờ số đo bù `mA` cho bản `SSD INT8` ở `[D6]` để đóng cột thiếu Bảng 4.2) | Có **USB tester** đo dòng `mA` (đo bù nhanh `mA` cho `SSD INT8` đang sẵn trên bo). Kiểm tra dây breadboard (`OV3660`, `OLED 0x3C`, LED GPIO21, Buzzer + S8050 GPIO14, nút Mute GPIO47, tụ `470 µF`, microSD). Build sạch `traffic_sign_alert` và pass host tests (`test_logic.cpp`, `test_model_output.cpp`, `sim_run.cpp`). Kiểm tra `kFrame` / `kRoiSide` trong `traffic_sign_alert/src/main.cpp` (so sánh `FRAMESIZE_VGA` hiện tại với phương án B `FRAMESIZE_QVGA`). |
| **P0** | `[D8]-2` | **10–13/12** | Nạp **ROI Classifier 11 lớp INT8**, đo hiệu năng + **dòng `mA`** & **soak test 30 phút** | **Có — CHỜ SƠN** (`[S8]`, gián tiếp chờ **Trung** `[T9]-1`) giao `traffic_sign_model_int8.h` (`[1, 11]`, hạn chậm nhất `12/12`). *(Trong lúc chờ, Duy tự hiệu chỉnh trước `frame_quality.h` trên bàn)*. | **Sơn** (chốt Pareto & xác minh bo) & **Hôn** (điền Bảng 4.2 Báo cáo & Slide 11) | Đặt file `.h` vào `04_tinyml_optimization/traffic_sign_model_int8.h` và **build sạch (`-t clean`)** `mock_inference_test` + `traffic_sign_alert`. Đo đủ 4 phương án A/B/C/C2: Arena (kiểm tra vừa **SRAM nội 512 KB** không), `Invoke()` (ms), FPS, RAM/PSRAM, nhiệt độ và **`mA`** trên USB tester. Nếu đạt ổn định (`< 150 ms`, `>= 5 FPS`), chạy **soak 30 phút** (`-e soak`), xuất `bench_roi_cls.csv` + `bench_report.py`. |
| **P1** | `[D8]-2` | **11–12/12** *(Cổng kỹ thuật)* | Kiểm thử `traffic_sign_alert` & chốt cấu hình chạy demo | **Có — chờ Sơn** (file `.h` 11 lớp) và phối hợp **Trung + Khang + Hôn** tại cổng `12/12` để tự chốt bật hay bỏ `esp32s3_auto_roi` *(không chờ thầy)* | Cả nhóm (khóa cấu hình firmware demo bảo vệ) | Xác nhận `CSV,model,...,classifier`, `CSV,i2c,0,0x3C`, `CSV,sensor,OV3660`. Hiệu chỉnh `dark_below`/`flat_below` (`frame_quality.h`) và `min_score`/`confirm_frames` (`alert_policy.h`) theo thực tế bàn test. Chỉ bật `esp32s3_auto_roi` nếu qua cổng `12/12`; không thì khóa demo ROI vùng quan sát kiểm soát + lấy log `CSV,alert`. |
| **P1** | `[D8]-3` | **13–14/12** | Hoàn thiện giá đỡ/hộp bảo vệ demo, test cảnh báo bàn & quay **video demo 1–2 phút** | **Một phần:**<br>- Làm hộp/giá đỡ cơ khí, cố định dây, nguồn `5V/2A`: **Không chờ ai** (làm trước từ `10–12/12`)<br>- Test chốt `CSV,alert`, chụp OLED thật & quay video demo: **Chờ xong `[D8]-2`**, chờ **Khang** gửi bộ mẫu đại diện (`[K5]-3`, `13/12`) & phối hợp **Hôn** | **Hôn** (lấy ảnh/video/log chèn Báo cáo mục `P206`, Slide 12 & làm video dự phòng khi bảo vệ) | Lắp gọn bo + breadboard/hộp (nguồn `5V/2A` ổn định; chỉ quay ngoài trời khô nếu an toàn). Chạy kịch bản video/biển mẫu trên bàn, xuất log `CSV,alert` đếm đúng/nhầm/sót (làm bằng chứng thực nghiệm chính), test nút Mute & `CAMERA BI CHE`. Chụp ảnh nguyên mẫu mạch/hộp, ảnh OLED hiển thị icon biển, ảnh USB tester đọc `mA` và quay **video demo 1–2 phút**. |
| **P0** | `[D8]-4` | **14–15/12** | Diễn tập demo, đóng gói firmware dự phòng & sẵn sàng bảo vệ | **Có — chờ cả nhóm** có mặt diễn tập chung sau khi xong phần cứng & Slide (`14–15/12`) | Buổi bảo vệ (đợt `16/12`, `23/12` hoặc `30/12` theo đăng ký) | Lưu bản `.bin` / source firmware sạch đã chạy đạt làm fallback; viết hướng dẫn nạp nhanh; diễn tập trọn vẹn từ cấp nguồn → phát hiện → OLED/LED/còi cho buổi bảo vệ. |

---

## 2. Lịch thực hiện theo ngày

- **Thứ Tư `09/12`:** Nhận hoặc mua/mượn ngay **USB tester**; tham dự buổi học MS Teams nghe cách trình bày báo cáo/slide. Tối kiểm tra lại mạch breadboard, microSD và build sạch baseline `traffic_sign_alert` + host tests. Nếu có USB tester ngay, chạy đo bù dòng `mA` cho bản `SSD INT8` (`-e soak` rút gọn hoặc `run1`) để điền ô thiếu của `[D6]`.
- **Thứ Năm `10/12`:** Chuẩn bị sẵn môi trường `pio.sh` sạch và kịch bản test bàn; thử sẵn chụp ảnh qua màn hình / biển in với camera `OV3660` để chọn góc đặt camera & độ sáng phòng giảm chói; hiệu chỉnh `frame_quality.h` (`brightness`, `sharpness` khi che tay vs bình thường).
- **Thứ Sáu `11/12`:** Sẵn sàng nạp thử bản `.h` đầu tiên của **ROI Classifier 11 lớp INT8** ngay khi Sơn xuất xong; kiểm tra `AllocateTensors()` (SRAM vs PSRAM), `CSV,model` và chạy `mock_inference_test`.
- **Thứ Bảy `12/12`:** Chốt **Cổng kỹ thuật `12/12`** cùng Trung, Sơn, Hôn; hoàn tất đo `mock_inference_test` (A/B/C/C2, FPS, Latency, Arena, RAM, `mA`) cho bản ROI Classifier INT8 cuối cùng; nếu đạt `< 150 ms` trên bàn, nạp `traffic_sign_alert` kiểm tra toàn bộ OLED + LED + Buzzer + nút Mute.
- **Chủ Nhật `13/12`:** Chạy **soak test 30 phút** (`-e soak`) với cấu hình ổn định của ROI Classifier 11 lớp INT8; dùng `bench_report.py` xuất bảng & biểu đồ gửi Sơn/Hôn; lắp hoàn chỉnh giá đỡ/hộp bảo vệ demo; quay video kiểm thử bàn test & xuất log `CSV,alert`.
- **Thứ Hai `14/12`:** Chụp ảnh đẹp nguyên mẫu mạch/OLED/USB tester và chốt **video demo 1–2 phút** gửi Hôn chèn vào Báo cáo (`P206`) & làm video dự phòng khi thuyết trình; diễn tập cùng cả nhóm.
- **Thứ Ba `15/12`:** Đẩy PR log CSV/Markdown/báo cáo `bench_report.py` và các chỉnh sửa firmware sạch (nếu có) lên `main`; lưu riêng file `.h` cuối + binary dự phòng ngoài Git; kiểm tra lại toàn bộ mạch trước ngày bảo vệ.
- **Thứ Tư `16/12`:** Trực tiếp điều khiển & demo phần cứng `ESP32-S3-CAM` + OLED/LED/Buzzer tại buổi bảo vệ Đợt 1 (mang theo cáp USB dự phòng, sạc dự phòng `5V/2A`, ảnh/biển mẫu in sẵn và video demo 1–2 phút).

---

## 3. Lệnh Build, Nạp & Kiểm thử chuẩn trong repo

```bash
# LƯU Ý BẮT BUỘC: Mỗi lần thêm hoặc thay file 04_tinyml_optimization/traffic_sign_model_int8.h
# phải chạy "-t clean" để PlatformIO nhận header mới qua __has_include!

# 1. Đo benchmark (mock_inference_test) với model thật
./05_firmware_esp32s3/pio.sh mock_inference_test run -t clean
./05_firmware_esp32s3/pio.sh mock_inference_test run -t upload
./05_firmware_esp32s3/pio.sh mock_inference_test device monitor | tee bench_roi_log.txt

# 2. Chạy Soak Test 30 phút (phương án B mặc định CE340_SOAK_CFG=1)
./05_firmware_esp32s3/pio.sh mock_inference_test run -e soak -t upload

# 3. Xuất bảng Markdown & biểu đồ cho Báo cáo từ bench.csv hoặc bench_roi_log.txt
python 05_firmware_esp32s3/tools/bench_report.py bench_roi_log.txt \
  -o 05_firmware_esp32s3/mock_inference_test/results/d8_roi_cls_report.md \
  --charts 05_firmware_esp32s3/mock_inference_test/results/charts_d8/

# 4. Build & nạp firmware demo cảnh báo (traffic_sign_alert)
./05_firmware_esp32s3/pio.sh traffic_sign_alert run -t clean
./05_firmware_esp32s3/pio.sh traffic_sign_alert run -t upload
./05_firmware_esp32s3/pio.sh traffic_sign_alert device monitor | tee alert_demo_log.txt

# 5. Chạy host tests kiểm tra logic chống báo nhầm & decoder [1, 11]
g++ -std=c++17 -I05_firmware_esp32s3/traffic_sign_alert/src 05_firmware_esp32s3/traffic_sign_alert/host_tests/test_logic.cpp -o test_logic && ./test_logic
g++ -std=c++17 -O2 -I05_firmware_esp32s3/traffic_sign_alert/src 05_firmware_esp32s3/traffic_sign_alert/host_tests/test_model_output.cpp -o test_model_output && ./test_model_output
```

- [ ] Có USB tester và đo đủ dòng `mA` (đóng cột thiếu của `[D6]` và `[D8]`).
- [ ] Nạp và đo đủ `mock_inference_test` (Arena, Latency, FPS, RAM, `mA`) cho ROI Classifier 11 lớp INT8.
- [ ] Chạy soak 30 phút ổn định (`0` lỗi/reset) và xuất bảng/biểu đồ bằng `bench_report.py`.
- [ ] Firmware `traffic_sign_alert` chạy ổn định với OLED `0x3C`, LED, Buzzer, Mute, chống che camera & log `CSV,alert`.
- [ ] Hoàn thiện giá đỡ/hộp bảo vệ bàn, bộ ảnh thực tế và **video demo 1–2 phút** trước `14/12`.
