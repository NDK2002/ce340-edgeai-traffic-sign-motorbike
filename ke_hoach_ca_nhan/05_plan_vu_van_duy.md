# Kế hoạch công việc còn lại — Vũ Văn Duy (`26410031`)

- **Vai trò:** Phần cứng, firmware `ESP32-S3-CAM N16R8` (`05_firmware_esp32s3/`) và thực nghiệm bo thật / demo.
- **Cập nhật phần việc còn lại — 17/12/2026 (ưu tiên hơn các mốc đã qua bên dưới):**
  - **Đã xong đến 17/12 (PR #33):** hoàn tất đo bo thật `[D8]-2` ngày 12/12 (`301,7 ms` / `3,3 FPS`, Arena `396,6 KB` PSRAM, soak 30 phút 0 lỗi `178/180` mốc, chưa đo `mA`), demo 63 mẫu & playlist 3 vòng đạt `27/27` (`8c72027`), đối chiếu A/B `S8` vs `s9b` ngày 13/12 (`bench_2026-12-13_ab_s8_s9b/README.md` — chốt giữ `S8`).
  - **Hạn 18/12:** chốt có build/nạp đo lại sau PR #32 và đo `mA` bằng USB tester hay giữ nguyên cấu hình `8c72027` trước PR #32. Nếu đo lại được, gửi log gốc kèm hash firmware/ngày/điều kiện cho Hôn & Sơn; nếu không, xác nhận bằng văn bản giữ nguyên bản `8c72027` (`post_pr32_reverified: false`, `mA: Chưa đo`).
  - **18–20/12 (Ưu tiên cao — hiện 2 thư mục video đang trống):**
    1. Kiểm tra trực tiếp trên bo nhánh che tay ống kính `≥ 3 s` để xác nhận `CSV,blocked,…,1` + OLED `CAMERA BI CHE` (vì màn đen laptop không kích hoạt được ngưỡng `dark_below=25`; nếu không đạt thì cắt khỏi video).
    2. Quay **video demo thực tế** (thấy đồng thời màn phát mẫu, bo ESP32-S3, camera, OLED, LED/buzzer, nút Mute và tiếng buzzer) để nộp vào `Nộp đồ án cuối kỳ/03 Sản phẩm/03 Video demo/` và làm video fallback khi bảo vệ (gửi Hôn đồng bộ cả 2 thư mục `Nộp đồ án cuối kỳ`).
    3. Khóa đồ dự phòng trước `20/12`: nguồn `5V/2A`, 2 cáp USB truyền dữ liệu tốt, dây jumper, bộ biển mẫu in giấy nhám chống lóa, chạy kiểm tra lại `demo_playlist_1vong.csv` (9/9 đúng) và sao lưu `.bin` `8c72027`.
  - **21–22/12:** diễn tập phần cứng tối thiểu **2 lượt** (Slide 6, 7, 8 và phần cuối Slide 11 + vận hành demo trực tiếp + chuyển nhanh sang video fallback); chuẩn bị Q&A phần cứng/firmware.
  - **23/12:** trực tiếp vận hành demo bàn cố định tại buổi bảo vệ (không thử ngoài đường công cộng).
- **Lưu ý:** Bảng công việc và lịch ngày ở các phần sau là kế hoạch nền lập trước 15/12; các đầu việc có hạn đã qua không còn là việc phải làm lại nếu đã có artefact, còn đầu việc chưa có bằng chứng được chuyển sang các hạn mới ở trên.
- **Thời gian thực hiện:** `08/12/2026` → `23/12/2026` (Bảo vệ ngày 23/12/2026).
- **Trạng thái hiện tại (cập nhật 11/12):**
  - Đã xong `[D5]` và `[D6]` (PR #17, log `04/12`): nạp `SSD INT8` (`1,85 MB`) trên `ESP32-S3-CAM N16R8 + OV3660`, đo `Arena 657 KB` (PSRAM), `Invoke 719 ms`, Pipeline B `767 ms` (`1,3 FPS`), soak test 30 phút đạt `180` mốc, `0` lỗi, `0` reset, `38,8–39,8 °C`, PSRAM trống `7.142 KB`; đã chốt `CE340_SOAK_CFG = 1` (Phương án B: QVGA + ROI 160).
  - **Đã gỡ chặn từ `[S8]` (PR #23, merge `09/12`):** Sơn đã hoàn tất nén Full INT8 cho **ROI Classifier 11 lớp** (`0,99 MB` / `1.014,4 KB`, `6/6` ops ESP-NN, `.h` `alignas(16)` output `[1, 11]`, SHA-256 `.tflite: 8400f48a...`, `.h: 6a44f2c9...`; xem `04_tinyml_optimization/roi_int8_validation_report.md`). Ngoài ra, Hôn đã chuẩn bị sẵn kịch bản quay video 1–2 phút, checklist 7 bước bàn test và danh sách 4 ảnh bắt buộc tại [`06_reports_slides/kich_ban_demo_va_thuyet_trinh.md`](../06_reports_slides/kich_ban_demo_va_thuyet_trinh.md).
  - **Đường găng số 1 của cả nhóm (`11–14/12`):** (1) gắn **USB tester** đo bù dòng `mA` cho `SSD INT8` (`[D6]`); (2) nạp ngay `traffic_sign_model_int8.h` của **ROI Classifier 11 lớp INT8** (nhớ chạy `-t clean`) để đo `[D8]-2` (Arena SRAM/PSRAM, `Invoke`, FPS, RAM, `mA`, soak 30 phút); (3) kiểm tra `kFrame` trong `traffic_sign_alert/src/main.cpp` (đang là `FRAMESIZE_VGA` so với Phương án B `FRAMESIZE_QVGA`), hoàn thiện giá đỡ/hộp bảo vệ, xuất log `CSV,alert`, chụp 4 ảnh thực tế và quay **video demo 1–2 phút** (`[D8]-3`).
  - **Cập nhật tối 08/12 (`[D8]-1`):** host test `test_logic`, `test_model_output`, `sim_run` đạt trên `main` 10 lớp. Kiểm tra trước ROI Classifier 11 lớp bằng TFLite Micro trên máy tính ([`d8_2026-12-08_roi_precheck.md`](../05_firmware_esp32s3/mock_inference_test/results/d8_2026-12-08_roi_precheck.md)): op đều có trong firmware, nhưng cấu hình alpha 0,5 · 128×128 cần arena ~344 KB, vượt SRAM trống ~279 KB nên sẽ chạy trên PSRAM. Thêm env `esp32s3_qvga` (so phương án B/C), env `roi_sweep` (đo 4 cấu hình trên bo), `tools/alert_report.py` và [`demo_runbook.md`](../05_firmware_esp32s3/traffic_sign_alert/demo_runbook.md). Đã build ESP-IDF đạt cả 3 env `esp32s3_n16r8`, `esp32s3_qvga`, `roi_sweep` (giữ nguyên phiên bản thư viện trong `dependencies.lock`: esp-tflite-micro 1.4.3, esp-nn 1.5.0, esp32-camera 2.1.9). Chưa đo trên bo.

---

## 1. Danh sách công việc còn lại

> **Làm NGAY (`11/12`, KHÔNG chờ ai — đường găng số 1 toàn nhóm):** Toàn bộ phần AI & TinyML (PR #20–#24, #29, #30) đã hoàn tất và đồng bộ vào Báo cáo/Slide — cả nhóm chỉ còn chờ số đo bo thật `[D8]-2` của Duy! Duy ưu tiên: (1) đo bù `mA` cho `SSD INT8` (`[D6]`), (2) nạp đo ngay **ROI Classifier 11 lớp INT8** (`Arena`, `Invoke`, `FPS`, `mA`, soak 30 phút), và (3) đối chiếu checklist quay video + 4 ảnh bắt buộc ở [`kich_ban_demo_va_thuyet_trinh.md`](../06_reports_slides/kich_ban_demo_va_thuyet_trinh.md). Chỉ khâu chọn bộ mẫu test cuối để quay video mới cần đồng bộ thêm với Khang (`[K5]-3`, PR #26).

| Ưu tiên | Mã CV | Hạn chót | Đầu việc chi tiết | Cần chờ ai không? | Ai đang chờ mình? | Sản phẩm & Tiêu chí hoàn thành (DoD) |
| :-: | :---: | :---: | :--- | :--- | :--- | :--- |
| **P0** | `[D8]-1` | **09–10/12** | Chuẩn bị **USB tester**, rà phần cứng & build sạch baseline 10 lớp | **Không chờ ai — làm ngay** (phần cứng, firmware 10 lớp & `SSD INT8` đã có sẵn) | **Hôn & Sơn** (chờ số đo bù `mA` cho bản `SSD INT8` ở `[D6]` để đóng cột thiếu Bảng 4.2) | Có **USB tester** đo dòng `mA` (đo bù nhanh `mA` cho `SSD INT8` đang sẵn trên bo). Kiểm tra dây breadboard (`OV3660`, `OLED 0x3C`, LED GPIO21, Buzzer + S8050 GPIO14, nút Mute GPIO47, tụ `470 µF`, microSD). Build sạch `traffic_sign_alert` và pass host tests (`test_logic.cpp`, `test_model_output.cpp`, `sim_run.cpp`). Kiểm tra `kFrame` / `kRoiSide` trong `traffic_sign_alert/src/main.cpp` (so sánh `FRAMESIZE_VGA` hiện tại với phương án B `FRAMESIZE_QVGA`). |
| **P0** | `[D8]-2` | **10–13/12** | Nạp **ROI Classifier 11 lớp INT8**, đo hiệu năng + **dòng `mA`** & **soak test 30 phút** | **Đã gỡ chặn (`09/12`, PR #23) — làm ngay!** Sơn đã bàn giao `traffic_sign_model_int8.h` (`[1, 11]`, `0,99 MB`, SHA-256 `.h: 6a44f2c9...`). | **Sơn** (chốt Pareto & xác minh bo) & **Hôn** (điền Bảng 4.2 Báo cáo & Slide 11) | Đặt file `.h` vào `04_tinyml_optimization/traffic_sign_model_int8.h` và **build sạch (`-t clean`)** `mock_inference_test` + `traffic_sign_alert`. Đo đủ 4 phương án A/B/C/C2: Arena (kiểm tra vừa **SRAM nội 512 KB** không), `Invoke()` (ms), FPS, RAM/PSRAM, nhiệt độ và **`mA`** trên USB tester. Nếu đạt ổn định (`< 150 ms`, `>= 5 FPS`), chạy **soak 30 phút** (`-e soak`), xuất `bench_roi_cls.csv` + `bench_report.py`. |
| **P1** | `[D8]-2` | **11–12/12** *(Cổng kỹ thuật)* | Kiểm thử `traffic_sign_alert` & chốt cấu hình chạy demo | **Có — chờ Sơn** (file `.h` 11 lớp) và phối hợp **Trung + Khang + Hôn** tại cổng `12/12` để tự chốt bật hay bỏ `esp32s3_auto_roi` *(không chờ thầy)* | Cả nhóm (khóa cấu hình firmware demo bảo vệ) | Xác nhận `CSV,model,...,classifier`, `CSV,i2c,0,0x3C`, `CSV,sensor,OV3660`. Hiệu chỉnh `dark_below`/`flat_below` (`frame_quality.h`) và `min_score`/`confirm_frames` (`alert_policy.h`) theo thực tế bàn test. Chỉ bật `esp32s3_auto_roi` nếu qua cổng `12/12`; không thì khóa demo ROI vùng quan sát kiểm soát + lấy log `CSV,alert`. |
| **P1** | `[D8]-3` | **13–14/12** | Hoàn thiện giá đỡ/hộp bảo vệ demo, test cảnh báo bàn & quay **video demo 1–2 phút** | **Một phần:**<br>- Làm hộp/giá đỡ cơ khí, cố định dây, nguồn `5V/2A`: **Không chờ ai** (làm trước từ `10–12/12`)<br>- Test chốt `CSV,alert`, chụp OLED thật & quay video demo: **Chờ xong `[D8]-2`**, chờ **Khang** gửi bộ mẫu đại diện (`[K5]-3`, `13/12`) & phối hợp **Hôn** | **Hôn** (lấy ảnh/video/log chèn Báo cáo mục `P206`, Slide 12 & làm video dự phòng khi bảo vệ) | Lắp gọn bo + breadboard/hộp (nguồn `5V/2A` ổn định; chỉ quay ngoài trời khô nếu an toàn). Chạy kịch bản video/biển mẫu trên bàn, xuất log `CSV,alert` đếm đúng/nhầm/sót (làm bằng chứng thực nghiệm chính), test nút Mute & `CAMERA BI CHE`. Chụp ảnh nguyên mẫu mạch/hộp, ảnh OLED hiển thị icon biển, ảnh USB tester đọc `mA` và quay **video demo 1–2 phút**. |
| **P0** | `[D8]-4` | **14–15/12** | Diễn tập demo, đóng gói firmware dự phòng & sẵn sàng bảo vệ | **Có — chờ cả nhóm** có mặt diễn tập chung sau khi xong phần cứng & Slide (`14–15/12`) | Buổi bảo vệ (đợt `23/12`, `23/12` hoặc `30/12` theo đăng ký) | Lưu bản `.bin` / source firmware sạch đã chạy đạt làm fallback; viết hướng dẫn nạp nhanh; diễn tập trọn vẹn từ cấp nguồn → phát hiện → OLED/LED/còi cho buổi bảo vệ. |

---

## 2. Lịch thực hiện theo ngày

- **Thứ Tư `09/12`:** Nhận hoặc mua/mượn ngay **USB tester**; tham dự buổi học MS Teams nghe cách trình bày báo cáo/slide. Tối kiểm tra lại mạch breadboard, microSD và build sạch baseline `traffic_sign_alert` + host tests. Nếu có USB tester ngay, chạy đo bù dòng `mA` cho bản `SSD INT8` (`-e soak` rút gọn hoặc `run1`) để điền ô thiếu của `[D6]`.
- **Thứ Năm `10/12`:** Chuẩn bị sẵn môi trường `pio.sh` sạch và kịch bản test bàn; thử sẵn chụp ảnh qua màn hình / biển in với camera `OV3660` để chọn góc đặt camera & độ sáng phòng giảm chói; hiệu chỉnh `frame_quality.h` (`brightness`, `sharpness` khi che tay vs bình thường).
- **Thứ Sáu `11/12`:** Sẵn sàng nạp thử bản `.h` đầu tiên của **ROI Classifier 11 lớp INT8** ngay khi Sơn xuất xong; kiểm tra `AllocateTensors()` (SRAM vs PSRAM), `CSV,model` và chạy `mock_inference_test`.
- **Thứ Bảy `12/12`:** Chốt **Cổng kỹ thuật `12/12`** cùng Trung, Sơn, Hôn; hoàn tất đo `mock_inference_test` (A/B/C/C2, FPS, Latency, Arena, RAM, `mA`) cho bản ROI Classifier INT8 cuối cùng; nếu đạt `< 150 ms` trên bàn, nạp `traffic_sign_alert` kiểm tra toàn bộ OLED + LED + Buzzer + nút Mute.
- **Chủ Nhật `13/12`:** Chạy **soak test 30 phút** (`-e soak`) với cấu hình ổn định của ROI Classifier 11 lớp INT8; dùng `bench_report.py` xuất bảng & biểu đồ gửi Sơn/Hôn; lắp hoàn chỉnh giá đỡ/hộp bảo vệ demo; quay video kiểm thử bàn test & xuất log `CSV,alert`.
- **Thứ Hai `14/12`:** Chụp ảnh đẹp nguyên mẫu mạch/OLED/USB tester và chốt **video demo 1–2 phút** gửi Hôn chèn vào Báo cáo (`P206`) & làm video dự phòng khi thuyết trình; diễn tập cùng cả nhóm.
- **Thứ Ba `15/12`:** Đẩy PR log CSV/Markdown/báo cáo `bench_report.py` và các chỉnh sửa firmware sạch (nếu có) lên `main`; lưu riêng file `.h` cuối + binary dự phòng ngoài Git; kiểm tra lại toàn bộ mạch trước ngày bảo vệ.
- **Thứ Tư `23/12`:** Trực tiếp điều khiển & demo phần cứng `ESP32-S3-CAM` + OLED/LED/Buzzer tại buổi bảo vệ ngày 23/12/2026 (mang theo cáp USB dự phòng, sạc dự phòng `5V/2A`, ảnh/biển mẫu in sẵn và video demo 1–2 phút).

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

- [x] Nạp và đo đủ `mock_inference_test` (Arena `396,6 KB` PSRAM, `301,7 ms`, `3,3 FPS`) và soak 30 phút (`0` lỗi, `178/180` mốc) cho ROI Classifier 11 lớp INT8 ngày 12/12 (pre-PR #32, PR #33).
- [x] Kiểm tra `traffic_sign_alert` (`8c72027`) với OLED `0x3C`, LED, Buzzer, Mute, chạy 63 mẫu K5.3, playlist 3 vòng `27/27` và đối chiếu A/B `S8` vs `s9b` ngày 13/12 (chốt giữ `S8`).
- [ ] Chốt xác nhận sau PR #32 + đo `mA` qua USB tester (hoặc xác nhận giữ bản `8c72027` chưa đo `mA`/sau PR #32) trước `18/12`.
- [ ] Thử nghiệm che tay `CAMERA BI CHE` (`≥ 3 s`), quay **video demo thực tế** nộp vào `03 Sản phẩm/03 Video demo/`, khóa bộ nguồn/cáp/biển in/binary dự phòng trước `20/12` và diễn tập 2 lượt (`21–22/12`).
