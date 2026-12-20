#pragma once
// Đếm số lần nhấn liên tiếp của nút Mute để dùng 1 nút cho nhiều chức năng.
// Một chuỗi nhấn kết thúc khi nút được thả quá kGapMs; lúc đó update() trả về số lần đã nhấn.
//   1 lần  : tắt/bật còi (ở chế độ ngắm: đổi kiểu xem)
//   2 lần  : ghi mốc CSV,mark để đồng bộ log với video
//   4 lần+ : bật/tắt chế độ ngắm camera trên OLED
// Thuần C++, không phụ thuộc ESP-IDF → kiểm thử được trên máy tính (host_tests/test_logic.cpp).

#include <cstdint>

namespace ce340 {

class ButtonGesture {
 public:
  static constexpr uint32_t kDebounceMs = 40;
  static constexpr uint32_t kGapMs = 600;

  // Gọi định kỳ (≤ 50 ms/lần) với trạng thái nút hiện tại. Trả về số lần nhấn khi chuỗi kết thúc, ngược lại 0.
  int update(bool pressed, uint32_t t_ms) {
    if (pressed != raw_) {
      raw_ = pressed;
      raw_since_ = t_ms;
    }
    if (raw_ != stable_ && t_ms - raw_since_ >= kDebounceMs) {
      stable_ = raw_;
      if (stable_) {
        ++count_;
      }
      last_change_ = t_ms;
    }
    if (count_ > 0 && !stable_ && t_ms - last_change_ >= kGapMs) {
      const int n = count_;
      count_ = 0;
      return n;
    }
    return 0;
  }

  int pending() const { return count_; }

 private:
  bool raw_ = false;
  bool stable_ = false;
  uint32_t raw_since_ = 0;
  uint32_t last_change_ = 0;
  int count_ = 0;
};

}  // namespace ce340
