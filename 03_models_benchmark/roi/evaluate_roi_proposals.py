"""Measure the firmware C++ ROI proposer on full frames, without a classifier.

Compile host_tests/roi_proposals_runner.cpp first. This deliberately measures
proposal recall separately from crop classification accuracy. Host timings must
not be reported as ESP32 latency/FPS.
"""
import argparse
import csv
import json
import struct
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


def rgb565_bytes(image):
    rgb = np.asarray(image, dtype=np.uint16)
    packed = ((rgb[..., 0] >> 3) << 11) | ((rgb[..., 1] >> 2) << 5) | (rgb[..., 2] >> 3)
    return packed.astype(">u2").tobytes()


def proposals(process, image):
    process.stdin.write(struct.pack("<II", *image.size) + rgb565_bytes(image))
    process.stdin.flush()
    line = process.stdout.readline().decode("ascii").split()
    if not line:
        raise RuntimeError("C++ proposal runner terminated unexpectedly")
    return [[float(x) for x in line[1+i*5:6+i*5]] for i in range(int(line[0]))]


def overlap(box, candidate):
    x1, y1, x2, y2 = box
    x, y, w, h = candidate[:4]
    inter = max(0, min(x2, x+w)-max(x1,x)) * max(0, min(y2,y+h)-max(y1,y))
    area = (x2-x1)*(y2-y1)
    return inter / max(1e-9, area+w*h-inter), inter / max(1e-9, area), w*h/max(1e-9,area)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--runner", type=Path, default=Path("runs/roi_proposals_runner.exe"))
    p.add_argument("--dataset", type=Path, default=Path("01_dataset/processed"))
    p.add_argument("--split", choices=("val", "test"), default="val")
    p.add_argument("--output", type=Path, default=Path("runs/roi_proposals_val"))
    args = p.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    process = subprocess.Popen([str(args.runner.resolve())], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    rows = []
    samples = []
    frames = 0
    counts = []
    try:
        for path in sorted((args.dataset/"images"/args.split).glob("*")):
            if path.suffix.lower() not in (".jpg", ".jpeg", ".png"): continue
            image = Image.open(path).convert("RGB")
            original_w, original_h = image.size
            image = image.resize((640, 480), Image.Resampling.BILINEAR)
            found = proposals(process, image)[:3]  # same inference budget as firmware
            counts.append(len(found)); frames += 1
            label = args.dataset/"labels"/args.split/(path.stem+".txt")
            if not label.is_file():
                raise FileNotFoundError(f"Missing labels for {path}")
            boxes = []
            for line in label.read_text().splitlines():
                fields = line.split()
                if not fields: continue
                cid = int(fields[0])
                if cid >= 12: continue
                cx,cy,w,h = map(float,fields[1:])
                box = ((cx-w/2)*640,(cy-h/2)*480,(cx+w/2)*640,(cy+h/2)*480)
                boxes.append(box)
                matches = [overlap(box,c) for c in found]
                rows.append(dict(image=path.name, class_id=cid,
                                 eligible_12px=min(w*original_w,h*original_h)>=12,
                                 recall_iou50=int(any(m[0]>=0.5 for m in matches)),
                                 usable_crop=int(any(m[1]>=0.8 and m[2]<=4 for m in matches)),
                                 fixed_crop_usable=int(overlap(box,[480,0,160,160])[1]>=0.8 and
                                                       overlap(box,[480,0,160,160])[2]<=4)))
            if len(samples) < 8:
                draw = ImageDraw.Draw(image)
                for box in boxes: draw.rectangle(box, outline="yellow", width=2)
                for x,y,w,h,score in found:
                    draw.rectangle((x,y,x+w,y+h), outline="cyan", width=2)
                draw.text((5,5), f"{args.split}: GT=yellow, proposals=cyan", fill="white")
                samples.append(image.resize((320,240)))
    finally:
        process.stdin.close(); process.stdout.close()
        status = process.wait(timeout=10)
        if status != 0: raise RuntimeError(f"Runner exit {status}")
    def summarize(selected):
        n = len(selected)
        return dict(signs=n, recall_iou50=sum(r['recall_iou50'] for r in selected)/n if n else None,
                    usable_crop_recall=sum(r['usable_crop'] for r in selected)/n if n else None,
                    fixed_crop_usable_recall=sum(r['fixed_crop_usable'] for r in selected)/n if n else None)
    summary = dict(split=args.split, frames=frames, max_inferences_per_frame=3,
                   grid=[160,120], frame=[640,480], mean_proposals=float(np.mean(counts)),
                   all_signs=summarize(rows), eligible_signs=summarize([r for r in rows if r['eligible_12px']]),
                   per_class={str(c):summarize([r for r in rows if r['class_id']==c]) for c in range(12)},
                   definition="Usable crop: covers >=80% of GT with crop area <=4x GT area. Recall@IoU.5 also reported. No classifier accuracy or board performance measured.")
    with (args.output/'proposal_per_sign.csv').open('w',newline='',encoding='utf-8') as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]) if rows else ['image'])
        writer.writeheader(); writer.writerows(rows)
    (args.output/'proposal_metrics.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    if samples:
        montage = Image.new('RGB',(1280,480))
        for i,im in enumerate(samples): montage.paste(im,((i%4)*320,(i//4)*240))
        montage.save(args.output/'proposal_examples.jpg')
    print(json.dumps(summary,indent=2))


if __name__ == '__main__': main()
