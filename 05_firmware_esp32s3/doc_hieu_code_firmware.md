# Đọc hiểu code firmware — dành cho người mới học nhúng

Tài liệu này dẫn đi qua code của 2 firmware Duy phụ trách, theo đúng thứ tự chip chạy. Mỗi phần có: **đoạn code**, **nói nôm na nó làm gì**, và **nếu Thầy hỏi thì trả lời thế nào**.

- [`mock_inference_test/src/main.cpp`](mock_inference_test/src/main.cpp): firmware **đo đạc** (benchmark). Đã nạp thử trên bo thật ngày 28/11, kết quả ở [`results/smoke_2026-11-28.md`](mock_inference_test/results/smoke_2026-11-28.md).
- [`traffic_sign_alert/src/main.cpp`](traffic_sign_alert/src/main.cpp): firmware **sản phẩm** (nhận diện biển báo, rồi báo bằng OLED, LED, còi).

Tài liệu tổng quan, ít code hơn: [`giai_thich_phan_viec_duy.md`](giai_thich_phan_viec_duy.md).

---

## 1. Bức tranh lớn: so với một chiếc PC

| Trên PC | Trên ESP32-S3 | Ghi chú |
|---|---|---|
| Ổ SSD chứa Windows và phần mềm | **Flash 16 MB**: chứa firmware và model AI | "Nạp" (flash) = chép firmware vào đây qua cáp USB |
| RAM 16 GB | **SRAM ~512 KB** (trong chip, rất nhanh) + **PSRAM 8 MB** (chip RAM rời, chậm hơn) | Đây là chỗ khó nhất của nhúng: RAM rất ít, phải tính từng KB |
| Windows (hệ điều hành) | **FreeRTOS**: "hệ điều hành mini", chỉ lo chia CPU cho các tác vụ (task) | Không có ổ đĩa, không có cửa sổ, không có chuột |
| Hàm `main()` | Hàm **`app_main()`**: chip bật lên là chạy hàm này | |
| Cửa sổ console để in chữ | **Serial log**: chữ chip in ra, đi qua cáp USB về máy tính (`pio device monitor`) | Mọi số liệu đo đều in theo cách này |
| Card màn hình, webcam cắm USB | **Ngoại vi** nối vào chân **GPIO** của chip: camera, OLED, còi, LED | GPIO = chân cắm đa năng, lập trình được |
| CPU 8 nhân, 3–5 GHz | **2 nhân, 240 MHz** | Chậm hơn PC khoảng 100 lần → model AI phải rất nhỏ |

**Công cụ dùng để build:**
- **ESP-IDF**: bộ thư viện chính hãng Espressif để viết firmware cho ESP32, giống "Windows SDK".
- **PlatformIO** (`pio`): công cụ tự tải ESP-IDF, biên dịch và nạp; cấu hình ở file `platformio.ini`.
- **`pio.sh`**: script của nhóm, chép code sang thư mục không có dấu cách rồi mới build, vì ESP-IDF không chịu đường dẫn có dấu cách.

---

## 2. Từ điển thuật ngữ (đọc lướt, gặp thì tra lại)

| Thuật ngữ | Nghĩa nôm na |
|---|---|
| **Firmware** | Chương trình chạy trên chip. Khác "phần mềm" PC ở chỗ nó là toàn bộ những gì chip có, không có OS phía dưới để nhờ. |
| **Heap / cấp phát bộ nhớ** | Xin một vùng RAM lúc đang chạy. Trên ESP32 dùng `heap_caps_malloc(..., MALLOC_CAP_SPIRAM)` để **chỉ định** xin ở PSRAM hay SRAM (`MALLOC_CAP_INTERNAL`). PC không cần chọn như vậy. |
| **DMA** | Phần cứng tự chép dữ liệu (ví dụ ảnh từ camera vào RAM) mà **không cần CPU**. CPU rảnh tay làm việc khác. |
| **Frame / frame buffer (fb)** | Một tấm ảnh camera chụp / vùng RAM chứa tấm ảnh đó. |
| **QVGA / VGA** | Độ phân giải 320×240 / 640×480 điểm ảnh. |
| **RGB565** | Cách lưu màu mỗi điểm ảnh bằng **2 byte**: 5 bit đỏ, 6 bit xanh lá, 5 bit xanh dương. Ảnh VGA = 640×480×2 = **614.400 byte**. |
| **JPEG** | Ảnh nén. Nhỏ hơn nhiều nhưng phải giải nén mới đưa vào AI được (tốn thời gian CPU). Nhóm chọn RGB565 để bỏ bước giải nén. |
| **XCLK** | "Nhịp tim" chip gửi cho camera (20 MHz). Nhịp càng nhanh camera đẩy ảnh càng nhanh, nhưng dễ nhiễu. |
| **SCCB / I2C** | Đường dây 2 sợi (dữ liệu SDA + nhịp SCL) để chip "nói chuyện" với linh kiện: chỉnh camera, gửi chữ tới OLED. Mỗi linh kiện có **địa chỉ** riêng (OLED là `0x3C`). |
| **TFLite Micro (TFLM)** | Thư viện của Google để **chạy** model AI trên vi điều khiển. Chỉ chạy, không huấn luyện. |
| **Model `.tflite` → `.h`** | File model AI được đổi thành một mảng byte trong file C (`.h`) để nhét thẳng vào firmware. |
| **Tensor** | Mảng số nhiều chiều. Ảnh vào model là tensor `1×160×160×3` (1 ảnh, cao 160, rộng 160, 3 màu). |
| **Tensor Arena** | Vùng RAM "nháp" mà model dùng để tính. Phải cấp trước, đủ lớn; thiếu là model không chạy. |
| **Op / Op Resolver** | Op = một phép tính trong mạng (tích chập Conv2D, Softmax...). Resolver = danh sách op mình **đăng ký** cho TFLM. Chỉ đăng ký op cần dùng để firmware nhỏ. |
| **Invoke** | Lệnh "chạy model một lần" trên tensor đầu vào. |
| **INT8 / lượng tử hoá (quantization)** | Đổi số thực (float, 4 byte) thành số nguyên 8 bit (1 byte): model nhỏ 4 lần, chạy nhanh hơn, sai số nhỏ. Mỗi tensor có `scale` và `zero_point` để đổi qua lại. |
| **argmax** | Tìm vị trí có điểm cao nhất trong danh sách, tức là lớp biển báo model tin nhất. |
| **ROI (Region of Interest)** | "Vùng quan tâm". Ở đây là ô vuông **góc trên-phải** khung hình, nơi biển báo hay xuất hiện khi chạy xe bên phải đường. |
| **Resize nearest-neighbor** | Thu nhỏ ảnh bằng cách "nhặt" điểm gần nhất, không pha trộn. Nhanh nhất, hơi răng cưa. |
| **LUT (Look-Up Table)** | Bảng tính sẵn. Thay vì tính lại công thức cho từng điểm ảnh, tra bảng 256 ô. |
| **Warm-up** | Chạy bỏ vài lần đầu trước khi bấm giờ, vì lần đầu thường chậm (bộ nhớ đệm cache còn trống). |
| **Watchdog** | "Chó canh": nếu một tác vụ chiếm CPU quá lâu không nhả, chip tưởng bị treo và tự khởi động lại. Code có `vTaskDelay(1)` để nhả CPU một chút. |
| **Task / core** | Task = một luồng công việc chạy song song. ESP32-S3 có 2 nhân (core 0, core 1), mỗi task có thể "ghim" vào một nhân. |
| **Queue** | "Hộp thư" để 2 task gửi tin cho nhau an toàn. |
| **Soak test** | Chạy liên tục lâu (30 phút) để xem có nóng, rò RAM hay treo không, giống "burn-in" PC. |

---

## 3. Firmware đo đạc `mock_inference_test`: chạy từng bước

Toàn bộ chương trình bắt đầu ở cuối file, hàm `app_main()`. Nó gọi lần lượt các bước:

```cpp
extern "C" void app_main(void) {
  init_temp_sensor();          // bật cảm biến nhiệt độ trong chip
  init_sd();                   // thử gắn thẻ microSD (không có thì bỏ qua)
  emit_headers();              // in dòng tiêu đề cột CSV
  sd_speed_test();             // đo tốc độ ghi thẻ (nếu có thẻ)
  report_hardware("boot");     // ① đọc Flash, PSRAM, RAM trống, nhiệt độ
  benchmark_models();          // ② đo thời gian chạy model AI
  report_hardware("after_models");
  if (init_camera()) {         // ③ bật camera
    report_hardware("after_camera");
    benchmark_camera();        // ④ đo thời gian chụp ảnh
    benchmark_pipeline_and_soak();  // ⑤ chạy cả chuỗi: chụp → xử lý → AI
  }
  report_hardware("end");
}
```

Chạy **một lượt** (~33 giây) rồi dừng, giống chạy một phần mềm benchmark PC.

### 3.0. Cấu hình đo (đầu file)

```cpp
constexpr int kTimedRuns = 20;      // mỗi phép đo lặp 20 lần lấy trung bình
constexpr int kSoakSeconds = 0;     // 0 = không soak; đặt 30*60 khi cần đo 30 phút
constexpr PipelineCfg kPipelineCfgs[] = {
    {"A_qvga_full",   FRAMESIZE_QVGA, 0},    // ảnh nhỏ, đưa cả khung vào AI
    {"B_qvga_roi160", FRAMESIZE_QVGA, 160},  // ảnh nhỏ, cắt ô 160×160 góc trên-phải
    {"C_vga_roi160",  FRAMESIZE_VGA,  160},  // ảnh lớn, cắt ô 160×160
    {"C2_vga_roi320", FRAMESIZE_VGA,  320},  // ảnh lớn, cắt ô 320×320 rồi thu nhỏ
};
```

`constexpr` = hằng số, cố định lúc biên dịch. Muốn đổi cách đo thì sửa ở đây rồi nạp lại.

### 3.1. `emit()`: in số liệu một chỗ, ra hai nơi

```cpp
void emit(const char *fmt, ...) {
  vprintf(fmt, ap);               // in ra Serial (cáp USB)
  if (g_csv) vfprintf(g_csv, ...); // và ghi thêm vào /sdcard/bench.csv nếu có thẻ
}
```

Mọi dòng số liệu đều qua hàm này, bắt đầu bằng `CSV,` để sau này lọc ra dễ: `grep '^CSV,' log.txt`.
Dòng `CSV,#...` là **tiêu đề cột**, ví dụ `CSV,#hw,stage,flash_mb,psram_mb,...`.

### 3.2. `report_hardware()`: kiểm tra đúng bo N16R8

```cpp
esp_flash_get_size(nullptr, &flash_size);           // dung lượng Flash
esp_psram_get_size();                               // dung lượng PSRAM
heap_caps_get_free_size(MALLOC_CAP_INTERNAL);       // SRAM còn trống
heap_caps_get_free_size(MALLOC_CAP_SPIRAM);         // PSRAM còn trống
```

Gọi ở 4 thời điểm (boot, sau model, sau camera, cuối) để thấy **mỗi phần ăn bao nhiêu RAM**. Bo thật ngày 28/11:
`CSV,hw,boot,16,8,316,8189,40.8` → Flash 16 MB, PSRAM 8 MB, SRAM trống 316 KB, PSRAM trống 8189 KB, 40,8 °C.
Sau khi bật camera, PSRAM trống còn 6988 KB, tức **camera lấy ~1,2 MB** (2 khay ảnh VGA × 614 KB).

> **Nếu hỏi "N16R8 nghĩa là gì?"** N16 = Flash 16 MB, R8 = PSRAM 8 MB. Log `CSV,hw` xác nhận đúng như vậy.

### 3.3. `benchmark_models()`: model AI chạy mất bao lâu, cần bao nhiêu RAM

Ý tưởng theo 3 bước:

1. **Dò**: xin hẳn 4 MB PSRAM làm arena, chạy model, hỏi TFLM "thực tế mày dùng bao nhiêu?" (`arena_used_bytes()`).
2. **Đo trên PSRAM**: chạy 3 lần khởi động (warm-up), rồi bấm giờ 20 lần.
3. **Đo trên SRAM**: xin đúng lượng cần + 10% dư, đặt arena trong SRAM, đo lại để so sánh nhanh chậm.

```cpp
tflite::MicroInterpreter interp(model, resolver(), arena, arena_size); // "bộ chạy" model
interp.AllocateTensors();          // chia arena cho các tensor
memset(in->data.raw, 0, in->bytes); // ảnh vào toàn số 0: chỉ đo THỜI GIAN, không đo đúng/sai
for (...) { t0 = esp_timer_get_time(); interp.Invoke(); dt = ... }  // bấm giờ từng lần
```

- `esp_timer_get_time()` trả về thời gian tính bằng **micro giây** (µs) từ lúc bật chip. Đo = lấy hiệu 2 lần gọi.
- `resolver()` là danh sách op đăng ký sẵn cho các model phân loại phổ biến (Conv2D, DepthwiseConv2D, Softmax...). Model thật của Sơn thiếu op nào thì `AllocateTensors()` báo tên op, thêm 1 dòng vào đây.

Kết quả 28/11: model giả mất ~50 ms trên cả PSRAM lẫn SRAM. Hai bên gần như bằng nhau vì model giả rất nhỏ, gần như nằm gọn trong **cache** (bộ nhớ đệm siêu nhanh 64 KB của chip). Với model thật lớn hơn, SRAM thường nhanh hơn rõ.

> **Nếu hỏi "vì sao không đặt hết vào SRAM cho nhanh?"** SRAM chỉ còn ~300 KB. Model phát hiện vật thể thật cần arena có thể vài trăm KB tới hơn 1 MB, nên bắt buộc dùng PSRAM. Firmware đo cả hai để biết đánh đổi.

### 3.4. `init_camera()`: bật camera

```cpp
config.pin_d0 ... pin_d7 = ...;          // 8 dây dữ liệu ảnh (chân lấy từ board_pins.h)
config.xclk_freq_hz = 20000000;          // nhịp 20 MHz cho camera
config.pixel_format = PIXFORMAT_RGB565;  // ảnh thô, không nén
config.frame_size   = fs;                // QVGA hoặc VGA
config.fb_count     = 2;                 // 2 khay ảnh (double buffering)
config.fb_location  = CAMERA_FB_IN_PSRAM;// khay ảnh nằm trong PSRAM (SRAM không đủ chỗ)
config.grab_mode    = CAMERA_GRAB_LATEST;// luôn lấy ảnh MỚI NHẤT, bỏ ảnh cũ
esp_camera_init(&config);
ce340::tune_camera_sensor();             // nhận loại camera + chỉnh chiều ảnh
```

- **2 khay ảnh (double buffering):** camera đổ ảnh vào khay A trong lúc CPU xử lý khay B, rồi đổi vai. Giống 2 cái khay ở quầy cơm: một khay đang được múc, một khay đang được ăn.
- **`GRAB_LATEST`:** xe đang chạy, ảnh cũ 0,2 giây trước là vô dụng, nên luôn lấy ảnh mới nhất.
- **`tune_camera_sensor()`** (file `camera_sensor.h`): shop có thể giao OV2640, OV3660 hoặc OV5640. Hàm này đọc mã cảm biến, in `CSV,sensor,OV3660,0x3660`. Nếu là OV3660 thì **lật ảnh** (`set_vflip`), vì OV3660 mặc định cho ảnh lộn ngược: không lật thì "góc trên-phải" thành góc dưới-phải, cắt nhầm chỗ.

**Lỗi tìm ra ngày 28/11 và cách sửa (`set_frame`)**:
Khay ảnh được cấp đúng kích thước **lúc bật camera**. Code cũ bật camera ở VGA rồi chỉ "bảo" camera đổi sang QVGA, nên ảnh QVGA 153.600 byte không khớp khay 614.400 byte, và thư viện vứt hết ảnh. Sửa: muốn đổi độ phân giải thì **tắt camera (`esp_camera_deinit`) rồi bật lại** đúng cỡ. Đây là ví dụ điển hình: **chạy mô phỏng không phát hiện được, phải có bo thật mới lộ ra.**

### 3.5. `benchmark_camera()`: chụp 1 ảnh mất bao lâu

```cpp
camera_fb_t *fb = esp_camera_fb_get();   // "đưa tôi 1 ảnh" (chờ nếu chưa có)
... đọc fb->width, fb->height, fb->len ...
esp_camera_fb_return(fb);                // TRẢ khay lại cho camera dùng tiếp
```

Quy tắc vàng: **lấy khay (`fb_get`) thì phải trả khay (`fb_return`)**. Quên trả thì sau 2 lần là hết khay, camera đứng hình.
Kết quả: QVGA **90 ms**/ảnh (~11 ảnh/giây), VGA **180 ms**/ảnh (~5,5 ảnh/giây). Đây là **tốc độ tối đa của camera** ở nhịp 20 MHz.

### 3.6. Tiền xử lý: biến ảnh camera thành input cho model

Model chỉ nhận ảnh **vuông nhỏ** (ví dụ 160×160×3) và các con số đã được **chuẩn hoá** và **lượng tử hoá**. Ảnh camera thì to, chữ nhật, định dạng RGB565. Phần này "phiên dịch" giữa hai bên, gồm 3 việc trong **một vòng lặp duy nhất** (không tạo ảnh trung gian, đỡ tốn RAM).

**(a) Chọn vùng cắt: `roi_rect()`**
```cpp
const int x = frame_w - side - kRoiMarginRight;  // sát mép phải
const int y = kRoiMarginTop;                     // sát mép trên
```
Với VGA và ROI 160: lấy ô từ điểm (480, 0) đến (640, 160).

**(b) Thu nhỏ + tách màu: `crop_resize()`**
```cpp
const int sy = r.y + dy * r.h / s.h;   // điểm ảnh gốc ứng với hàng dy của ảnh đích
const int sx = r.x + dx * r.w / s.w;   // ... cột dx
const uint8_t rr = hi & 0xF8;                           // 5 bit đỏ
const uint8_t gg = ((hi & 0x07) << 5) | ((lo & 0xE0) >> 3); // 6 bit xanh lá (nằm vắt qua 2 byte)
const uint8_t bb = (lo & 0x1F) << 3;                    // 5 bit xanh dương
```
Ví dụ một điểm **đỏ thuần** trong RGB565 là 2 byte `0xF8 0x00`:
`rr = 0xF8 & 0xF8 = 248`, `gg = 0`, `bb = 0`, tức đỏ ~248/255.

`template <typename T>` = viết 1 hàm dùng cho 3 kiểu dữ liệu (int8, uint8, float) tuỳ model cần, không phải chép code 3 lần.

**(c) Chuẩn hoá + lượng tử hoá bằng bảng tra: `build_lut()`**
Mỗi kênh màu chỉ có 256 giá trị (0–255), nên tính sẵn 256 kết quả một lần:
```cpp
x = v / 255.0f;                       // chuẩn hoá về [0, 1]  (hoặc v/127.5 - 1 → [-1, 1])
q = round(x / scale) + zero_point;    // lượng tử hoá INT8
lut.i8[v] = clamp(q, -128, 127);
```
Ví dụ model INT8 có `scale = 1/255`, `zero_point = -128`: điểm sáng nhất v=255 → x=1 → q=127; điểm tối nhất v=0 → q=−128.
Nhờ bảng tra, mỗi điểm ảnh chỉ cần **1 lần tra mảng** thay vì phép chia số thực. Đo được: cả tiền xử lý chỉ **~6 ms**.

> **Nếu hỏi "chuẩn hoá [0,1] hay [-1,1]?"** Phải **giống hệt lúc huấn luyện**. YOLO dùng [0,1], MobileNetV2-SSD dùng [-1,1]. Sai cách chuẩn hoá thì model vẫn chạy nhưng đoán bậy. Đây là điểm phải chốt với Sơn và Trung (`InputNorm` trong `models.h`).

### 3.7. `pipeline_step()`: một vòng hoàn chỉnh, có mẹo chạy song song

```cpp
fb = esp_camera_fb_get();         // ① lấy ảnh            → đo "chụp"
preprocess(fb, ...);              // ② cắt + thu nhỏ      → đo "tiền xử lý"
esp_camera_fb_return(fb);         //    TRẢ KHAY NGAY, trước khi chạy AI
interp.Invoke();                  // ③ chạy AI            → đo "AI đoán"
top = argmax(interp.output(0));   // ④ lớp có điểm cao nhất
```

**Mẹo quan trọng:** trả khay **trước** khi chạy AI. Trong ~51 ms AI đang tính, camera (nhờ DMA) đã đổ ảnh kế tiếp vào khay trống. Vì vậy ở bảng pipeline, "chụp" chỉ còn **~28 ms** với QVGA, so với 90 ms khi đo riêng camera:

```
Camera:  [====== chụp 90 ms ======][====== chụp 90 ms ======]
CPU:              [cắt 6][ AI 51 ms ][chờ ~28][cắt 6][ AI 51 ]
```
Thời gian chờ ≈ 90 − 6 − 51 ≈ 33 ms, khớp với số đo 28 ms. Với VGA: 180 − 6 − 53 ≈ 121, khớp với số đo 119 ms.

**Bài học rút ra (rất nên nói khi báo cáo):**
- Mỗi vòng mất khoảng **max(thời gian camera chụp 1 ảnh, thời gian cắt + AI)**.
- Với model giả, **camera là nút thắt** (QVGA ~11,8 FPS, VGA ~5,6 FPS).
- Khi model thật chậm hơn thời gian chụp, AI sẽ thành nút thắt và FPS ≈ 1000 / (thời gian AI).

### 3.8. `run_soak()`: chạy liên tục 30 phút

Lặp `pipeline_step()` cho tới hết giờ. Cứ 10 giây in một dòng `CSV,soak` gồm FPS, nhiệt độ, PSRAM trống, số lỗi.
- PSRAM trống **giảm dần** theo thời gian → rò bộ nhớ (memory leak).
- Nhiệt độ tăng mãi → cần tản nhiệt.
- Trong lúc soak, đọc **dòng điện mA** trên USB tester (đồ đo cắm giữa cáp và bo).

Đang tắt (`kSoakSeconds = 0`); bật ở `[D6]` khi có model thật.

### 3.9. Tự động dùng model thật: `models.h`

```cpp
#if __has_include("traffic_sign_model_int8.h")   // nếu file model thật đã có trong repo
#include "traffic_sign_model_int8.h"
#define CE340_HAS_REAL_MODEL 1                   // thì đưa nó lên đầu danh sách
#endif
```
`#if __has_include` là lệnh của **trình biên dịch**, kiểm tra lúc build chứ không phải lúc chạy. Khi Sơn đẩy file model lên, chỉ cần build và nạp lại, **không sửa code**.

---

## 4. Firmware sản phẩm `traffic_sign_alert`: khác gì bản đo?

Phần camera, tiền xử lý, AI **dùng chung cách làm** ở mục 3. Điểm mới là chạy **mãi mãi** và có **hai việc song song**.

### 4.1. Hai task trên hai nhân

```cpp
xTaskCreatePinnedToCore(alert_task,     "alert", 6144,  nullptr, 5, nullptr, 0); // nhân 0
xTaskCreatePinnedToCore(inference_task, "infer", 16384, interp,  4, nullptr, 1); // nhân 1
```

| Task | Nhân | Làm gì |
|---|---|---|
| `inference_task` | 1 | Vòng lặp vô tận: chụp → cắt → AI → quyết định có báo không |
| `alert_task` | 0 | Vẽ OLED, nháy LED, kêu còi |

**Vì sao tách?** Kêu còi 3 bíp mất ~1 giây. Nếu làm chung một vòng lặp, trong 1 giây đó AI phải đứng chờ, bỏ lỡ biển báo kế tiếp. Tách ra thì AI không bao giờ bị chờ. Giống quán ăn: đầu bếp nấu, phục vụ bưng; đầu bếp không phải tự đi bưng.

**Hai task nói chuyện qua "hộp thư" (queue):**
- `g_alert_q`: AI gửi "phát hiện biển cấm ngược chiều!" (`xQueueSend`). Phục vụ nhận (`xQueueReceive`) rồi báo.
- `g_status_q`: hộp thư chỉ chứa **1 tin, tin mới đè tin cũ** (`xQueueOverwrite`), dùng cho FPS và tốc độ giới hạn đang nhớ. Chỉ cần số mới nhất, không cần lịch sử.

Số `6144`, `16384` là **kích thước stack** (bộ nhớ riêng của mỗi task, tính bằng byte). Số `5`, `4` là **độ ưu tiên**.

### 4.2. Chống báo nhầm: `AlertPolicy` (`alert_policy.h`)

AI có lúc đoán sai một khung lẻ (ví dụ thấy biển quảng cáo đỏ). Nếu cứ thấy là kêu thì người lái sẽ phát bực rồi tắt máy. Quy tắc:

1. Chỉ báo khi **cùng một biển** xuất hiện **3 khung liên tiếp** với điểm tin cậy **≥ 0,6**.
2. Biển còn trong khung hình thì **chỉ báo 1 lần**.
3. Cùng một biển **không báo lại trong 10 giây**.
4. Gặp biển tốc độ (40/50/60) thì **nhớ lại**, OLED hiện cố định "GIỚI HẠN 50" đến khi gặp biển tốc độ mới.

```cpp
if (top_class == candidate_) ++streak_;      // cùng biển với khung trước → tăng chuỗi
else { candidate_ = top_class; streak_ = 1; } // biển khác → đếm lại từ 1
if (streak_ < 3) return -1;                   // chưa đủ 3 khung → chưa báo
```

Code này là **C++ thuần**, không dính thư viện ESP32, nên **kiểm thử được ngay trên máy tính** (`host_tests/`, 10/10 bài pass) mà không cần bo.

### 4.3. Phát hiện camera bị che: `BlockedDetector` (`frame_quality.h`)

Mỗi khung đo **độ sáng** và **độ nét** trung bình. Nếu quá tối (< 25) hoặc quá phẳng (< 4) liên tục **2 giây**, OLED hiện "CAMERA BỊ CHE" và LED sáng liên tục. Nhìn rõ lại **1 giây** thì trở lại bình thường. Dùng 2 ngưỡng thời gian khác nhau để không bị nhảy qua nhảy lại khi đi qua bóng cây.

### 4.4. Mô phỏng khi chưa có bo: `sim_scenario.h`

Kịch bản 17 bước, ~30 giây: đường trống → biển lướt qua 2 khung (không báo) → biển điểm thấp (không báo) → biển thật 2 giây (báo) → gặp lại sau 1 giây (không báo vì chưa qua 10 giây) → che camera...
Thay camera bằng ảnh giả + kết quả AI giả, rồi chạy **đúng code thật** của `AlertPolicy` và `BlockedDetector`. Chạy trên máy tính bằng `host_tests/sim_run.cpp`, hoặc trên Wokwi (trình giả lập ESP32 trên web).

> **Nếu hỏi "mô phỏng có thay được bo thật không?"** Không. Mô phỏng kiểm tra **logic quyết định** (khi nào báo, khi nào im). Bo thật mới đo được **tốc độ, RAM, dòng điện**, và mới lộ lỗi phần cứng như lỗi khay ảnh camera tìm ra ngày 28/11.

---

## 5. Những cách làm tốt hơn nên biết (hướng cải tiến)

| Hiện tại | Có thể tốt hơn | Khi nào cần |
|---|---|---|
| Chụp cả khung VGA rồi cắt ô 160×160 bằng CPU | Dùng tính năng **cắt ngay trên cảm biến** (sensor windowing) để camera chỉ gửi vùng cần | Nếu chọn phương án C mà FPS không đạt: chụp đang chiếm ~119 ms/khung |
| Nhịp camera 20 MHz | Thử tăng nhịp XCLK hoặc giảm độ phân giải | Camera là nút thắt (mục 3.7) |
| Thu nhỏ nearest-neighbor | Bilinear (pha trộn 4 điểm): ảnh mịn hơn, chậm hơn | Nếu model kém chính xác do ảnh răng cưa |
| Model phân loại (đoán 1 biển/khung) | Model phát hiện vật thể (SSD/YOLO, tìm nhiều biển + vị trí) | Đã có code giải mã SSD trong `model_output.h`; tuỳ model Sơn chốt |
| Một vòng tuần tự: chụp → AI | Thêm task riêng cho camera | Nếu muốn ép thêm vài FPS; hiện double buffering đã che phần lớn thời gian chụp |
| Thư viện TFLM | **ESP-DL** (thư viện AI của Espressif, tận dụng lệnh vector của ESP32-S3) | Khi cần nhanh hơn nữa; phải đổi định dạng model, tốn công |

---

## 6. Câu hỏi Thầy có thể hỏi — trả lời ngắn

| Câu hỏi | Trả lời |
|---|---|
| Vì sao chọn ESP32-S3 mà không phải ESP32 thường? | S3 có lệnh vector tăng tốc AI, hỗ trợ PSRAM 8 MB dạng Octal nhanh, và có USB sẵn. ESP32 thường chạy model chậm hơn nhiều. |
| Model nằm ở đâu khi chạy? | File model (trọng số) nằm trong **Flash**. Vùng tính toán (Tensor Arena) nằm trong **SRAM** nếu vừa, không thì **PSRAM**. |
| Vì sao dùng RGB565 mà không dùng JPEG? | JPEG phải giải nén trước khi đưa vào AI, tốn thêm hàng chục ms. RGB565 đưa thẳng vào được, chỉ tốn RAM hơn (PSRAM 8 MB thừa sức). |
| Vì sao cắt ROI góc trên-phải? | Ở Việt Nam đi bên phải, biển báo đặt lề phải phía trên. Cắt vùng đó vừa bỏ bớt vùng thừa, vừa giữ biển xa đủ to để AI nhận ra. |
| FPS đo được bao nhiêu? | Với model giả: QVGA ~11,8 FPS, VGA ~5,6 FPS. Khi đó camera là nút thắt. Số với model thật sẽ có ở `[D6]`. |
| Làm sao biết đo chính xác? | Bấm giờ bằng bộ đếm µs của chip, warm-up 3 lần, lấy trung bình 20–30 lần, in cả giá trị chậm nhất (max). |
| Báo nhầm thì sao? | Phải đủ 3 khung liên tiếp, điểm ≥ 0,6; mỗi biển 1 lần; cùng biển cách nhau ≥ 10 giây. Logic này có kiểm thử tự động. |
| Camera bị che/bẩn thì sao? | Đo độ sáng và độ nét mỗi khung; quá tối/quá mờ 2 giây thì báo "CAMERA BỊ CHE" thay vì im lặng. |
| Gặp lỗi gì khi chạy bo thật? | Lỗi đổi độ phân giải camera làm mất hết ảnh. Nguyên nhân: khay ảnh cấp theo cỡ lúc bật. Sửa bằng cách tắt và bật lại camera mỗi lần đổi cỡ. |
