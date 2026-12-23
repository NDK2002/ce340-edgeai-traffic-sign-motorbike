# traffic_sign_alert - Firmware cảnh báo biển báo (bản demo)

> Nhánh tìm ROI tự động hiện là **thử nghiệm, chưa đạt recall và chưa đo trên bo**. Xem [phương án tìm/cắt biển và kết quả validation](./roi_localization_plan.md). Môi trường mặc định bên dưới vẫn cắt cố định góc trên phải; không phải detector toàn cảnh.

Chương trình chạy thật trên bo **ESP32-S3-CAM N16R8**: nhìn biển báo → báo cho người lái. Khác với `mock_inference_test/` (chỉ để đo số liệu), đây là firmware dùng khi demo.

```
Camera (VGA) → kiểm tra camera bị che → cắt ô 160×160 góc trên-phải → model (classifier hoặc MobileNetV2-SSD)
            → quy tắc chống báo nhầm → OLED + LED + buzzer
```

| Thành phần | Lấy từ đâu |
|---|---|
| Bảng chân, danh sách model | `mock_inference_test/src/board_pins.h`, `models.h` (dùng chung, không copy) |
| Driver OLED SH1106, buzzer, LED, nút, icon 10 biển | `peripherals_test/src/` của Hôn (`[H2]`) |
| Giải mã đầu ra model (classifier / SSD, tự nhận) | `src/model_output.h` |
| Quy tắc chống báo nhầm | `src/alert_policy.h` |
| Phát hiện camera bị che / quá tối / quá mờ | `src/frame_quality.h` |

## Model nào chạy được

Firmware tự nhận loại model theo shape đầu ra lúc khởi động và in `CSV,model,<tên>,<loại>,<input>,<số anchor>,<bytes>`:

| Loại | Đầu ra | Cách lấy kết quả |
|---|---|---|
| Classifier (đề xuất P1) | 1 tensor `[1, 10]`, hoặc `[1, 11]` nếu có lớp nền "không phải biển" (ROI Classifier dùng `[1, 11]`) | Lớp điểm cao nhất (tự softmax nếu là logits) |
| MobileNetV2-SSD (`03_models_benchmark/detection/mobilenetv2_ssd.py`) | 2 tensor `[1, A, 11]` logits + `[1, A, 4]` offset, lớp 10 là nền | Sinh anchor giống `build_anchors()`, softmax bằng bảng tra, lấy phát hiện điểm cao nhất + khung |

Model thật của Sơn: chỉ cần đặt `04_tinyml_optimization/traffic_sign_model_int8.h` (định dạng của `quantize_real_model.py`). `models.h` tự đưa model đó lên đầu danh sách, cả firmware này lẫn `mock_inference_test` dùng nó, không cần sửa code. **Lần đầu thêm (hoặc xoá) file model phải build sạch một lần**, vì PlatformIO không tự thấy header mới xuất hiện qua `__has_include`:

```bash
./05_firmware_esp32s3/pio.sh traffic_sign_alert run -t clean
```

```bash
./05_firmware_esp32s3/pio.sh traffic_sign_alert run
```

Nếu model là YOLO (nhánh ONNX, ảnh `[0, 1]`) thì thêm `-DCE340_REAL_MODEL_NORM=NORM_0_TO_1` vào `build_flags`.

**Yêu cầu khi export model (firmware contract):**

- **Batch cố định = 1.** Export batch động (`None`) sinh op `SHAPE` / `STRIDED_SLICE` / `PACK`, và đầu ra trong file có shape giả `[1, 1, x]`. TFLite Micro dừng ngay lúc cấp phát: `RESHAPE ... num_input_elements != num_output_elements (2304 != 4)`. Cách export đúng: `tf.function(...).get_concrete_function(tf.TensorSpec([1, S, S, 3], tf.float32))` rồi `TFLiteConverter.from_concrete_functions(...)`. Đã kiểm chứng bằng TFLite Micro (gói Python `tflite-micro`): bản batch = 1 chạy được, kết quả khớp TFLite thường (lệch ≤ 4 bước lượng tử).
- **Full INT8** (input, output, weights, activations) và chỉ dùng op có trong `resolver()` của `src/main.cpp`. MobileNetV2-SSD batch = 1 chỉ cần `CONV_2D`, `DEPTHWISE_CONV_2D`, `ADD`, `CONCATENATION`, `RESHAPE`.
- **Ảnh vào vuông.** Với SSD, số anchor phải đúng `ssd_anchor_count(cạnh ảnh)`: 96 → 1352, 128 → 2388, 160 → 3752, 192 → 5380, 320 → 14936 (đã đối chiếu với model Keras). Lệch thì firmware báo lỗi ngay lúc khởi động.
- MobileNetV2-SSD đủ backbone khoảng **2,9 MB** (INT8), vừa phân vùng app 6 MB. Tốc độ chạy trên chip chưa đo.

## Hoạt động thế nào

- **Hai việc chạy song song trên 2 nhân CPU:** nhân 1 lo nhận diện, nhân 0 lo OLED/LED/buzzer - tiếng bíp không làm chậm nhận diện.
- **Chống báo nhầm** (T9 trong [file tình huống](../../06_reports_slides/tinh_huong_thuc_te_va_tieu_chi_danh_gia.md)):
  - Cùng một biển phải xuất hiện **3 khung liên tiếp** với điểm ≥ 0,6 mới báo. Khi tốc độ dưới 4 FPS thì tự hạ còn **2 khung** (bản demo chạy 3,2 FPS nên dùng 2 khung).
  - Biển còn trong khung hình thì **không báo lại**; cùng biển đó không báo lại trong **10 giây**.
  - Lớp có số thứ tự ≥ 10 (lớp nền "không phải biển") → bỏ qua.
- **Cảnh báo:** biển cấm / đi chậm → LED nháy 3 lần + 3 tiếng bíp dồn dập; biển khác → 1 nhịp. OLED hiện icon + tên biển trong 3 giây.
- **Biển tốc độ** (40/50/60) được nhớ và hiện cố định trên màn hình chờ đến khi gặp biển tốc độ mới.
- **Camera bị che** (T8): ảnh quá tối hoặc quá phẳng liên tục 2 giây → OLED hiện "CAMERA BI CHE", LED sáng liên tục, tạm ngừng nhận diện; ảnh tốt lại 1 giây thì tự trở lại.
- **Nút GPIO47:** bấm để tắt/bật tiếng buzzer.

Các con số trên (3 khung, 0,6, 10 giây, ngưỡng tối/mờ) nằm ở đầu `src/alert_policy.h` và `src/frame_quality.h`. **Chưa hiệu chỉnh trên bo thật** - xem mục "Khi có bo" bên dưới.

## Build / nạp / xem log

### Ghi log Serial realtime trên laptop

1. Từ PowerShell tại thư mục gốc `Đồ án`, build và nạp firmware:

   ```powershell
   pio run -d .\05_firmware_esp32s3\traffic_sign_alert -t upload
   ```

   Nếu đã build trước khi đổi baud, xóa `sdkconfig.<env>` được sinh cho môi trường PlatformIO rồi build/nạp lại; `-t clean` không tự tạo lại cấu hình này.
2. Tìm cổng `COM` của bo trong Device Manager.
3. Cài pyserial và chạy trình ghi log:

   ```powershell
   python -m pip install -r .\05_firmware_esp32s3\traffic_sign_alert\requirements-logger.txt
   python .\05_firmware_esp32s3\traffic_sign_alert\tools\serial_log_recorder.py --port COM3
   ```

   Thay `COM3` bằng cổng của bo. Log hiện đồng thời trên terminal và được ghi tức thời vào `05_firmware_esp32s3/traffic_sign_alert/logs/esp32_<thời gian>.log`. Nhấn `Ctrl+C` để dừng. Không mở Serial Monitor cùng lúc vì cổng COM chỉ cho một chương trình sử dụng.

**macOS / thư mục có dấu cách (`pio.sh`)**:

```bash
./05_firmware_esp32s3/pio.sh traffic_sign_alert run -e esp32s3_qvga -t upload
uv venv --python 3.11 ~/ce340-logger-venv
uv pip install --python ~/ce340-logger-venv/bin/python -r 05_firmware_esp32s3/traffic_sign_alert/requirements-logger.txt
~/ce340-logger-venv/bin/python 05_firmware_esp32s3/traffic_sign_alert/tools/serial_log_recorder.py --port /dev/cu.usbmodem<…>
```

- Thay `/dev/cu.usbmodem<…>` bằng cổng USB của bo. Trình ghi log lưu dữ liệu theo từng dòng; đóng logger trước khi nạp firmware hoặc mở Serial Monitor.

```bash
./05_firmware_esp32s3/pio.sh traffic_sign_alert
```

```bash
./05_firmware_esp32s3/pio.sh traffic_sign_alert run -t upload
```

Hoặc xem log trực tiếp mà không lưu file bằng `pio device monitor -d .\05_firmware_esp32s3\traffic_sign_alert`; đóng monitor này trước khi mở trình ghi log Python.

Env `esp32s3_qvga` chụp QVGA 320×240 (phương án B) thay cho VGA mặc định (phương án C), để so hai phương án trên cùng model: `./05_firmware_esp32s3/pio.sh traffic_sign_alert run -e esp32s3_qvga -t upload`. Dòng `CSV,cfg` đầu log ghi cấu hình đang chạy.

Bản build/đo trên bo với model giả ngày 28/11 là kết quả lịch sử (xem [kết quả](../mock_inference_test/results/smoke_2026-11-28.md)); chưa dùng để xác nhận thay đổi logger. Firmware logger hiện tại chưa được build lại trên máy này, cần kiểm tra bằng PlatformIO trước khi nạp.

**Phạm vi soak test:** lượt chạy liên tục 30 phút của model chính (ESP-NN 1.5.0) đo bằng firmware `mock_inference_test`, không phải firmware này. Với firmware này, lượt dài nhất có log là khoảng 11,5 phút không khởi động lại (ESP-NN 1.5.0, bàn test ngày 13/12, log có một đoạn mất ghi khoảng 4 phút) và 15 phút (ESP-NN 1.6.0, ngày 18/12).

## Log để đánh giá demo

| Dòng | Khi nào | Cột |
|---|---|---|
| `CSV,sensor,...` | lúc khởi động | tên cảm biến camera thật (`OV2640` / `OV3660` / `OV5640`), mã PID |
| `CSV,i2c,...` | lúc khởi động | cổng I2C và các địa chỉ trả lời - OLED đúng dây sẽ có `0x3C` |
| `CSV,arena,...` | lúc khởi động | `name, bytes, where` - Tensor Arena nằm ở `SRAM` (nhanh) hay `PSRAM` (chậm) |
| `CSV,camtune,...` | lúc khởi động | mức phơi sáng chống nhòe đang dùng (`ae_level`, `manual_aec`) |
| `CSV,status,...` | mỗi giây | `t_ms, fps, top, score, brightness, sharpness, blocked, speed_class, inference_avg_ms, inference_max_ms, roi_avg_ms, roi_max_ms, roi_proposals, roi_invokes, blur_skipped, confirm_frames` |
| `CSV,alert,...` | mỗi lần cảnh báo | `t_ms, class, qcvn, score` |
| `CSV,blocked,...` | khi camera bị che / hết che | `t_ms, state` |
| `CSV,pred,...` | mỗi khung có Invoke | `t_ms, top, score, top2, score2, bg, frame_ms` - tắt bằng `-DCE340_LOG_PRED=0` |
| `CSV,mark,...` | nhấn nút 2 lần | `t_ms, n` - mốc đồng bộ log với video |
| `CSV,aim,...` | nhấn nút 4 lần | `t_ms, on` - bật/tắt chế độ ngắm |

`inference_avg_ms` / `inference_max_ms` đo phần xử lý frame trong task nhận diện (tìm ROI, tiền xử lý, invoke, giải mã và logic lọc); không tính lấy frame camera. `roi_avg_ms` / `roi_max_ms` đo riêng bước tìm ROI, còn số proposal/invoke giúp đánh giá nhánh auto-ROI. `fps` tính cả thời gian lấy frame camera; nếu FPS thấp nhưng inference time thấp, nút thắt nằm ngoài phần suy luận. Chi tiết `CSV,roi` theo từng frame đã được thay bằng bộ đếm/timing tổng hợp mỗi giây để giảm log và tránh nghẽn Serial. Firmware không truyền ảnh xem trước ở chế độ này.

Để so sánh FPS có ý nghĩa, giữ nguyên model, cỡ ảnh, ánh sáng và cảnh thử; ghi mỗi cấu hình vào một file riêng rồi so sánh `fps`, `inference_avg_ms`, `inference_max_ms` và nếu dùng auto-ROI thì cả `roi_avg_ms` / `roi_proposals`.

Khi phát lại video đường phố trước camera (Mục 7.1 file tình huống), đối chiếu thời điểm các dòng `CSV,alert` với các biển có trong video để đếm **báo đúng / bỏ sót / báo nhầm**. Kịch bản kiểm thử bàn, cách đếm tự động bằng `tools/alert_report.py` và cách nạp firmware dự phòng: [`demo_runbook.md`](./demo_runbook.md).

## Demo trước màn laptop: nút, chế độ ngắm, HUD (15/12)

**Nguyên tắc**

- Camera nhìn vào vùng video bên trái cửa sổ HUD. Cột số liệu bên phải nằm ngoài khung camera, dùng để quay màn hình làm bằng chứng.
- Số báo cáo lấy từ lượt chạy cả clip đã chấm bằng GT. Đoạn highlight cắt riêng thì ghi rõ là trích đoạn.
- Có dùng `--zoom` hoặc `--speed` khác 1 thì phải ghi rõ khi trình bày. HUD và `summary.md` có in sẵn hai giá trị này.

**Nút Mute (GPIO 47)**

| Nhấn | Bình thường | Đang ngắm |
| :---: | :--- | :--- |
| 1 lần | Tắt/bật còi (trễ ~0,6 s vì chờ xem có nhấn tiếp không) | Đổi kiểu xem |
| 2 lần | Ghi `CSV,mark` + OLED báo số mốc | Ghi `CSV,mark` |
| 4 lần | Vào chế độ ngắm | Thoát chế độ ngắm |

**Chế độ ngắm trên OLED**

- Kiểu 1: cả khung camera (85x64) có khung ROI model cắt, góc phải là ảnh trong ROI, lớp đoán, điểm (%) và FPS.
- Kiểu 2: ảnh trong ROI phóng 64x64. 4 dấu góc là cỡ biển lúc train (~70% ô). Chỉnh khoảng cách để biển gần chạm 4 dấu này. Cột phải có lớp đoán, điểm, FPS, độ nét `N`, độ sáng `B`.
- Đang ngắm thì vẫn nhận diện và in log, nhưng OLED, LED và còi không báo động.

**Màn chờ OLED:** bỏ tiêu đề. Trái là biển tốc độ đang nhớ, phải là lớp model đang thấy kèm thanh điểm. Dòng dưới cùng là `FPS`, thời gian xử lý khung (ms) và trạng thái còi.

**Chạy HUD**

```bash
uv venv --python 3.11 ~/ce340-viewer-venv
uv pip install --python ~/ce340-viewer-venv/bin/python -r 05_firmware_esp32s3/traffic_sign_alert/requirements-hud.txt
# lượt 1: tạo GT, không cần bo. Bấm phím 0-9 khi biển lớp đó đi qua góc trên-phải, x để xoá mốc vừa bấm.
~/ce340-viewer-venv/bin/python 05_firmware_esp32s3/traffic_sign_alert/tools/demo_hud.py --video rec.mov
# lượt chấm: có bo + GT
~/ce340-viewer-venv/bin/python 05_firmware_esp32s3/traffic_sign_alert/tools/demo_hud.py --video rec.mov \
  --port /dev/cu.usbmodem<…> --gt logs/hud_<…>/gt_marks.csv
```

- Mỗi lượt ghi vào `logs/hud_<thời gian>/`: `serial.log` (log gốc, đọc được bằng các tool cũ), `events.csv` (mỗi dòng `CSV` gắn `video_s`), `gt_marks.csv`, `summary.md` / `summary.json` (FPS và ms trung bình, cảnh báo, đúng / sai lớp / sót / báo nhầm).
- Phím: `Space` dừng, `,` `.` tua ±5 s, `q` thoát. Cửa sổ GT mặc định `[-2, +3]` s quanh mốc (`--pre`, `--post`).
- `--zoom 3 --center 0.70,0.35`: cắt phóng vùng video quanh điểm đó, mô phỏng ống kính góc hẹp. Biển trong clip POV thường chỉ rộng 2–5% khung, nên với ROI 160 cố định thì biển chỉ chiếm vài % ảnh vào model. Lúc train biển chiếm ~70% crop.

- `--zoom` chỉ có tác dụng khi > 1. Ở zoom 1 HUD giữ nguyên khung video (trước 17/12 zoom 1 vẫn bị cắt quanh `--center` mặc định, khung bị dời).
- HUD tự ghi `summary.md/json` khi hết video, không cần bấm `q`. Trước mỗi lượt phải tắt hết HUD cũ: nhiều HUD cùng đọc một cổng Serial sẽ chia nhau dòng log và chồng cửa sổ.

## Env chẩn đoán và thử nghiệm (16–19/12)

| Env | Làm gì | Công cụ đọc log |
| :--- | :--- | :--- |
| `esp32s3_qvga_dump` | Mỗi ~6 s in cả khung camera (thu 1/2, RGB565 base64) kèm khung ROI, để căn camera trước màn hình | `../tools/roi_dump_view.py` |
| `esp32s3_qvga_dumpin` | Mỗi ~8 s in nguyên tensor đầu vào model (`DUMPIN`) và đầu ra int8 thô của chính khung đó (`DUMPOUT`), để so bo với máy tính | `tools/dumpin_compare.py`, `tools/dumpout_exact.py` |
| `esp32s3_qqvga` | Camera 160×120, ROI 80 góc trên-phải (cùng góc nhìn với QVGA + ROI 160). Dùng cho model input 64: camera QVGA (~90 ms/khung) thành nút cổ chai khi model chỉ còn 40 ms | — |

Các env này chỉ để đo, không dùng cho demo (dump làm chậm FPS). Kết quả: `results/demo_run_2026-12-16/`, `results/dumpin_2026-12-17/`, `results/espnn160_check_2026-12-18/`, `results/mnv2_a035_kd_int8_64_board_2026-12-19/`.

Công cụ dựng clip PVD (`tools/scan_signs.py`, `review_sheet.py`, `compile_demo.py`, `compile_framed.py`): dò biển bằng YOLOv8n trên video quay màn hình, kiểm GT bằng mắt qua contact sheet, cắt phóng từng đoạn để biển rơi vào ROI theo hệ số căn đo trên bo. `--freeze` dừng hình 3 s ở khung biển to nhất còn nguyên.

## Mô phỏng khi chưa có bo

Camera không mô phỏng được, nên thay bằng **kịch bản** trong [`src/sim_scenario.h`](src/sim_scenario.h): mỗi bước quy định ảnh giả (bình thường / tối đen như bị che) và "model nhìn thấy biển gì, điểm bao nhiêu". Phần còn lại - đo độ sáng/độ nét, phát hiện camera bị che, quy tắc chống báo nhầm, OLED/LED/buzzer - là **code thật**. Kịch bản ~30 giây gồm: biển thoáng qua 2 khung, điểm thấp, biển cấm thật, gặp lại trong 10 giây, biển tốc độ 50, đi chậm, lấy tay che camera, biển tốc độ 40.

**Cách 1 - chạy ngay trên máy tính (không cần cài gì thêm):**

```bash
c++ -std=c++17 -I05_firmware_esp32s3/traffic_sign_alert/src -I05_firmware_esp32s3/peripherals_test/src 05_firmware_esp32s3/traffic_sign_alert/host_tests/sim_run.cpp -o /tmp/sim_run && /tmp/sim_run
```

In ra dòng thời gian "lúc nào OLED hiện gì, LED/còi làm gì", cuối cùng tự kiểm tra: phải có đúng 4 lần cảnh báo + 1 lần báo camera bị che. Hiện **đúng như mong đợi**.

**Cách 2 - xem màn hình OLED, LED, còi chạy trên Wokwi (VS Code):**

1. Cài extension **Wokwi Simulator** trong VS Code, đăng nhập Wokwi và lấy license miễn phí theo hướng dẫn của extension.
2. Build bản mô phỏng (không dùng camera, không dùng PSRAM):
   ```bash
   ./05_firmware_esp32s3/pio.sh traffic_sign_alert run -e wokwi
   ```
3. Mở thư mục `~/ce340-build/05_firmware_esp32s3/traffic_sign_alert` trong VS Code (firmware nằm ở thư mục gương do `pio.sh` tạo), mở `diagram.json` → bấm Play. Sơ đồ mạch giống `peripherals_test` của Hôn.
4. Log Serial có thêm dòng `CSV,sim,...` báo đang ở bước nào của kịch bản để đối chiếu với màn hình.

Build bản Wokwi đã kiểm chứng: **SUCCESS**. **Chưa chạy thử trên Wokwi** (máy chưa cài extension). `pio.sh traffic_sign_alert` / `run -t upload` mặc định vẫn chỉ build và nạp bản cho bo thật.

## Kiểm thử logic trên máy tính (không cần bo)

```bash
c++ -std=c++17 -I05_firmware_esp32s3/traffic_sign_alert/src 05_firmware_esp32s3/traffic_sign_alert/host_tests/test_logic.cpp -o /tmp/test_logic && /tmp/test_logic
```

18 bài kiểm thử cho quy tắc chống báo nhầm (cần 3 khung, chỉ báo 1 lần, khoảng chờ 10 giây, nhớ biển tốc độ, số khung xác nhận theo FPS…), phát hiện camera bị che, bộ lọc khung nhòe, đếm số lần nhấn nút và ảnh ngắm OLED - hiện **đạt cả 18**.

```bash
c++ -std=c++17 -O2 -I05_firmware_esp32s3/traffic_sign_alert/src 05_firmware_esp32s3/traffic_sign_alert/host_tests/test_model_output.cpp -o /tmp/test_model_output && /tmp/test_model_output
```

17 bài kiểm thử cho bộ giải mã đầu ra (`src/model_output.h`), đối chiếu với code Python của dự án qua `host_tests/ssd_fixture.h`:

- Số anchor ở 5 cỡ ảnh khớp model Keras thật.
- Anchor C++ trùng từng bit với `build_anchors()`.
- Phát hiện tốt nhất (anchor, lớp, điểm softmax, khung) khớp giải mã numpy theo `_decode_predictions()`. Bản INT8 dùng bảng tra exp cho cùng kết quả với bản FP32.
- Classifier xử lý cả xác suất lẫn logits INT8.
- Nhận dạng đúng loại model, kể cả khi thứ tự 2 đầu ra SSD bị đảo, và báo lỗi rõ khi model export batch động hoặc model cũ 12 lớp (`[1, 12]`).

Hiện **đạt cả 17**. Sinh lại dữ liệu đối chiếu (cần `tensorflow` + `tf-keras`): `python 05_firmware_esp32s3/tools/make_ssd_fixture.py`.

## Khi có bo

1. Nạp, kiểm tra OLED hiện "DANG QUAN SAT", buzzer kêu chào lúc khởi động. Trong log tìm:
   - `CSV,i2c,0,0x3C` → OLED đúng dây (tiêu chí nghiệm thu `[D3]`). Không thấy `0x3C` → kiểm tra thứ tự chân VCC/GND/SCL/SDA in trên module.
   - `CSV,sensor,OV3660,...` (hoặc OV2640) → loại camera thật. Đưa một biển báo vào **góc trên-phải** khung hình và xem cột `top` trong `CSV,status` có đổi không; nếu ảnh vẫn ngược, chỉnh `set_vflip` / `set_hmirror` trong `mock_inference_test/src/camera_sensor.h`.
2. **Hiệu chỉnh ngưỡng camera bị che:** xem cột `brightness`, `sharpness` trong `CSV,status` lúc camera nhìn bình thường và lúc lấy tay che → sửa `dark_below`, `flat_below` trong `src/frame_quality.h`.
3. **Ngưỡng điểm `min_score`:** model mock chỉ đoán ngẫu nhiên, nên số lần báo lúc này không có ý nghĩa. Khi có model thật của Sơn, chạy video demo và chỉnh `min_score` / `confirm_frames` cho cân bằng giữa bỏ sót và báo nhầm.
4. **Đổi model:** model thật của Sơn tự được dùng khi có `04_tinyml_optimization/traffic_sign_model_int8.h` (mục "Model nào chạy được"). Model khác: khai báo trong `mock_inference_test/src/models.h`, sửa `kAppModel` ở đầu `src/main.cpp` nếu model không đứng đầu danh sách. Kiểm tra dòng `CSV,model` trong log có đúng loại (`classifier` / `ssd`) và đúng số anchor.

## Tăng FPS và giảm ảnh mờ (12/12)

Các thay đổi trong firmware (chưa đo trên bo, cần Duy nạp và so `CSV,status` trước/sau):

| Thay đổi | Ở đâu | Ghi chú |
|---|---|---|
| Build `-O2` (`CONFIG_COMPILER_OPTIMIZATION_PERF`) | `sdkconfig.defaults` | Trước đây build mức debug. Phải build sạch: `pio run -t clean` rồi build lại. |
| Nạp model **trước** camera, Tensor Arena chỉ vào SRAM khi còn chừa ≥ 80 KB | `app_main`, `load_model()` | Xem dòng `CSV,arena`. ROI classifier S8 cần ~396 KB (log 12/12) > ~314 KB SRAM trống nên **vẫn ở PSRAM** - thay đổi này chỉ có ích với model nhỏ hơn (input 96×96 / alpha 0,35). |
| AUTO_ROI chạy model tối đa 2 vùng/khung (trước 3) | `-DCE340_ROI_MAX_INVOKES=N` | Tăng lại 3 nếu bỏ sót nhiều; mỗi vùng thêm là thêm 1 lần Invoke. |
| Bỏ khung nhòe đột ngột (xe xóc) | `BlurGate` trong `src/frame_quality.h` | So với trung bình trượt độ nét, tụt dưới 60% thì bỏ; tối đa 2 khung liền. Cột `blur_skipped`; khung bị bỏ không tính vào `inference_avg_ms`. |
| Số khung xác nhận 2 khi FPS suy luận < 4, còn lại 3 | `confirm_frames_for_fps()` trong `src/alert_policy.h` | Cột `confirm_frames`. Đổi lại nhanh hơn nhưng dễ báo nhầm hơn - kiểm bằng video demo. |
| Rút ngắn phơi sáng: `gainceiling 16x`, `ae_level -1` | `limit_motion_blur()`; `-DCE340_AE_LEVEL`, `-DCE340_MANUAL_AEC` | Ảnh tối/nhiễu hơn khi trời tối. Ban ngày có thể thử `-DCE340_MANUAL_AEC=200`. |

Phần cứng (không sửa được bằng code): vặn lens để nét ở 5-15 m (lens OV2640 thường chỉnh nét gần), bóc film bảo vệ lens, tránh lens góc rộng 120°/160°, gắn camera trên giá ngắn cứng có đệm cao su. Giới hạn còn lại: camera VGA RGB565 mất ~180 ms/khung (D6) → trần ~5,5 FPS dù model nhanh đến đâu.

## Lưu ý kỹ thuật

- Build trên **Windows**: đặt `PYTHONUTF8=1` trước khi chạy `pio` (Git Bash: `export PYTHONUTF8=1`; PowerShell: `$env:PYTHONUTF8=1`). Không đặt thì `kconfgen` của ESP-IDF đọc chú thích tiếng Việt trong `sdkconfig.defaults` bằng mã cp1252 và báo `UnicodeDecodeError`.

- Buzzer (driver của Hôn) dùng `LEDC_TIMER_0 / CHANNEL_0`, nên camera ở đây dùng `LEDC_TIMER_1 / CHANNEL_1` - trùng nhau thì camera mất xung clock.
- Camera dùng I2C1, OLED dùng I2C0, cả hai dùng driver I2C "legacy" (đặt trong `sdkconfig.defaults`). Trộn driver I2C cũ và mới sẽ làm ESP-IDF dừng ngay khi khởi động.
