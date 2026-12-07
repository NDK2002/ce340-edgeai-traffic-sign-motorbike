// Experimental full-frame colour proposals. No OpenCV, no second neural model.
// RGB565 byte order matches crop_resize() in main.cpp. Caller owns workspace
// (place it in PSRAM on ESP32). Scores are heuristic, NOT class probabilities.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstddef>
#include <cstdint>

namespace ce340 {
struct RoiProposal { int x = 0, y = 0, w = 0, h = 0; float score = 0; };
class RoiProposer {
 public:
  enum { kWidth = 160, kHeight = 120, kCells = kWidth * kHeight, kMaxProposals = 4 };

  int find(const uint8_t *rgb565, size_t length, int width, int height,
           RoiProposal *out, int capacity = kMaxProposals) {
    if (!rgb565 || !out || width <= 0 || height <= 0 || capacity <= 0 ||
        length < static_cast<size_t>(width) * height * 2) return 0;
    capacity = std::min(capacity, static_cast<int>(kMaxProposals));
    const int gw = std::min(width, static_cast<int>(kWidth));
    const int gh = std::min(height, static_cast<int>(kHeight));
    const int cells = gw * gh;
    // Four samples per grid cell help preserve thin coloured borders.
    for (int gy = 0; gy < gh; ++gy) for (int gx = 0; gx < gw; ++gx) {
      uint8_t colours = 0;
      for (int sy = 0; sy < 2; ++sy) for (int sx = 0; sx < 2; ++sx) {
        const int x = std::min(width - 1, (gx * 4 + 1 + 2 * sx) * width / (4 * gw));
        const int y = std::min(height - 1, (gy * 4 + 1 + 2 * sy) * height / (4 * gh));
        const size_t offset = (static_cast<size_t>(y) * width + x) * 2;
        const uint16_t pixel = (static_cast<uint16_t>(rgb565[offset]) << 8) | rgb565[offset + 1];
        const int r = ((pixel >> 11) & 31) * 255 / 31;
        const int g = ((pixel >> 5) & 63) * 255 / 63;
        const int b = (pixel & 31) * 255 / 31;
        if (r > 65 && r * 10 > g * 14 && r * 10 > b * 14) colours |= 1;
        if (b > 65 && b * 10 > r * 13 && b * 10 > g * 11) colours |= 2;
        if (r > 80 && g > 65 && std::min(r, g) * 10 > b * 15 && r < g * 2) colours |= 4;
      }
      mask_[gy * gw + gx] = colours;
    }
    // Closing (3x3 dilation then erosion) connects small gaps in coloured rims.
    for (int y = 0; y < gh; ++y) for (int x = 0; x < gw; ++x) {
      uint8_t bits = 0;
      for (int yy = std::max(0, y-1); yy <= std::min(gh-1, y+1); ++yy)
        for (int xx = std::max(0, x-1); xx <= std::min(gw-1, x+1); ++xx) bits |= mask_[yy*gw+xx];
      scratch_[y*gw+x] = bits;
    }
    for (int y = 0; y < gh; ++y) for (int x = 0; x < gw; ++x) {
      uint8_t bits = 7;
      for (int yy = std::max(0, y-1); yy <= std::min(gh-1, y+1); ++yy)
        for (int xx = std::max(0, x-1); xx <= std::min(gw-1, x+1); ++xx) bits &= scratch_[yy*gw+xx];
      mask_[y*gw+x] = bits;
    }
    int count = 0;
    for (uint8_t colour = 1; colour <= 4; colour <<= 1) {
      for (int start = 0; start < cells; ++start) {
        if (!(mask_[start] & colour)) continue;
        int head = 0, tail = 0, xmin = gw, ymin = gh, xmax = 0, ymax = 0;
        queue_[tail++] = static_cast<uint16_t>(start);
        mask_[start] &= static_cast<uint8_t>(~colour);
        while (head < tail) {
          const int id = queue_[head++], x = id % gw, y = id / gw;
          xmin = std::min(xmin, x); xmax = std::max(xmax, x);
          ymin = std::min(ymin, y); ymax = std::max(ymax, y);
          for (int yy = std::max(0, y-1); yy <= std::min(gh-1, y+1); ++yy)
            for (int xx = std::max(0, x-1); xx <= std::min(gw-1, x+1); ++xx) {
              const int next = yy*gw+xx;
              if (!(mask_[next] & colour)) continue;
              mask_[next] &= static_cast<uint8_t>(~colour);
              queue_[tail++] = static_cast<uint16_t>(next);
            }
        }
        const int bw = xmax-xmin+1, bh = ymax-ymin+1;
        const float aspect = (bw * width / static_cast<float>(gw)) /
                             (bh * height / static_cast<float>(gh));
        const float fill = tail / static_cast<float>(bw*bh);
        if (tail < 4 || bw < 2 || bh < 2 || aspect < 0.5f || aspect > 2.0f || fill < 0.08f) continue;
        const int x1 = xmin*width/gw, y1 = ymin*height/gh;
        const int x2 = (xmax+1)*width/gw, y2 = (ymax+1)*height/gh;
        const int raw_side = std::max(x2-x1, y2-y1);
        if (raw_side > std::min(width, height)/2) continue;
        // Square, 20% total margin: close to the ROI training dataset contract.
        const int side = std::min(std::min(width, height), std::max(12, raw_side*6/5));
        RoiProposal p;
        p.x = std::max(0, std::min(width-side, (x1+x2-side)/2));
        p.y = std::max(0, std::min(height-side, (y1+y2-side)/2));
        p.w = p.h = side;
        p.score = std::sqrt(static_cast<float>(tail)) * std::min(aspect, 1.0f/aspect);
        bool duplicate = false;
        for (int i = 0; i < count; ++i) {
          const int iw = std::max(0, std::min(p.x+p.w, out[i].x+out[i].w)-std::max(p.x,out[i].x));
          const int ih = std::max(0, std::min(p.y+p.h, out[i].y+out[i].h)-std::max(p.y,out[i].y));
          if (iw*ih > 0.6f * std::min(p.w*p.h, out[i].w*out[i].h)) {
            if (p.score > out[i].score) out[i] = p;
            duplicate = true; break;
          }
        }
        if (!duplicate) {
          if (count < capacity) out[count++] = p;
          else if (p.score > out[count-1].score) out[count-1] = p;
        }
        std::sort(out, out+count, [](const RoiProposal &a, const RoiProposal &b) { return a.score > b.score; });
      }
    }
    return count;
  }
 private:
  uint8_t mask_[kCells], scratch_[kCells];
  uint16_t queue_[kCells];
};
}  // namespace ce340
