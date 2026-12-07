// Streaming host bridge: little-endian uint32 width,height + RGB565 bytes.
// One output line: count followed by x,y,w,h,heuristic_score for each proposal.
#include <cstdio>
#include <vector>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif
#include "../src/roi_proposals.h"
int main() {
#ifdef _WIN32
  _setmode(0, _O_BINARY);  // descriptor 0 is stdin on Windows
#endif
  static ce340::RoiProposer proposer;
  uint32_t dimensions[2];
  while (std::fread(dimensions, sizeof(uint32_t), 2, stdin) == 2) {
    const int w = dimensions[0], h = dimensions[1];
    if (w <= 0 || h <= 0 || w > 4096 || h > 4096) return 2;
    std::vector<uint8_t> bytes(static_cast<size_t>(w)*h*2);
    if (std::fread(bytes.data(), 1, bytes.size(), stdin) != bytes.size()) return 3;
    ce340::RoiProposal out[ce340::RoiProposer::kMaxProposals];
    const int n = proposer.find(bytes.data(), bytes.size(), w, h, out);
    std::printf("%d", n);
    for (int i=0; i<n; ++i) std::printf(" %d %d %d %d %.5f", out[i].x,out[i].y,out[i].w,out[i].h,out[i].score);
    std::printf("\n"); std::fflush(stdout);
  }
}
