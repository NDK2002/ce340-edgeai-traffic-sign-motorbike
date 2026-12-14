#!/usr/bin/env bash
# So 2 firmware trên cùng bộ mẫu, chạy xen kẽ A B A B trên bo (bench màn hình).
# Dùng: ab_bench.sh <port> <out_dir> <samples.csv> <images_dir> <box> <fwA_dir> <fwB_dir> [rounds]
# fw*_dir chứa bootloader.bin, partitions.bin, firmware.bin (bản build esp32s3_qvga).
set -euo pipefail
PORT=$1 OUT=$2 SAMPLES=$3 IMAGES=$4 BOX=$5 A=$6 B=$7 ROUNDS=${8:-2}
HERE="$(cd "$(dirname "$0")" && pwd)"
PY=${PY:-python3}
if [ -n "${ESPTOOL:-}" ]; then
  read -r -a ESPTOOL_CMD <<< "$ESPTOOL"
elif [ -x "$HOME/.platformio-venv/bin/python" ] && [ -f "$HOME/.platformio/packages/tool-esptoolpy/esptool.py" ]; then
  ESPTOOL_CMD=("$HOME/.platformio-venv/bin/python" "$HOME/.platformio/packages/tool-esptoolpy/esptool.py")
elif command -v esptool.py >/dev/null 2>&1; then
  ESPTOOL_CMD=("$(command -v esptool.py)")
elif command -v esptool >/dev/null 2>&1; then
  ESPTOOL_CMD=("$(command -v esptool)")
else
  echo "Không tìm thấy esptool; đặt ESPTOOL hoặc PYTHON ESPTOOL" >&2
  exit 1
fi
mkdir -p "$OUT"
flash() {
  "${ESPTOOL_CMD[@]}" --chip esp32s3 --port "$PORT" --baud 921600 --before default_reset --after hard_reset \
    write_flash --flash_mode keep --flash_size keep \
    0x0 "$1/bootloader.bin" 0x8000 "$1/partitions.bin" 0x10000 "$1/firmware.bin" 2>&1 | grep -c "Hash of data verified" \
    | grep -qx 3 || { echo "nạp $1 lỗi" >&2; exit 1; }
  shasum -a 256 "$1/firmware.bin" | cut -c1-16
}
for r in $(seq 1 "$ROUNDS"); do
  for tag in A B; do
    fw=$A; [ "$tag" = B ] && fw=$B
    name="r${r}_${tag}_$(basename "$fw")"
    echo "== $name: nạp $(flash "$fw")"
    sleep 6
    "$PY" "$HERE/screen_bench.py" run --port "$PORT" --out "$OUT/$name" --samples "$SAMPLES" \
      --images "$IMAGES" --box "$BOX" --hold 5 --gap 2 | tail -1
    python3 -I "$HERE/bench_score.py" "$OUT/$name" -o "$OUT/$name/score.md" | sed -n '4,7p'
  done
done
