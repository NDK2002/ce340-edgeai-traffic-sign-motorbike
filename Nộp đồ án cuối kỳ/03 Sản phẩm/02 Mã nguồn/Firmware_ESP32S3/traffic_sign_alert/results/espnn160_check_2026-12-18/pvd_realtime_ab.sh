#!/bin/zsh
# Chạy clip PVD phát thường (không dừng hình) với HUD chấm GT, lần lượt firmware esp-nn 1.6.0 rồi 1.5.0.
REPO="/Users/duyvu/Downloads/CE340.G12.LT.TTNT - Trí tuệ nhân tạo cho hệ thống nhúng/ce340-edgeai-traffic-sign-motorbike/05_firmware_esp32s3/traffic_sign_alert"
OUT="$REPO/results/espnn160_check_2026-12-18/pvd_realtime"
mkdir -p "$OUT"
cd "$REPO"
for tag in nn160 nn150; do
  zsh ~/ce340-data/fw/flash.sh ~/ce340-data/fw/qvga_$tag
  sleep 4
  ~/ce340-viewer-venv/bin/python tools/demo_hud.py --video ~/ce340-data/pvd/demo_framed/demo_pvd_framed.mp4 \
    --gt ~/ce340-data/pvd/demo_framed/gt.csv --port $(ls /dev/cu.usbmodem* | head -1) --canvas 1512x945 \
    --hud-width 420 --fullscreen --out "$OUT/$tag" > /tmp/hud_$tag.log 2>&1 &
  HUD=$!
  for i in $(seq 1 200); do
    sleep 2
    ls "$OUT/$tag"/hud_*/summary.md >/dev/null 2>&1 && break
  done
  kill $HUD 2>/dev/null
  sleep 2
done
echo done > "$OUT/done"
