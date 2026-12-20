#pragma once
// Chế độ ngắm: ảnh camera thu nhỏ để căn khung/khoảng cách trên OLED 128x64 đơn sắc.
//   - full: cả khung hình thu về 85x64 (giữ tỉ lệ 4:3), kèm vị trí ô ROI model đang cắt.
//   - roi : đúng ô ROI model nhìn thấy, thu về 64x64.
// Ảnh xám được kéo giãn tương phản (bỏ 2% sáng/tối nhất) rồi dither Bayer 4x4 để OLED 1 bit vẫn đọc được hình.
// Thuần C++, không phụ thuộc ESP-IDF → kiểm thử được trên máy tính.

#include <algorithm>
#include <cstdint>
#include <cstring>

#include "frame_quality.h"  // rgb565_gray()

namespace ce340 {

struct AimFrame {
  static constexpr int kFullW = 85, kFullH = 64, kRoiSide = 64;
  uint8_t full[kFullH][kFullW];
  uint8_t roi[kRoiSide][kRoiSide];
  int roi_x = 0, roi_y = 0, roi_w = 0, roi_h = 0;  // ô ROI trong toạ độ ảnh full
  int top = -1;
  float score = 0, fps = 0, sharpness = 0, brightness = 0;
  uint32_t seq = 0;
};

// Lấy mẫu ảnh RGB565 (byte cao trước, như esp32-camera) vào 2 ảnh xám của AimFrame.
inline void aim_make_thumbs(const uint8_t *rgb565, int w, int h, int rx, int ry, int rw, int rh, AimFrame &f) {
  for (int y = 0; y < AimFrame::kFullH; ++y) {
    const uint8_t *row = rgb565 + static_cast<size_t>(y * h / AimFrame::kFullH) * w * 2;
    for (int x = 0; x < AimFrame::kFullW; ++x) f.full[y][x] = rgb565_gray(row + (x * w / AimFrame::kFullW) * 2);
  }
  for (int y = 0; y < AimFrame::kRoiSide; ++y) {
    const uint8_t *row = rgb565 + static_cast<size_t>(ry + y * rh / AimFrame::kRoiSide) * w * 2;
    for (int x = 0; x < AimFrame::kRoiSide; ++x)
      f.roi[y][x] = rgb565_gray(row + (rx + x * rw / AimFrame::kRoiSide) * 2);
  }
  f.roi_x = rx * AimFrame::kFullW / w;
  f.roi_y = ry * AimFrame::kFullH / h;
  f.roi_w = std::max(1, rw * AimFrame::kFullW / w);
  f.roi_h = std::max(1, rh * AimFrame::kFullH / h);
}

// Ngưỡng kéo giãn tương phản: bỏ ~2% điểm tối nhất và sáng nhất (màn laptop hay bị chói/xám).
inline void aim_levels(const uint8_t *g, int n, int &lo, int &hi) {
  int hist[256] = {0};
  for (int i = 0; i < n; ++i) ++hist[g[i]];
  const int clip = n / 50;
  int acc = 0;
  lo = 0;
  while (lo < 255 && acc + hist[lo] <= clip) acc += hist[lo++];
  acc = 0;
  hi = 255;
  while (hi > 0 && acc + hist[hi] <= clip) acc += hist[hi--];
  if (hi - lo < 16) {
    const int mid = (lo + hi) / 2;
    lo = std::max(0, mid - 8);
    hi = std::min(255, mid + 8);
  }
}

// Vẽ ảnh xám gw x gh (thu phóng về dw x dh) tại (ox, oy) bằng dither Bayer 4x4. set(x, y, on).
template <typename SetPixel>
void aim_dither(const uint8_t *g, int gw, int gh, int ox, int oy, int dw, int dh, SetPixel set) {
  static const uint8_t kBayer[4][4] = {{0, 8, 2, 10}, {12, 4, 14, 6}, {3, 11, 1, 9}, {15, 7, 13, 5}};
  int lo, hi;
  aim_levels(g, gw * gh, lo, hi);
  const int span = hi - lo;
  for (int y = 0; y < dh; ++y) {
    const uint8_t *row = g + (y * gh / dh) * gw;
    for (int x = 0; x < dw; ++x) {
      const int v = std::clamp((row[x * gw / dw] - lo) * 255 / span, 0, 255);
      set(ox + x, oy + y, v > kBayer[y & 3][x & 3] * 16 + 8);
    }
  }
}

}  // namespace ce340
