// Kiểm thử trên máy tính cho alert_policy.h và frame_quality.h (không cần bo ESP32).
// Chạy:  c++ -std=c++17 -I05_firmware_esp32s3/traffic_sign_alert/src \
//          05_firmware_esp32s3/traffic_sign_alert/host_tests/test_logic.cpp -o /tmp/test_logic && /tmp/test_logic
#include <cstdio>
#include <vector>

#include "alert_policy.h"
#include "frame_quality.h"
#include "button_gesture.h"
#include "aim_preview.h"

using namespace ce340;

static int g_fail = 0;
#define CHECK(cond)                                                   \
  do {                                                                \
    if (!(cond)) {                                                    \
      std::printf("  FAIL %s:%d  %s\n", __FILE__, __LINE__, #cond);   \
      ++g_fail;                                                       \
    }                                                                 \
  } while (0)

static void test_needs_three_frames() {
  AlertPolicy p;
  CHECK(p.update(0, 0.9f, 0) == -1);
  CHECK(p.update(0, 0.9f, 200) == -1);
  CHECK(p.update(0, 0.9f, 400) == 0);  // khung thứ 3 → báo
}

static void test_fires_once_while_visible() {
  AlertPolicy p;
  int alerts = 0;
  for (uint32_t t = 0; t < 30000; t += 200) alerts += p.update(1, 0.9f, t) == 1;  // biển đứng yên 30 giây
  CHECK(alerts == 1);
}

static void test_low_score_and_gap_reset_streak() {
  AlertPolicy p;
  p.update(2, 0.9f, 0);
  p.update(2, 0.9f, 200);
  CHECK(p.update(2, 0.3f, 400) == -1);  // điểm thấp → đứt chuỗi
  CHECK(p.update(2, 0.9f, 600) == -1);
  CHECK(p.update(2, 0.9f, 800) == -1);
  CHECK(p.update(2, 0.9f, 1000) == 2);
}

static void test_flicker_between_classes_never_fires() {
  AlertPolicy p;
  int alerts = 0;
  for (int i = 0; i < 20; ++i) alerts += p.update(i % 2 ? 3 : 4, 0.9f, i * 200) >= 0;
  CHECK(alerts == 0);
}

static void test_cooldown_same_class() {
  AlertPolicy p;
  for (int i = 0; i < 3; ++i) p.update(5, 0.9f, i * 200);
  p.update(-1, 0.f, 1000);  // biển ra khỏi khung
  int again = -1;
  for (int i = 0; i < 3; ++i) again = p.update(5, 0.9f, 2000 + i * 200);
  CHECK(again == -1);  // trong 10 giây → không báo lại
  p.update(-1, 0.f, 9000);
  for (int i = 0; i < 3; ++i) again = p.update(5, 0.9f, 11000 + i * 200);
  CHECK(again == 5);  // sau 10 giây → báo lại
}

static void test_other_class_not_blocked_by_cooldown() {
  AlertPolicy p;
  for (int i = 0; i < 3; ++i) p.update(5, 0.9f, i * 200);
  int r = -1;
  for (int i = 0; i < 3; ++i) r = p.update(6, 0.9f, 1000 + i * 200);
  CHECK(r == 6);
}

static void test_not_a_sign_class_ignored() {
  AlertPolicy p;
  int r = 0;
  for (int i = 0; i < 5; ++i) r = p.update(10, 0.99f, i * 200);  // lớp nền id 10 "không phải biển"
  CHECK(r == -1);
}

static void test_speed_limit_memory() {
  AlertPolicy p;
  CHECK(p.speed_class() == -1);
  for (int i = 0; i < 3; ++i) p.update(7, 0.9f, i * 200);  // toc_do_50
  CHECK(p.speed_class() == 7);
  for (int i = 0; i < 3; ++i) p.update(0, 0.9f, 1000 + i * 200);
  CHECK(p.speed_class() == 7);  // gặp biển khác vẫn giữ giới hạn tốc độ
  for (int i = 0; i < 3; ++i) p.update(6, 0.9f, 2000 + i * 200);  // toc_do_40
  CHECK(p.speed_class() == 6);
}

// Tạo khung RGB565 xám: pattern 0 = phẳng, 1 = bàn cờ (nhiều cạnh).
static std::vector<uint8_t> make_frame(int w, int h, uint8_t level, bool checker) {
  std::vector<uint8_t> f(static_cast<size_t>(w) * h * 2);
  for (int y = 0; y < h; ++y)
    for (int x = 0; x < w; ++x) {
      uint8_t v = level;
      if (checker && ((x / 8 + y / 8) % 2)) v = static_cast<uint8_t>(255 - level);
      const uint16_t px = static_cast<uint16_t>(((v >> 3) << 11) | ((v >> 2) << 5) | (v >> 3));
      f[(static_cast<size_t>(y) * w + x) * 2] = static_cast<uint8_t>(px >> 8);
      f[(static_cast<size_t>(y) * w + x) * 2 + 1] = static_cast<uint8_t>(px & 0xFF);
    }
  return f;
}

static void test_frame_stats() {
  auto dark = make_frame(640, 480, 5, false);
  auto flat = make_frame(640, 480, 128, false);
  auto busy = make_frame(640, 480, 60, true);
  FrameStats sd = measure_frame(dark.data(), 640, 480);
  FrameStats sf = measure_frame(flat.data(), 640, 480);
  FrameStats sb = measure_frame(busy.data(), 640, 480);
  std::printf("  dark: brightness=%.1f sharpness=%.1f\n", sd.brightness, sd.sharpness);
  std::printf("  flat: brightness=%.1f sharpness=%.1f\n", sf.brightness, sf.sharpness);
  std::printf("  busy: brightness=%.1f sharpness=%.1f\n", sb.brightness, sb.sharpness);
  CHECK(sd.brightness < 25);
  CHECK(sf.sharpness < 4 && sf.brightness > 100);
  CHECK(sb.sharpness > 50);
}

static void test_blocked_hysteresis() {
  BlockedDetector d;
  FrameStats bad{10, 1}, good{120, 40};
  CHECK(!d.update(bad, 0));
  CHECK(!d.update(bad, 1500));
  CHECK(d.update(bad, 2100));    // xấu đủ 2 giây → báo
  CHECK(d.update(good, 2300));   // vừa tốt lại chưa gỡ ngay
  CHECK(d.update(bad, 2500));    // xấu lại → giữ báo
  CHECK(d.update(good, 2700));
  CHECK(!d.update(good, 3800));  // tốt đủ 1 giây → gỡ báo
  CHECK(!d.update(bad, 4000));   // 1 khung xấu lẻ không báo
}

static void test_confirm_frames_for_fps() {
  CHECK(confirm_frames_for_fps(0.0f) == 3);  // chưa đo → giữ mặc định
  CHECK(confirm_frames_for_fps(2.5f) == 2);
  CHECK(confirm_frames_for_fps(3.9f) == 2);
  CHECK(confirm_frames_for_fps(4.0f) == 3);
  CHECK(confirm_frames_for_fps(8.0f) == 3);
}

static void test_set_confirm_frames() {
  AlertPolicy p;
  p.set_confirm_frames(2);
  CHECK(p.confirm_frames() == 2);
  CHECK(p.update(3, 0.9f, 0) == -1);
  CHECK(p.update(3, 0.9f, 400) == 3);  // khung thứ 2 → báo
  p.set_confirm_frames(0);
  CHECK(p.confirm_frames() == 1);       // không cho về 0 / âm
}

static void test_blur_gate_skips_sudden_drop() {
  BlurGate g;
  for (int i = 0; i < 10; ++i) CHECK(!g.should_skip(20.0f));  // khởi động
  CHECK(g.should_skip(8.0f));    // tụt dưới 60% → bỏ
  CHECK(!g.should_skip(19.0f));  // khung nét lại → dùng
  CHECK(!g.should_skip(13.0f));  // giảm nhẹ (65%) → vẫn dùng
}

static void test_blur_gate_never_skips_before_warmup() {
  BlurGate g;
  CHECK(!g.should_skip(20.0f));
  CHECK(!g.should_skip(2.0f));  // mới 1 khung, chưa đủ dữ liệu so sánh
}

static void test_blur_gate_caps_consecutive_and_adapts() {
  BlurGate g;
  for (int i = 0; i < 10; ++i) g.should_skip(20.0f);
  CHECK(g.should_skip(8.0f));
  CHECK(g.should_skip(8.0f));
  CHECK(!g.should_skip(8.0f));  // tối đa 2 khung liền → khung thứ 3 buộc phải Invoke
  // Cảnh đã đổi (vào bóng râm): mức mới được lấy ngay, không bỏ tiếp các khung 8.0
  int skipped = 0;
  for (int i = 0; i < 10; ++i) skipped += g.should_skip(8.0f);
  CHECK(skipped == 0);
}

static int press_seq(ButtonGesture &g, int n, uint32_t &t) {
  int result = 0;
  for (int i = 0; i < n; ++i) {
    for (int k = 0; k < 5; ++k, t += 20) result += g.update(true, t);   // giữ 100 ms
    for (int k = 0; k < 5; ++k, t += 20) result += g.update(false, t);  // thả 100 ms
  }
  for (int k = 0; k < 40; ++k, t += 20) {
    const int r = g.update(false, t);
    if (r) result = r;
  }
  return result;
}

static void test_gesture_counts_presses() {
  ButtonGesture g;
  uint32_t t = 0;
  CHECK(press_seq(g, 1, t) == 1);
  CHECK(press_seq(g, 2, t) == 2);
  CHECK(press_seq(g, 4, t) == 4);
  CHECK(g.pending() == 0);
}

static void test_gesture_ignores_bounce() {
  ButtonGesture g;
  uint32_t t = 0;
  int r = 0;
  for (int i = 0; i < 6; ++i, t += 5) r += g.update(i % 2 == 0, t);  // dội phím < 40 ms
  for (int k = 0; k < 10; ++k, t += 20) r += g.update(true, t);
  for (int k = 0; k < 50; ++k, t += 20) {
    const int x = g.update(false, t);
    if (x) r = x;
  }
  CHECK(r == 1);
}

static void test_aim_thumbs_and_roi_box() {
  const int w = 320, h = 240;
  std::vector<uint8_t> img(w * h * 2, 0);
  for (int y = 0; y < 160; ++y)
    for (int x = 160; x < 320; ++x) img[(y * w + x) * 2] = 0xFF, img[(y * w + x) * 2 + 1] = 0xFF;  // ROI trắng
  static AimFrame f;
  aim_make_thumbs(img.data(), w, h, 160, 0, 160, 160, f);
  CHECK(f.roi_x == 42 && f.roi_y == 0 && f.roi_w == 42 && f.roi_h == 42);
  CHECK(f.roi[10][10] > 240 && f.full[5][80] > 240 && f.full[60][10] == 0);
  int on = 0;
  aim_dither(&f.full[0][0], AimFrame::kFullW, AimFrame::kFullH, 0, 0, 85, 64, [&](int x, int y, bool v) {
    if (v) ++on;
    if (x < 0 || x >= 85 || y < 0 || y >= 64) ++g_fail;
  });
  CHECK(on > 1500 && on < 2200);  // ~ diện tích vùng trắng 42x42 + mép
}

int main() {
  struct { const char *name; void (*fn)(); } tests[] = {
      {"confirm_frames_for_fps", test_confirm_frames_for_fps},
      {"set_confirm_frames", test_set_confirm_frames},
      {"blur_gate_skips_sudden_drop", test_blur_gate_skips_sudden_drop},
      {"blur_gate_never_skips_before_warmup", test_blur_gate_never_skips_before_warmup},
      {"blur_gate_caps_consecutive_and_adapts", test_blur_gate_caps_consecutive_and_adapts},
      {"needs_three_frames", test_needs_three_frames},
      {"fires_once_while_visible", test_fires_once_while_visible},
      {"low_score_and_gap_reset_streak", test_low_score_and_gap_reset_streak},
      {"flicker_between_classes_never_fires", test_flicker_between_classes_never_fires},
      {"cooldown_same_class", test_cooldown_same_class},
      {"other_class_not_blocked_by_cooldown", test_other_class_not_blocked_by_cooldown},
      {"not_a_sign_class_ignored", test_not_a_sign_class_ignored},
      {"speed_limit_memory", test_speed_limit_memory},
      {"frame_stats", test_frame_stats},
      {"blocked_hysteresis", test_blocked_hysteresis},
      {"gesture_counts_presses", test_gesture_counts_presses},
      {"gesture_ignores_bounce", test_gesture_ignores_bounce},
      {"aim_thumbs_and_roi_box", test_aim_thumbs_and_roi_box},
  };
  for (auto &t : tests) {
    std::printf("[ RUN ] %s\n", t.name);
    const int before = g_fail;
    t.fn();
    std::printf("[ %s ] %s\n", g_fail == before ? " OK " : "FAIL", t.name);
  }
  std::printf("\n%s (%d lỗi)\n", g_fail ? "CÓ TEST LỖI" : "TẤT CẢ ĐẠT", g_fail);
  return g_fail ? 1 : 0;
}
