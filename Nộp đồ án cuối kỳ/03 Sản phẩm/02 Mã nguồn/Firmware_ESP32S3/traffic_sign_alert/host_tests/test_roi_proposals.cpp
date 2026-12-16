#include <cassert>
#include <vector>
#include "../src/roi_proposals.h"

int main() {
  static ce340::RoiProposer proposer;
  ce340::RoiProposal proposals[4];
  const int w=640,h=480;
  std::vector<uint8_t> image(w*h*2,0);
  assert(proposer.find(nullptr,0,w,h,proposals)==0);
  assert(proposer.find(image.data(),1,w,h,proposals)==0);
  assert(proposer.find(image.data(),image.size(),w,h,proposals)==0);
  // Same coloured sign at three locations, including outside the old top-right crop.
  for (int colour=0;colour<3;++colour) for (int pos=0;pos<3;++pos) {
    std::fill(image.begin(),image.end(),0);
    const int cx=pos==0?40:(pos==1?320:600), cy=pos==0?40:(pos==1?240:440);
    const uint16_t pixel=colour==0?0xf800:(colour==1?0x001f:0xffe0);
    for (int y=cy-20;y<cy+20;++y) for (int x=cx-20;x<cx+20;++x) {
      const int r2=(x-cx)*(x-cx)+(y-cy)*(y-cy);
      if (r2>400 || r2<225) continue; // hollow rim rather than a solid square
      const int at=(y*w+x)*2;
      image[at]=pixel>>8; image[at+1]=pixel&255;
    }
    const int n=proposer.find(image.data(),image.size(),w,h,proposals);
    assert(n>0 && n<=4);
    bool covers=false;
    for (int i=0;i<n;++i) {
      const auto &p=proposals[i];
      assert(p.x>=0 && p.y>=0 && p.x+p.w<=w && p.y+p.h<=h);
      covers |= p.x<=cx-16 && p.y<=cy-16 && p.x+p.w>=cx+16 && p.y+p.h>=cy+16;
    }
    assert(covers);
  }
  // A flat red wall must not become a tiny, high-confidence sign proposal.
  for (int i=0;i<w*h;++i) {image[i*2]=0xf8;image[i*2+1]=0;}
  assert(proposer.find(image.data(),image.size(),w,h,proposals)==0);
  return 0;
}
