#!/bin/zsh
# Biến thể fine-tune 17/12 (cấu hình gốc s9b + dữ liệu yt17), mỗi bản lượng tử INT8 bằng 150 crop calibration của S8.
REPO="/Users/duyvu/Downloads/CE340.G12.LT.TTNT - Trí tuệ nhân tạo cho hệ thống nhúng/ce340-edgeai-traffic-sign-motorbike"
PY=~/ce340-tf-venv/bin/python
COMMON=(--dataset ~/ce340-data/roi_ctx_v3 --alpha 0.5 --imgsz 128 --warm-start ~/ce340-data/s8_dynamic_batch.keras
        --head-epochs 0 --fine-tune-epochs 12 --fine-tune-layers 90 --fine-tune-lr 2e-5 --camera-augmentation
        --occlusion-probability 0.3 --backlight-probability 0.2 --class-weight-power 0.25 --threads 8)
cd "$REPO"
run() {
  local name=$1; shift
  $PY 03_models_benchmark/roi/train_roi_classifier.py "${COMMON[@]}" --output ~/ce340-data/runs/$name "$@" > ~/ce340-data/runs/$name.log 2>&1
  $PY 04_tinyml_optimization/requant_calibration_probe.py --keras ~/ce340-data/runs/$name/mobilenetv2_roi_cls.keras \
    --calib ~/ce340-precheck/trung_0912/roi11/calibration --bench /tmp/demo_bench --ref-tflite /tmp/s8_ref.tflite \
    --variants base --out ~/ce340-data/runs/$name/int8 2>&1 | grep -E "acc63|FP32" > ~/ce340-data/runs/$name/int8_probe.txt
}
run s11
run s12 --zoom-out-probability 0.3
echo done > ~/ce340-data/runs/variants.done
