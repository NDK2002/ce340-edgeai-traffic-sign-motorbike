// Firmware cảnh báo biển báo - CE340 Edge AI Traffic Sign (ESP32-S3-CAM N16R8)
//
// Đây là chương trình demo thật (khác mock_inference_test chỉ để đo):
//   camera → cắt vùng ROI góc trên-phải → model (classifier hoặc MobileNetV2-SSD, tự nhận) → quy tắc chống báo nhầm → OLED + LED + buzzer
//
// Chia 2 task để cảnh báo không làm chậm nhận diện:
//   - inference_task (core 1): chụp, kiểm tra camera bị che, tiền xử lý, Invoke, quyết định có báo không.
//   - alert_task     (core 0): vẽ OLED, nháy LED, kêu buzzer, đọc nút tắt tiếng.
//
// Log Serial (lọc bằng grep '^CSV,'):
//   CSV,status,...   mỗi giây: FPS, lớp đoán, điểm, độ sáng/độ nét ảnh, trạng thái camera
//   CSV,alert,...    mỗi lần cảnh báo → dùng để đếm báo đúng / báo nhầm khi phát lại video demo
//   CSV,blocked,...  khi camera bị che / hết bị che
//   CSV,pred,...     mỗi khung có Invoke: top-2 lớp, điểm nền, thời gian xử lý khung
//   CSV,mark,...     nhấn nút 2 lần: mốc đồng bộ log với video
//   CSV,aim,...      nhấn nút 4 lần: bật/tắt chế độ ngắm camera trên OLED

#include <algorithm>
#include <cinttypes>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <new>

#include "esp_camera.h"
#include "esp_heap_caps.h"
#include "esp_log.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/queue.h"
#include "freertos/semphr.h"
#include "freertos/task.h"

#include "tensorflow/lite/micro/micro_interpreter.h"
#include "tensorflow/lite/micro/micro_mutable_op_resolver.h"
#include "tensorflow/lite/micro/schema/schema_generated.h"

#include "board_pins.h"     // mock_inference_test/src
#include "models.h"         // mock_inference_test/src
#include "buzzer_alert.h"   // peripherals_test/src (Hôn)
#include "led_alert.h"      // peripherals_test/src (Hôn)
#include "sh1106_oled.h"    // peripherals_test/src (Hôn)
#include "sign_icons.h"     // peripherals_test/src (Hôn): kSigns[kNumSigns] + icon 32x32
#include "camera_sensor.h"  // mock_inference_test/src
#include "alert_policy.h"
#include "frame_quality.h"
#include "model_output.h"
#include "i2c_scan.h"
#include "sim_scenario.h"
#include "roi_proposals.h"
#include "aim_preview.h"
#include "button_gesture.h"

// CE340_SIM=1 (env "wokwi" trong platformio.ini): không dùng camera, thay bằng ảnh giả + kịch bản
// trong sim_scenario.h. Mọi phần còn lại (model, chống báo nhầm, OLED/LED/buzzer) chạy như thật.
#ifndef CE340_SIM
#define CE340_SIM 0
#endif
// Opt-in experiment: build -e esp32s3_auto_roi. Validate on the real board first.
#ifndef CE340_AUTO_ROI
#define CE340_AUTO_ROI 0
#endif
// 1 = chụp QVGA 320×240 (phương án B, env esp32s3_qvga). 0 = VGA 640×480 (phương án C, mặc định).
#ifndef CE340_FRAME_QVGA
#define CE340_FRAME_QVGA 0
#endif
// 1 = chụp QQVGA 160×120, ROI 80 góc trên-phải (cùng góc nhìn với QVGA + ROI 160). Cho model input nhỏ (64),
// camera chụp ít byte hơn nên không còn là nút cổ chai FPS. Env esp32s3_qqvga.
#ifndef CE340_FRAME_QQVGA
#define CE340_FRAME_QQVGA 0
#endif
// AUTO_ROI: số vùng ứng viên tối đa được Invoke mỗi khung. Mỗi vùng thêm = thêm nguyên 1 lần Invoke.
#ifndef CE340_ROI_MAX_INVOKES
#define CE340_ROI_MAX_INVOKES 2
#endif
// Chống nhòe khi xe chạy (chưa hiệu chỉnh ngoài đường - xem cột brightness/sharpness trong CSV,status):
//   CE340_AE_LEVEL: -2..2, âm = ảnh tối hơn nhưng thời gian phơi sáng ngắn hơn → ít nhòe hơn.
//   CE340_MANUAL_AEC: 0 = phơi sáng tự động; >0 = đặt tay giá trị phơi sáng (OV2640: 0..1200), thử 150-300 ban ngày.
#ifndef CE340_AE_LEVEL
#define CE340_AE_LEVEL -1
#endif
#ifndef CE340_MANUAL_AEC
#define CE340_MANUAL_AEC 0
#endif
// Debug: mỗi ~6 s in 1 khung (thu nhỏ 1/2, RGB565 base64) ra Serial để xem camera thực sự thấy gì
// (tools/roi_dump_view.py dựng lại ảnh kèm khung ROI). Làm chậm FPS, KHÔNG dùng để đo. Env esp32s3_qvga_dump.
#ifndef CE340_DUMP_FRAME
#define CE340_DUMP_FRAME 0
#endif
// Debug: mỗi ~8 s in nguyên tensor đầu vào model (sau crop ROI + resize + lượng tử hoá) ra Serial, ngay trước
// dòng CSV,pred của chính khung đó. Dùng để so bo với máy tính trên cùng một đầu vào. Env esp32s3_qvga_dumpin.
#ifndef CE340_DUMP_INPUT
#define CE340_DUMP_INPUT 0
#endif
#if CE340_DUMP_FRAME || CE340_DUMP_INPUT
#include "mbedtls/base64.h"
#endif
// 1 = in CSV,pred cho mỗi khung có Invoke (~3 dòng/giây với S8, không đáng kể ở 115200 baud).
#ifndef CE340_LOG_PRED
#define CE340_LOG_PRED 1
#endif

namespace {

const char *TAG = "alert";

// Cấu hình
constexpr size_t kAppModel = 0;               // chỉ số trong kModels (models.h)
constexpr framesize_t kFrame = CE340_FRAME_QQVGA ? FRAMESIZE_QQVGA
                                : CE340_FRAME_QVGA ? FRAMESIZE_QVGA : FRAMESIZE_VGA;  // B hoặc C
constexpr int kRoiSide = CE340_FRAME_QQVGA ? 80 : 160;  // 0 = dùng cả khung hình rồi thu nhỏ (phương án A)
constexpr uint32_t kAlertShowMs = 3000;       // giữ màn hình cảnh báo bao lâu
constexpr int64_t kStatusPeriodUs = 1000000;  // in CSV,status và cập nhật FPS mỗi giây
constexpr size_t kProbeArenaSize = 2 * 1024 * 1024;
// SRAM trong phải chừa lại cho driver camera (~35 KB đo ở D6), stack 2 task (22 KB), hàng đợi, OLED.
// Arena chỉ đặt ở SRAM nếu sau khi cấp vẫn còn ít nhất chừng này; không thì dùng PSRAM (chậm hơn).
// Lưu ý: ROI classifier S8 cần arena ~396 KB (log bo 12/12) > ~314 KB SRAM trống lúc khởi động → vẫn ở PSRAM;
// muốn vào SRAM phải giảm arena (input nhỏ hơn / alpha nhỏ hơn).
constexpr size_t kSramReserveBytes = 80 * 1024;
constexpr int kNumSignClasses = kNumSigns;     // 10 lớp trong classes.yaml (lớp nền / "không phải biển" nằm sau)

// Thông điệp giữa 2 task
enum class MsgKind : uint8_t { kSign, kBlocked, kUnblocked };
struct AlertMsg {
  MsgKind kind;
  int cls;
  float score;
};
struct StatusMsg {
  float fps = 0;
  int speed_cls = -1;
  int top = -1;          // lớp đoán ở khung gần nhất (kể cả nền)
  float score = 0;
  float frame_ms = 0;    // thời gian xử lý trung bình 1 khung trong giây vừa qua
};

QueueHandle_t g_alert_q = nullptr;
QueueHandle_t g_status_q = nullptr;  // hộp thư 1 phần tử, ghi đè (xQueueOverwrite)

// Ngoại vi (driver của Hôn)
ce340::SH1106Oled g_oled(I2C_NUM_0, PIN_OLED_SDA, PIN_OLED_SCL);
ce340::BuzzerAlert g_buzzer(PIN_BUZZER);  // dùng LEDC_TIMER_0 / CHANNEL_0
ce340::LedAlert g_led(static_cast<gpio_num_t>(PIN_ALERT_LED));
ce340::MuteButton g_btn(static_cast<gpio_num_t>(PIN_BUTTON));
bool g_oled_ok = false;

// Chế độ ngắm: task nhận diện ghi ảnh thu nhỏ vào g_aim, task cảnh báo chép ra g_aim_view rồi vẽ OLED.
ce340::AimFrame *g_aim = nullptr;       // PSRAM, bảo vệ bằng g_aim_mtx
ce340::AimFrame *g_aim_view = nullptr;  // PSRAM, chỉ task cảnh báo dùng
SemaphoreHandle_t g_aim_mtx = nullptr;
volatile bool g_aim_on = false;

int64_t now_us() { return esp_timer_get_time(); }
uint32_t now_ms() { return static_cast<uint32_t>(esp_timer_get_time() / 1000); }

bool is_high(int cls) { return std::strcmp(kSigns[cls].alert_level, "high") == 0; }

// Màn hình OLED

void draw_status_bar(const StatusMsg &st) {
  char line[32];
  std::snprintf(line, sizeof(line), "FPS%.1f %3dms COI:%s", st.fps, static_cast<int>(st.frame_ms + 0.5f),
                g_buzzer.is_muted() ? "TAT" : "BAT");
  g_oled.draw_line_h(0, 52, 128);
  g_oled.draw_string(1, 55, line);
}

const char *short_name(int cls);

// Màn chờ: biển tốc độ đang nhớ (trái) + dự đoán realtime của model (phải), không tiêu đề.
void render_idle(const StatusMsg &st) {
  g_oled.clear();
  char line[24];
  if (st.speed_cls >= 0) {
    g_oled.draw_bitmap_32x32(4, 6, kSigns[st.speed_cls].bitmap);
    g_oled.draw_rect(2, 4, 36, 36, false);
    g_oled.draw_string(2, 42, "TOC DO");
  } else {
    g_oled.draw_rect(2, 4, 36, 36, false);
    g_oled.draw_string(14, 18, "--");
    g_oled.draw_string(2, 42, "TOC DO");
  }
  g_oled.draw_line_v(44, 0, 50);
  g_oled.draw_string(50, 4, "MODEL THAY");
  g_oled.draw_string(50, 18, short_name(st.top));
  std::snprintf(line, sizeof(line), "%3d%%", std::min(100, static_cast<int>(st.score * 100 + 0.5f)));
  g_oled.draw_string(50, 32, line);
  const int bar = std::clamp(static_cast<int>(st.score * 52), 0, 52);
  g_oled.draw_rect(74, 32, 54, 8, false);
  if (bar > 0) g_oled.draw_rect(75, 33, bar, 6, true);
  draw_status_bar(st);
  g_oled.update();
}

void render_sign(int cls, const StatusMsg &st) {
  const SignInfo &s = kSigns[cls];
  g_oled.clear();
  char header[24];
  std::snprintf(header, sizeof(header), "!! %s", s.qcvn);
  g_oled.draw_string(2, 2, header);
  g_oled.draw_line_h(0, 12, 128);
  g_oled.draw_bitmap_32x32(4, 16, s.bitmap);
  g_oled.draw_rect(2, 14, 36, 36, false);
  g_oled.draw_string(42, 18, s.name_vi);
  g_oled.draw_string(42, 34, is_high(cls) ? "NGUY HIEM!" : "CHU Y");
  draw_status_bar(st);
  g_oled.update();
}

void render_blocked(const StatusMsg &st) {
  g_oled.clear();
  g_oled.draw_rect(0, 0, 128, 50, false);
  g_oled.draw_string(16, 10, "CAMERA BI CHE");
  g_oled.draw_string(22, 24, "HOAC QUA TOI");
  g_oled.draw_string(10, 38, "KHONG NHAN DIEN");
  draw_status_bar(st);
  g_oled.update();
}

void render_message(const char *l1, const char *l2) {
  if (!g_oled_ok) return;
  g_oled.clear();
  g_oled.draw_rect(0, 0, 128, 64, false);
  g_oled.draw_string(8, 18, l1);
  g_oled.draw_string(8, 34, l2);
  g_oled.update();
}

const char *short_name(int cls) {
  if (cls >= 0 && cls < kNumSignClasses) return kSigns[cls].qcvn;
  return cls == kNumSignClasses ? "NEN" : "--";
}

void oled_set(int x, int y, bool on) { g_oled.set_pixel(x, y, on); }

// view 0: cả khung (khung ROI) + ô ROI nhỏ. view 1: ô ROI 64x64 kèm dấu góc cỡ biển lúc train (~70% ô).
void render_aim(const ce340::AimFrame &f, int view) {
  using ce340::AimFrame;
  g_oled.clear();
  char line[24];
  if (view == 0) {
    ce340::aim_dither(&f.full[0][0], AimFrame::kFullW, AimFrame::kFullH, 0, 0, AimFrame::kFullW, AimFrame::kFullH,
                      oled_set);
    g_oled.draw_rect(f.roi_x, f.roi_y, f.roi_w, f.roi_h, false, true);
    if (f.roi_w > 2 && f.roi_h > 2) g_oled.draw_rect(f.roi_x + 1, f.roi_y + 1, f.roi_w - 2, f.roi_h - 2, false, false);
    ce340::aim_dither(&f.roi[0][0], AimFrame::kRoiSide, AimFrame::kRoiSide, 88, 0, 40, 40, oled_set);
    g_oled.draw_string(88, 44, short_name(f.top));
    std::snprintf(line, sizeof(line), "%02d %.1f", std::min(99, static_cast<int>(f.score * 100 + 0.5f)), f.fps);
    g_oled.draw_string(88, 55, line);
  } else {
    ce340::aim_dither(&f.roi[0][0], AimFrame::kRoiSide, AimFrame::kRoiSide, 0, 0, 64, 64, oled_set);
    constexpr int a = 10, b = 53, k = 6;
    for (int c = 0; c < 4; ++c) {
      const int x = (c & 1) ? b : a, y = (c & 2) ? b : a;
      const int dx = (c & 1) ? -1 : 1, dy = (c & 2) ? -1 : 1;
      for (int i = 0; i < k; ++i) {
        oled_set(x + dx * i, y, true);
        oled_set(x, y + dy * i, true);
        oled_set(x + dx * i, y + dy, false);
        oled_set(x + dx, y + dy * i, false);
      }
    }
    g_oled.draw_string(67, 2, "ROI MODEL");
    g_oled.draw_string(67, 14, short_name(f.top));
    std::snprintf(line, sizeof(line), "S %.2f", f.score);
    g_oled.draw_string(67, 26, line);
    std::snprintf(line, sizeof(line), "FPS %.1f", f.fps);
    g_oled.draw_string(67, 38, line);
    std::snprintf(line, sizeof(line), "N%.0f B%.0f", f.sharpness, f.brightness);
    g_oled.draw_string(67, 50, line);
  }
  g_oled.update();
}

// Task cảnh báo (core 0)

void alert_task(void *) {
  StatusMsg st;
  bool blocked = false;
  int showing = -1;
  int64_t show_until = 0, next_redraw = 0;
  ce340::ButtonGesture gesture;
  bool aim = false;
  int aim_view = 0, marks = 0;
  uint32_t aim_seq = 0;

  for (;;) {
    AlertMsg m;
    if (xQueueReceive(g_alert_q, &m, pdMS_TO_TICKS(aim ? 20 : 50)) == pdTRUE) {
      xQueuePeek(g_status_q, &st, 0);
      if (m.kind == MsgKind::kSign) {
        if (!aim) {  // đang ngắm: chỉ ghi log (đã in ở task nhận diện), không chiếm OLED/còi
          showing = m.cls;
          show_until = now_us() + kAlertShowMs * 1000LL;
          if (g_oled_ok) render_sign(m.cls, st);
          if (is_high(m.cls)) {
            g_led.alert_high();
            g_buzzer.alert_high();
          } else {
            g_led.alert_medium();
            g_buzzer.alert_medium();
          }
        }
      } else if (m.kind == MsgKind::kBlocked) {
        blocked = true;
        showing = -1;
        if (!aim) {
          g_led.on();  // LED sáng liên tục khi camera bị che
          if (g_oled_ok) render_blocked(st);
          g_buzzer.alert_medium();
        }
      } else {
        blocked = false;
        g_led.off();
      }
      next_redraw = 0;
    }

    xQueuePeek(g_status_q, &st, 0);

    const int presses = gesture.update(g_btn.is_pressed(), now_ms());
    if (presses == 1) {
      if (aim) {
        aim_view ^= 1;
        aim_seq = 0;
      } else {
        g_buzzer.set_mute(!g_buzzer.is_muted());
        ESP_LOGW(TAG, "Nút: %s buzzer", g_buzzer.is_muted() ? "TẮT" : "BẬT");
        next_redraw = 0;
      }
    } else if (presses == 2) {
      ++marks;
      std::printf("CSV,mark,%" PRIu32 ",%d\n", now_ms(), marks);
      if (!aim) {
        char l2[24];
        std::snprintf(l2, sizeof(l2), "Moc so %d", marks);
        render_message("DA GHI MOC LOG", l2);
        next_redraw = now_us() + 1000000;
      }
    } else if (presses >= 4 && g_aim) {
      aim = !aim;
      g_aim_on = aim;
      aim_seq = 0;
      showing = -1;
      std::printf("CSV,aim,%" PRIu32 ",%d\n", now_ms(), aim ? 1 : 0);
      if (aim) {
        g_led.off();
        render_message("CHE DO NGAM", "Nhan 1: doi kieu xem");
      } else {
        if (blocked) g_led.on();
        next_redraw = 0;
      }
    }

    const int64_t t = now_us();
    if (aim) {
      if (g_oled_ok && t >= next_redraw && xSemaphoreTake(g_aim_mtx, 0) == pdTRUE) {
        const bool fresh = g_aim->seq != aim_seq;
        if (fresh) {
          std::memcpy(g_aim_view, g_aim, sizeof(ce340::AimFrame));
          aim_seq = g_aim->seq;
        }
        xSemaphoreGive(g_aim_mtx);
        if (fresh) render_aim(*g_aim_view, aim_view);
        next_redraw = t + 100000;
      }
      continue;
    }
    if (showing >= 0 && t >= show_until) {
      showing = -1;
      next_redraw = 0;
    }
    if (g_oled_ok && t >= next_redraw) {
      if (blocked) {
        render_blocked(st);
      } else if (showing >= 0) {
        render_sign(showing, st);
      } else {
        render_idle(st);
      }
      next_redraw = t + 500000;
    }
  }
}

// Camera

// Rút ngắn thời gian phơi sáng để giảm nhòe khi xe chạy/rung; bù lại bằng gain (ảnh nhiễu hơn khi tối).
void limit_motion_blur() {
  sensor_t *s = esp_camera_sensor_get();
  if (!s) return;
  s->set_gainceiling(s, GAINCEILING_16X);  // cho AEC dùng gain thay vì kéo dài phơi sáng
  s->set_ae_level(s, CE340_AE_LEVEL);
#if CE340_MANUAL_AEC > 0
  s->set_exposure_ctrl(s, 0);
  s->set_aec_value(s, CE340_MANUAL_AEC);
#endif
  std::printf("CSV,camtune,ae_level=%d,manual_aec=%d,gainceiling=16x\n", CE340_AE_LEVEL, CE340_MANUAL_AEC);
}

bool init_camera() {
#if CE340_SIM
  ESP_LOGW(TAG, "CHẾ ĐỘ MÔ PHỎNG: không dùng camera, chạy kịch bản %u bước (%.1f giây/vòng)",
           (unsigned)ce340::kSimSteps, ce340::sim_cycle_ms() / 1000.0);
  return true;
#endif
  camera_config_t c = {};
  c.pin_pwdn = CAM_PIN_PWDN;
  c.pin_reset = CAM_PIN_RESET;
  c.pin_xclk = CAM_PIN_XCLK;
  c.pin_sccb_sda = CAM_PIN_SIOD;
  c.pin_sccb_scl = CAM_PIN_SIOC;
  c.pin_d7 = CAM_PIN_D7;
  c.pin_d6 = CAM_PIN_D6;
  c.pin_d5 = CAM_PIN_D5;
  c.pin_d4 = CAM_PIN_D4;
  c.pin_d3 = CAM_PIN_D3;
  c.pin_d2 = CAM_PIN_D2;
  c.pin_d1 = CAM_PIN_D1;
  c.pin_d0 = CAM_PIN_D0;
  c.pin_vsync = CAM_PIN_VSYNC;
  c.pin_href = CAM_PIN_HREF;
  c.pin_pclk = CAM_PIN_PCLK;
  c.xclk_freq_hz = 20000000;
  // Buzzer (driver của Hôn) đã chiếm LEDC_TIMER_0 / CHANNEL_0 → camera dùng timer/kênh 1,
  // nếu trùng thì xung clock của camera bị buzzer ghi đè và camera mất ảnh.
  c.ledc_timer = LEDC_TIMER_1;
  c.ledc_channel = LEDC_CHANNEL_1;
  c.pixel_format = PIXFORMAT_RGB565;
  c.frame_size = kFrame;
  c.jpeg_quality = 12;
  c.fb_count = 2;
  c.fb_location = CAMERA_FB_IN_PSRAM;
  c.grab_mode = CAMERA_GRAB_LATEST;
  const esp_err_t err = esp_camera_init(&c);
  if (err != ESP_OK) {
    ESP_LOGE(TAG, "Camera init lỗi 0x%x - kiểm tra cáp camera / board_pins.h", err);
    return false;
  }
  ce340::tune_camera_sensor();  // OV2640 / OV3660 / OV5640: in tên + chỉnh chiều ảnh
  limit_motion_blur();
  return true;
}

// Tiền xử lý (cùng cách với mock_inference_test)

struct InputSpec {
  int w = 0, h = 0, c = 0;
  TfLiteType type = kTfLiteNoType;
};

bool input_spec(const TfLiteTensor *t, InputSpec &s) {
  if (!t || t->dims->size != 4) return false;
  s.h = t->dims->data[1];
  s.w = t->dims->data[2];
  s.c = t->dims->data[3];
  s.type = t->type;
  const bool ok = s.type == kTfLiteInt8 || s.type == kTfLiteUInt8 || s.type == kTfLiteFloat32;
  return ok && (s.c == 1 || s.c == 3);
}

struct PixelLut {
  int8_t i8[256];
  uint8_t u8[256];
  float f32[256];
};

void build_lut(const TfLiteTensor *t, InputNorm norm, PixelLut &lut) {
  const float scale = t->params.scale;
  const int zp = t->params.zero_point;
  for (int v = 0; v < 256; ++v) {
    const float x = (norm == NORM_MINUS1_TO_1) ? (v / 127.5f - 1.0f) : (v / 255.0f);
    lut.f32[v] = x;
    if (scale > 0.0f) {
      const long q = lroundf(x / scale) + zp;
      lut.i8[v] = static_cast<int8_t>(std::clamp(q, -128L, 127L));
      lut.u8[v] = static_cast<uint8_t>(std::clamp(q, 0L, 255L));
    } else {
      lut.i8[v] = static_cast<int8_t>(v - 128);
      lut.u8[v] = static_cast<uint8_t>(v);
    }
  }
}

struct Rect {
  int x, y, w, h;
};

Rect roi_rect(int fw, int fh, int side) {
  if (side <= 0) return {0, 0, fw, fh};
  const int s = std::min(side, std::min(fw, fh));
  return {fw - s, 0, s, s};  // góc trên-phải: biển báo ở lề phải, phía trên
}

template <typename T>
void crop_resize(const uint8_t *src, int src_w, const Rect &r, const InputSpec &s, const T *lut, T *dst) {
  for (int dy = 0; dy < s.h; ++dy) {
    const uint8_t *row = src + static_cast<size_t>(r.y + dy * r.h / s.h) * src_w * 2;
    for (int dx = 0; dx < s.w; ++dx) {
      const int sx = r.x + dx * r.w / s.w;
      const uint8_t hi = row[sx * 2], lo = row[sx * 2 + 1];
      const uint8_t rr = hi & 0xF8;
      const uint8_t gg = static_cast<uint8_t>(((hi & 0x07) << 5) | ((lo & 0xE0) >> 3));
      const uint8_t bb = static_cast<uint8_t>((lo & 0x1F) << 3);
      if (s.c == 3) {
        *dst++ = lut[rr];
        *dst++ = lut[gg];
        *dst++ = lut[bb];
      } else {
        *dst++ = lut[(rr * 77 + gg * 150 + bb * 29) >> 8];
      }
    }
  }
}

bool preprocess_rect(const camera_fb_t *fb, const InputSpec &s, const PixelLut &lut, TfLiteTensor *in,
                     const Rect &r) {
  if (fb->format != PIXFORMAT_RGB565) return false;
  switch (s.type) {
    case kTfLiteInt8: crop_resize(fb->buf, fb->width, r, s, lut.i8, in->data.int8); return true;
    case kTfLiteUInt8: crop_resize(fb->buf, fb->width, r, s, lut.u8, in->data.uint8); return true;
    case kTfLiteFloat32: crop_resize(fb->buf, fb->width, r, s, lut.f32, in->data.f); return true;
    default: return false;
  }
}

bool preprocess(const camera_fb_t *fb, const InputSpec &s, const PixelLut &lut, TfLiteTensor *in) {
  return preprocess_rect(fb, s, lut, in, roi_rect(fb->width, fb->height, kRoiSide));
}

#if CE340_DUMP_FRAME || CE340_DUMP_INPUT
void print_base64(const unsigned char *b64, size_t len) {
  for (size_t off = 0; off < len; off += 1024) {
    std::fwrite(b64 + off, 1, std::min<size_t>(1024, len - off), stdout);
    std::fflush(stdout);
    vTaskDelay(1);
  }
  std::printf("\n");
}
#endif

#if CE340_DUMP_FRAME
// Chỉ sao chép khi còn giữ framebuffer. Mã hoá và gửi sau khi trả camera.
struct FrameDump {
  int w, h;
  Rect roi;
  uint8_t *raw;
};

FrameDump copy_frame(const camera_fb_t *fb) {
  const int w = fb->width / 2, h = fb->height / 2;
  auto *raw = static_cast<uint8_t *>(heap_caps_malloc(size_t(w) * h * 2, MALLOC_CAP_SPIRAM));
  if (!raw) return {};
  for (int y = 0; y < h; ++y) {
    const uint8_t *row = fb->buf + static_cast<size_t>(y * 2) * fb->width * 2;
    for (int x = 0; x < w; ++x) {
      raw[(y * w + x) * 2] = row[x * 4];
      raw[(y * w + x) * 2 + 1] = row[x * 4 + 1];
    }
  }
  return {w, h, roi_rect(fb->width, fb->height, kRoiSide), raw};
}

void dump_frame(const FrameDump &frame, uint32_t t_ms) {
  const size_t len = size_t(frame.w) * frame.h * 2;
  const size_t cap = (len + 2) / 3 * 4 + 1;
  auto *b64 = static_cast<unsigned char *>(heap_caps_malloc(cap, MALLOC_CAP_SPIRAM));
  size_t olen = 0;
  if (b64 && mbedtls_base64_encode(b64, cap, &olen, frame.raw, len) == 0) {
    const Rect &r = frame.roi;
    std::printf("DUMP,%" PRIu32 ",%d,%d,%d,%d,%d,%d,", t_ms, frame.w, frame.h, r.x, r.y, r.w, r.h);
    print_base64(b64, olen);
  }
  heap_caps_free(frame.raw);
  heap_caps_free(b64);
}
#endif

#if CE340_DUMP_INPUT
// Dòng: DUMPIN,<t_ms>,<h>,<w>,<c>,<scale>,<zero_point>,<base64 tensor đầu vào>
void dump_input(const TfLiteTensor *in, uint32_t t_ms) {
  const size_t n = in->bytes;
  const size_t cap = (n + 2) / 3 * 4 + 1;
  unsigned char *b64 = static_cast<unsigned char *>(heap_caps_malloc(cap, MALLOC_CAP_SPIRAM));
  if (!b64) return;
  size_t olen = 0;
  if (mbedtls_base64_encode(b64, cap, &olen, in->data.uint8, n) == 0) {
    std::printf("DUMPIN,%" PRIu32 ",%d,%d,%d,%.7f,%d,", t_ms, in->dims->data[1], in->dims->data[2],
                in->dims->data[3], static_cast<double>(in->params.scale), static_cast<int>(in->params.zero_point));
    print_base64(b64, olen);
  }
  heap_caps_free(b64);
}
#endif

// Giải mã đầu ra (model_output.h)

ce340::TensorView view_of(const TfLiteTensor *t) {
  ce340::TensorView v;
  v.data = t->data.raw;
  v.type = t->type == kTfLiteInt8    ? ce340::ElemType::kInt8
           : t->type == kTfLiteUInt8 ? ce340::ElemType::kUInt8
                                     : ce340::ElemType::kFloat32;
  v.scale = t->params.scale;
  v.zero_point = t->params.zero_point;
  v.ndims = std::min(t->dims->size, 4);
  for (int i = 0; i < v.ndims; ++i) v.dims[i] = t->dims->data[i];
  return v;
}

ce340::OutputLayout g_layout;
float *g_anchors = nullptr;  // chỉ dùng với SSD: số anchor × 4 float (cx, cy, w, h)
ce340::RoiProposer *g_roi_proposer = nullptr;

// Nhận dạng model là classifier hay MobileNetV2-SSD theo shape đầu ra. Với SSD sinh sẵn bảng anchor.
bool setup_decoder(tflite::MicroInterpreter *interp, const ModelEntry &m) {
  const size_t n_out = interp->outputs_size();
  ce340::TensorView outs[2];
  for (size_t i = 0; i < std::min<size_t>(n_out, 2); ++i) outs[i] = view_of(interp->output(i));
  const TfLiteTensor *in = interp->input(0);
  const int in_h = in->dims->size == 4 ? in->dims->data[1] : 0;
  const int in_w = in->dims->size == 4 ? in->dims->data[2] : 0;
  g_layout = ce340::detect_layout(outs, static_cast<int>(n_out), in_h, in_w, kNumSignClasses);
  if (g_layout.kind == ce340::OutputKind::kUnknown) {
    ESP_LOGE(TAG, "[%s] đầu ra không hỗ trợ: %s", m.name, g_layout.error);
    return false;
  }
  if (g_layout.kind == ce340::OutputKind::kSsd) {
    const size_t bytes = static_cast<size_t>(g_layout.anchors) * 4 * sizeof(float);
    g_anchors = static_cast<float *>(heap_caps_malloc(bytes, MALLOC_CAP_SPIRAM));
    if (!g_anchors) g_anchors = static_cast<float *>(heap_caps_malloc(bytes, MALLOC_CAP_8BIT));
    if (!g_anchors) {
      ESP_LOGE(TAG, "[%s] không đủ RAM cho %d anchor", m.name, g_layout.anchors);
      return false;
    }
    ce340::ssd_build_anchors(in_h, g_anchors);
  }
#if CE340_AUTO_ROI && !CE340_SIM
  if (g_layout.kind != ce340::OutputKind::kClassifier || outs[0].last_dim() != kNumSignClasses + 1) {
    ESP_LOGE(TAG, "AUTO_ROI requires a %d-class classifier including background; refusing fixed-ROI fallback",
             kNumSignClasses + 1);
    return false;
  }
  void *roi_memory = heap_caps_malloc(sizeof(ce340::RoiProposer), MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
  if (!roi_memory) {
    ESP_LOGE(TAG, "AUTO_ROI: cannot allocate %u bytes in PSRAM", static_cast<unsigned>(sizeof(ce340::RoiProposer)));
    return false;
  }
  g_roi_proposer = new (roi_memory) ce340::RoiProposer();
#endif
  std::printf("CSV,model,%s,%s,%dx%d,%d,%u\n", m.name, ce340::kind_name(g_layout.kind), in_w, in_h, g_layout.anchors,
              m.len);
  return true;
}

// Kết quả 1 khung: lớp có điểm cao nhất (classifier) hoặc phát hiện tốt nhất (SSD).
ce340::Detection decode(tflite::MicroInterpreter *interp) {
  if (g_layout.kind == ce340::OutputKind::kSsd) {
    return ce340::ssd_best(view_of(interp->output(g_layout.cls_index)), view_of(interp->output(g_layout.box_index)),
                           g_anchors, kNumSignClasses);
  }
  return ce340::classify(view_of(interp->output(0)));
}

// Model

using OpResolver = tflite::MicroMutableOpResolver<24>;

OpResolver &resolver() {
  static OpResolver r;
  static bool ready = false;
  if (!ready) {
    r.AddConv2D();
    r.AddDepthwiseConv2D();
    r.AddMaxPool2D();
    r.AddAveragePool2D();
    r.AddMean();
    r.AddFullyConnected();
    r.AddReshape();
    r.AddSoftmax();
    r.AddQuantize();
    r.AddDequantize();
    r.AddAdd();
    r.AddMul();
    r.AddSub();
    r.AddPad();
    r.AddRelu();
    r.AddRelu6();
    r.AddHardSwish();
    r.AddLogistic();
    r.AddConcatenation();
    ready = true;
  }
  return r;
}

// Dò arena cần dùng bằng PSRAM, rồi chuyển sang SRAM trong (nhanh hơn) nếu vừa.
tflite::MicroInterpreter *load_model(const ModelEntry &m) {
  const tflite::Model *model = tflite::GetModel(m.data);
  if (model->version() != TFLITE_SCHEMA_VERSION) {
    ESP_LOGE(TAG, "[%s] schema model khác TFLM", m.name);
    return nullptr;
  }
  size_t used = 0;
  {
    size_t probe_size = kProbeArenaSize;
    auto *probe = static_cast<uint8_t *>(heap_caps_aligned_alloc(16, probe_size, MALLOC_CAP_SPIRAM));
    if (!probe) {  // không có PSRAM (bản mô phỏng Wokwi) → dò trong SRAM, đủ cho model nhỏ
      probe_size = heap_caps_get_largest_free_block(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT) * 3 / 4;
      probe = static_cast<uint8_t *>(heap_caps_aligned_alloc(16, probe_size, MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT));
    }
    if (!probe) return nullptr;
    tflite::MicroInterpreter tmp(model, resolver(), probe, probe_size);
    if (tmp.AllocateTensors() == kTfLiteOk) used = tmp.arena_used_bytes();
    heap_caps_free(probe);
  }
  if (used == 0) {
    ESP_LOGE(TAG, "[%s] AllocateTensors() lỗi - thiếu op? xem resolver()", m.name);
    return nullptr;
  }
  const size_t size = used + used / 10 + 1024;
  constexpr uint32_t kInternal = MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT;
  const size_t sram_free = heap_caps_get_free_size(kInternal);
  const size_t sram_block = heap_caps_get_largest_free_block(kInternal);
  ESP_LOGI(TAG, "Arena cần %u KB; SRAM trống %u KB (khối lớn nhất %u KB), chừa lại %u KB", (unsigned)(size / 1024),
           (unsigned)(sram_free / 1024), (unsigned)(sram_block / 1024), (unsigned)(kSramReserveBytes / 1024));
  uint8_t *arena = nullptr;
  const char *where = "SRAM";
  if (sram_block >= size && sram_free >= size + kSramReserveBytes) {
    arena = static_cast<uint8_t *>(heap_caps_aligned_alloc(16, size, kInternal));
  }
  if (!arena) {
    arena = static_cast<uint8_t *>(heap_caps_aligned_alloc(16, size, MALLOC_CAP_SPIRAM));
    where = "PSRAM";
  }
  if (!arena) return nullptr;
  auto *interp = new tflite::MicroInterpreter(model, resolver(), arena, size);
  if (interp->AllocateTensors() != kTfLiteOk) return nullptr;
  ESP_LOGI(TAG, "Model %s: arena %u KB ở %s", m.name, (unsigned)(size / 1024), where);
  std::printf("CSV,arena,%s,%u,%s\n", m.name, (unsigned)size, where);
  return interp;
}

// Task nhận diện (core 1)

void inference_task(void *arg) {
  auto *interp = static_cast<tflite::MicroInterpreter *>(arg);
  const ModelEntry &m = kModels[kAppModel];
  InputSpec spec;
  if (!input_spec(interp->input(0), spec)) {
    ESP_LOGE(TAG, "[%s] input phải là NHWC 1/3 kênh, int8/uint8/float32", m.name);
    render_message("LOI MODEL", "Xem log Serial");
    vTaskDelete(nullptr);
  }
  static PixelLut lut;
  build_lut(interp->input(0), m.norm, lut);

  ce340::AlertPolicy policy;
  ce340::BlockedDetector detector;
  ce340::BlurGate blur_gate;
  Rect previous_roi{0, 0, 0, 0};
  uint64_t inference_total_us = 0, roi_total_us = 0;
  uint64_t roi_proposals_total = 0, roi_invokes_total = 0, inference_frames_total = 0;
  uint32_t inference_max_us = 0, roi_max_us = 0;
  uint32_t inference_samples = 0, roi_samples = 0;
  int frames = 0, skipped = 0, last_top = -1;
  float last_score = 0, last_fps = 0;
  ce340::FrameStats last_stats;
  int64_t window_start = now_us();

#if CE340_SIM
  constexpr int kSimW = 160, kSimH = 160;  // ảnh giả nhỏ, vừa SRAM (bản mô phỏng không có PSRAM)
  auto *sim_buf = static_cast<uint8_t *>(heap_caps_malloc(kSimW * kSimH * 2, MALLOC_CAP_8BIT));
  if (!sim_buf) {
    ESP_LOGE(TAG, "Không đủ RAM cho ảnh mô phỏng");
    vTaskDelete(nullptr);
  }
  const uint32_t sim_t0 = now_ms();
  uint32_t sim_frame_no = 0;
  size_t sim_last = ce340::kSimSteps;
  std::printf("CSV,#sim,t_ms,step,situation,expect\n");
#endif

  for (;;) {
#if CE340_SIM
    const uint32_t t_ms = now_ms();
    const size_t si = ce340::sim_step_index(t_ms - sim_t0);
    const ce340::SimStep &step = ce340::kSimScenario[si];
    if (si != sim_last) {
      std::printf("CSV,sim,%" PRIu32 ",%u,%s,%s\n", t_ms, (unsigned)si, step.what, step.expect);
      sim_last = si;
    }
    ce340::sim_fill_frame(sim_buf, kSimW, kSimH, step.frame, sim_frame_no++);
    camera_fb_t sim_fb = {};
    sim_fb.buf = sim_buf;
    sim_fb.len = kSimW * kSimH * 2;
    sim_fb.width = kSimW;
    sim_fb.height = kSimH;
    sim_fb.format = PIXFORMAT_RGB565;
    camera_fb_t *fb = &sim_fb;
#else
    camera_fb_t *fb = esp_camera_fb_get();
    if (!fb) {
      vTaskDelay(pdMS_TO_TICKS(10));
      continue;
    }
    const uint32_t t_ms = now_ms();
#endif
    last_stats = ce340::measure_frame(fb->buf, fb->width, fb->height);
    const bool was_blocked = detector.blocked();
    const bool blocked = detector.update(last_stats, t_ms);
    // Khung nhòe đột ngột: không Invoke và không tính vào chuỗi xác nhận (giữ nguyên chuỗi đang đếm).
#if CE340_SIM
    const bool blurry = false;  // ảnh giả của kịch bản không phản ánh độ nét thật
#else
    const bool blurry = !blocked && blur_gate.should_skip(last_stats.sharpness);
#endif
    if (blocked) blur_gate.reset();

    const int64_t inference_start_us = now_us();
    bool ok = false;
    ce340::Detection frame_detection;
    Rect selected_roi{0, 0, 0, 0};
    uint32_t roi_elapsed_us = 0;
    int roi_proposal_count = 0, roi_invoke_count = 0, inference_invoke_count = 0;
#if CE340_DUMP_INPUT
    bool dumped_in = false;
#endif
    if (blurry) {
      // bỏ qua khung này
    } else if (!blocked && g_roi_proposer && fb->format == PIXFORMAT_RGB565) {
      const int64_t roi_start = now_us();
      ce340::RoiProposal proposals[ce340::RoiProposer::kMaxProposals];
      const int n = g_roi_proposer->find(fb->buf, fb->len, fb->width, fb->height, proposals);
      roi_proposal_count = n;
      // Bound cost: at most CE340_ROI_MAX_INVOKES candidate inferences per frame, no blind fixed crop fallback.
      for (int i = 0; i < std::min(n, CE340_ROI_MAX_INVOKES); ++i) {
        const auto &p = proposals[i];
        const Rect r{p.x, p.y, p.w, p.h};
        if (!preprocess_rect(fb, spec, lut, interp->input(0), r)) continue;
        ++roi_invoke_count;
        ++inference_invoke_count;
        if (interp->Invoke() != kTfLiteOk) continue;
        const ce340::Detection d = decode(interp);
        if (d.cls >= 0 && d.cls < kNumSignClasses && (!ok || d.score > frame_detection.score)) {
          frame_detection = d; selected_roi = r; ok = true;
        }
      }
      roi_elapsed_us = static_cast<uint32_t>(now_us() - roi_start);
    } else if (!blocked && !g_roi_proposer) {
      // Existing fixed-crop path, including simulation and SSD hardware fallback.
      const Rect roi = roi_rect(fb->width, fb->height, kRoiSide);
      ok = preprocess_rect(fb, spec, lut, interp->input(0), roi);
#if CE340_DUMP_INPUT
      static uint32_t last_in_dump_ms = 0;
      if (ok && t_ms - last_in_dump_ms >= 8000) {
        last_in_dump_ms = t_ms;
        dumped_in = true;
      }
#endif
    }
    // Đo tiền xử lý và suy luận riêng với thời gian ngắm, dump và trả framebuffer.
    const int64_t preprocess_us = now_us() - inference_start_us;
#if CE340_DUMP_FRAME
    FrameDump frame_dump{};
    static uint32_t last_dump_ms = 0;
    if (t_ms - last_dump_ms >= 6000 && fb->format == PIXFORMAT_RGB565) {
      frame_dump = copy_frame(fb);
      last_dump_ms = t_ms;
    }
#endif
    bool aim_pending = false;
    if (fb->format == PIXFORMAT_RGB565 && g_aim_on && g_aim && xSemaphoreTake(g_aim_mtx, 0) == pdTRUE) {
      const Rect ar = (g_roi_proposer && ok) ? selected_roi : roi_rect(fb->width, fb->height, kRoiSide);
      ce340::aim_make_thumbs(fb->buf, fb->width, fb->height, ar.x, ar.y, ar.w, ar.h, *g_aim);
      xSemaphoreGive(g_aim_mtx);
      aim_pending = true;
    }
#if !CE340_SIM
    esp_camera_fb_return(fb);  // trả frame sớm để camera chụp tiếp trong lúc Invoke
#endif

#if CE340_DUMP_FRAME
    if (frame_dump.raw) dump_frame(frame_dump, t_ms);
#endif
#if CE340_DUMP_INPUT
    if (dumped_in) dump_input(interp->input(0), t_ms);
#endif
    if (blocked != was_blocked) {
      policy.reset();
      AlertMsg msg{blocked ? MsgKind::kBlocked : MsgKind::kUnblocked, -1, 0};
      xQueueSend(g_alert_q, &msg, 0);
      std::printf("CSV,blocked,%" PRIu32 ",%d\n", t_ms, blocked ? 1 : 0);
    }

    last_top = -1;
    last_score = 0;
    const int64_t decode_start_us = now_us();
    bool invocation_ok = ok && g_roi_proposer;
    if (ok && !g_roi_proposer) {
      ++inference_invoke_count;
      invocation_ok = interp->Invoke() == kTfLiteOk;
    }
    ce340::TopK pred;
    bool have_pred = false;
    if (blurry) {
      ++skipped;  // không cập nhật policy / previous_roi: khung này coi như không có thông tin
    } else if (invocation_ok) {
      const ce340::Detection det = g_roi_proposer ? frame_detection : decode(interp);
      last_top = det.cls;
      last_score = det.score;
      if (!g_roi_proposer && g_layout.kind == ce340::OutputKind::kClassifier) {
        pred = ce340::classify_top2(view_of(interp->output(0)), kNumSignClasses);
      } else {
        pred.c1 = det.cls;
        pred.s1 = det.score;
      }
      have_pred = true;
      if (g_roi_proposer) {
        // Class-only confirmation must not join unrelated locations into a streak.
        const int iw = std::max(0, std::min(previous_roi.x+previous_roi.w, selected_roi.x+selected_roi.w)-
                                    std::max(previous_roi.x, selected_roi.x));
        const int ih = std::max(0, std::min(previous_roi.y+previous_roi.h, selected_roi.y+selected_roi.h)-
                                    std::max(previous_roi.y, selected_roi.y));
        const int union_area = previous_roi.w*previous_roi.h + selected_roi.w*selected_roi.h-iw*ih;
        if (union_area <= 0 || iw*ih < 0.1f*union_area) policy.reset();
        previous_roi = selected_roi;
      }
#if CE340_SIM
      // Model mock chỉ đoán ngẫu nhiên → dùng "kết quả model" do kịch bản quy định
      // (Invoke vẫn chạy thật để đo tốc độ).
      last_top = step.cls;
      last_score = step.score;
#endif
      const int cls = policy.update(last_top, last_score, t_ms);
      if (cls >= 0) {
        AlertMsg msg{MsgKind::kSign, cls, last_score};
        xQueueSend(g_alert_q, &msg, 0);
        std::printf("CSV,alert,%" PRIu32 ",%d,%s,%.2f\n", t_ms, cls, kSigns[cls].qcvn, last_score);
      }
    } else {
      policy.update(-1, 0, t_ms);  // a missing/failed frame breaks consecutive confirmation
      previous_roi = Rect{0, 0, 0, 0};
    }
    const uint32_t inference_elapsed_us = static_cast<uint32_t>(preprocess_us + now_us() - decode_start_us);
#if CE340_DUMP_INPUT
    if (dumped_in && invocation_ok) {
      // Đầu ra thô (int8) của chính khung vừa in DUMPIN, để so từng giá trị với máy tính
      const TfLiteTensor *out = interp->output(0);
      std::printf("DUMPOUT,%" PRIu32 ",%.7f,%d", t_ms, static_cast<double>(out->params.scale),
                  static_cast<int>(out->params.zero_point));
      for (size_t i = 0; i < out->bytes; ++i) std::printf(",%d", static_cast<int>(out->data.int8[i]));
      std::printf("\n");
    }
#endif
#if CE340_LOG_PRED
    if (have_pred) {
      std::printf("CSV,pred,%" PRIu32 ",%d,%.3f,%d,%.3f,%.3f,%.1f\n", t_ms, pred.c1, pred.s1, pred.c2, pred.s2,
                  pred.bg, inference_elapsed_us / 1000.0f);
    }
#endif
    if (aim_pending && xSemaphoreTake(g_aim_mtx, pdMS_TO_TICKS(5)) == pdTRUE) {
      g_aim->top = blurry ? -1 : last_top;
      g_aim->score = last_score;
      g_aim->fps = last_fps;
      g_aim->sharpness = last_stats.sharpness;
      g_aim->brightness = last_stats.brightness;
      ++g_aim->seq;
      xSemaphoreGive(g_aim_mtx);
    }
    if (!blocked && !blurry) {
      if (inference_invoke_count > 0) ++inference_frames_total;
      inference_total_us += inference_elapsed_us;
      inference_max_us = std::max(inference_max_us, inference_elapsed_us);
      ++inference_samples;
      if (g_roi_proposer) {
        roi_total_us += roi_elapsed_us;
        roi_max_us = std::max(roi_max_us, roi_elapsed_us);
        roi_proposals_total += static_cast<uint64_t>(roi_proposal_count);
        roi_invokes_total += static_cast<uint64_t>(roi_invoke_count);
        ++roi_samples;
      }
    }
    ++frames;

    const int64_t t = now_us();
    if (t - window_start >= kStatusPeriodUs) {
      StatusMsg st;
      st.fps = frames * 1e6f / (t - window_start);
      last_fps = st.fps;
      st.speed_cls = policy.speed_class();
      const float inference_avg_ms =
          inference_samples ? inference_total_us / (1000.0f * inference_samples) : 0.0f;
      st.top = last_top;
      st.score = last_score;
      st.frame_ms = inference_avg_ms;
      xQueueOverwrite(g_status_q, &st);
      const float roi_avg_ms = roi_samples ? roi_total_us / (1000.0f * roi_samples) : 0.0f;
      // Đếm khung có Invoke thật; nhiều ROI trên cùng một khung vẫn cho một mẫu xác nhận.
      const float infer_fps = inference_frames_total * 1e6f / (t - window_start);
      policy.set_confirm_frames(ce340::confirm_frames_for_fps(infer_fps));
      std::printf("CSV,status,%" PRIu32 ",%.1f,%d,%.2f,%.1f,%.1f,%d,%d,%.3f,%.3f,%.3f,%.3f,%" PRIu64 ",%" PRIu64
                  ",%d,%d\n",
                  t_ms, st.fps, last_top, last_score, last_stats.brightness, last_stats.sharpness,
                  blocked ? 1 : 0, st.speed_cls, inference_avg_ms, inference_max_us / 1000.0f, roi_avg_ms,
                  roi_max_us / 1000.0f, roi_proposals_total, roi_invokes_total, skipped, policy.confirm_frames());
      inference_total_us = 0;
      inference_max_us = 0;
      inference_samples = 0;
      roi_total_us = 0;
      roi_max_us = 0;
      roi_proposals_total = 0;
      roi_invokes_total = 0;
      inference_frames_total = 0;
      roi_samples = 0;
      frames = 0;
      skipped = 0;
      window_start = t;
    }
#if CE340_SIM
    vTaskDelay(pdMS_TO_TICKS(100));  // ~10 khung/giây như camera thật
#else
    vTaskDelay(1);  // nhường CPU cho task IDLE (watchdog)
#endif
  }
}

}  // namespace

extern "C" void app_main(void) {
  ESP_LOGI(TAG, "===== CE340 traffic_sign_alert =====");

  g_oled_ok = g_oled.init();
  const bool bz_ok = g_buzzer.init();
  const bool led_ok = g_led.init();
  g_btn.init();
  ESP_LOGI(TAG, "OLED=%s Buzzer=%s LED=%s", g_oled_ok ? "OK" : "LOI", bz_ok ? "OK" : "LOI", led_ok ? "OK" : "LOI");
  if (g_oled_ok) ce340::i2c_scan(I2C_NUM_0);  // OLED đúng dây → thấy 0x3C
  render_message("CE340 EDGE AI", "Dang khoi dong...");
  g_buzzer.chirp_boot();

  if (kAppModel >= sizeof(kModels) / sizeof(kModels[0])) {
    ESP_LOGE(TAG, "kAppModel vượt quá số model trong models.h");
    return;
  }
  std::printf("CSV,#cfg,frame,roi_side,auto_roi\n");
  std::printf("CSV,cfg,%s,%d,%d\n", CE340_FRAME_QQVGA ? "QQVGA" : CE340_FRAME_QVGA ? "QVGA" : "VGA", kRoiSide,
              CE340_AUTO_ROI);
  // Nạp model TRƯỚC camera: driver camera chiếm và làm phân mảnh SRAM trong, khi đó Tensor Arena
  // dễ bị đẩy xuống PSRAM (chậm hơn). load_model() vẫn chừa kSramReserveBytes cho camera.
  std::printf("CSV,#model,name,kind,input,anchors,size_bytes\n");
  std::printf("CSV,#arena,name,bytes,where\n");
  tflite::MicroInterpreter *interp = load_model(kModels[kAppModel]);
  if (!interp || !setup_decoder(interp, kModels[kAppModel])) {
    render_message("LOI MODEL", "Xem log Serial");
    return;
  }
  if (!init_camera()) {
    render_message("LOI CAMERA", "Kiem tra cap camera");
    return;
  }

  g_aim_mtx = xSemaphoreCreateMutex();
  g_aim = static_cast<ce340::AimFrame *>(heap_caps_calloc(1, sizeof(ce340::AimFrame), MALLOC_CAP_SPIRAM));
  g_aim_view = static_cast<ce340::AimFrame *>(heap_caps_calloc(1, sizeof(ce340::AimFrame), MALLOC_CAP_SPIRAM));
  if (!g_aim || !g_aim_view || !g_aim_mtx) {
    ESP_LOGW(TAG, "Không đủ PSRAM cho chế độ ngắm, tắt tính năng này");
    heap_caps_free(g_aim);
    heap_caps_free(g_aim_view);
    if (g_aim_mtx) vSemaphoreDelete(g_aim_mtx);
    g_aim_view = nullptr;
    g_aim_mtx = nullptr;
    g_aim = nullptr;
  }
  g_alert_q = xQueueCreate(4, sizeof(AlertMsg));
  g_status_q = xQueueCreate(1, sizeof(StatusMsg));
  StatusMsg st0;
  xQueueOverwrite(g_status_q, &st0);

  std::printf("CSV,#status,t_ms,fps,top,score,brightness,sharpness,blocked,speed_class,"
              "inference_avg_ms,inference_max_ms,roi_avg_ms,roi_max_ms,roi_proposals,roi_invokes,"
              "blur_skipped,confirm_frames\n");
  std::printf("CSV,#alert,t_ms,class,qcvn,score\n");
  std::printf("CSV,#blocked,t_ms,state\n");
  std::printf("CSV,#pred,t_ms,top,score,top2,score2,bg,frame_ms\n");
  std::printf("CSV,#mark,t_ms,n\n");
  std::printf("CSV,#aim,t_ms,on\n");

  xTaskCreatePinnedToCore(alert_task, "alert", 6144, nullptr, 5, nullptr, 0);
  xTaskCreatePinnedToCore(inference_task, "infer", 16384, interp, 4, nullptr, 1);
}
