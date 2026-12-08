"""Mine train-frame background proposals misclassified as traffic signs.

Exclude every annotated sign plus a safety margin. Never read val/test full
frames for mining. Labels are annotation-derived, so a visual review remains
necessary to catch missing source annotations. The colour proposer is used to
find challenging negatives, not claimed as a successful road detector.
"""
import argparse
import csv
import hashlib
import json
import os
import shutil
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from evaluate_roi_proposals import proposals


def disjoint_from_signs(rect, boxes, margin=8):
    x,y,w,h=rect[:4]
    return all(x+w <= x1-margin or x >= x2+margin or y+h <= y1-margin or y >= y2+margin
               for x1,y1,x2,y2 in boxes)


def select_diverse(candidates, maximum):
    buckets=defaultdict(list)
    for row in candidates:buckets[row['predicted_class']].append(row)
    for bucket in buckets.values():bucket.sort(key=lambda r:r['score'],reverse=True)
    selected=[];used=set()
    while len(selected)<maximum:
        changed=False
        for cid in sorted(buckets):
            bucket=buckets[cid]
            while bucket and bucket[0]['source_image'] in used:bucket.pop(0)
            if bucket:
                row=bucket.pop(0);selected.append(row);used.add(row['source_image']);changed=True
                if len(selected)>=maximum:break
        if not changed:break
    return selected


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--frames',type=Path,default=Path('01_dataset/processed'))
    p.add_argument('--dataset',type=Path,default=Path('01_dataset/processed/roi_context_aug_v2'))
    p.add_argument('--model',type=Path,default=Path('runs/roi_classifier_context_balanced/best.keras'))
    p.add_argument('--runner',type=Path,default=Path('runs/roi_proposals_runner.exe'))
    p.add_argument('--output',type=Path,default=Path('01_dataset/processed/roi_hard_background_v1'))
    p.add_argument('--maximum',type=int,default=400)
    p.add_argument('--min-score',type=float,default=.6)
    p.add_argument('--exclude-review-csv',type=Path,help='Optional reviewed exclusions with a file column')
    args=p.parse_args()
    if args.output.exists():raise FileExistsError(args.output)
    import tensorflow as tf
    tf.config.threading.set_intra_op_parallelism_threads(2)
    tf.config.threading.set_inter_op_parallelism_threads(2)
    model=tf.keras.models.load_model(args.model,compile=False)
    classes=[c.strip() for c in (args.dataset/'classes.txt').read_text(encoding='utf-8-sig').splitlines() if c.strip()]
    background_id=len(classes)-1  # background is the last class (10 in ce340_roi_cls_v2, 12 in v1)
    if classes[-1]!='background' or model.output_shape[-1]!=len(classes):
        raise ValueError(f'Model outputs {model.output_shape[-1]} classes; classes.txt lists {len(classes)} with background last')
    process=subprocess.Popen([str(args.runner.resolve())],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    candidates=[];batch=[];metadata=[];count=0
    def infer():
        if not batch:return
        scores=model(np.stack(batch)/127.5-1.,training=False).numpy()
        for info,probs in zip(metadata,scores):
            cid=int(np.argmax(probs));score=float(probs[cid])
            if cid<background_id and score>=args.min_score:candidates.append(dict(info,predicted_class=cid,score=score))
        batch.clear();metadata.clear()
    try:
        for path in sorted((args.frames/'images/train').glob('*')):
            if path.suffix.lower() not in ('.jpg','.jpeg','.png'):continue
            label=args.frames/'labels/train'/(path.stem+'.txt')
            if not label.is_file():raise FileNotFoundError(label)
            boxes=[]
            for line in label.read_text().splitlines():
                if not line.strip():continue
                _,cx,cy,w,h=map(float,line.split())
                boxes.append(((cx-w/2)*640,(cy-h/2)*480,(cx+w/2)*640,(cy+h/2)*480))
            with Image.open(path) as original:
                ow,oh=original.size;image=original.convert('RGB').resize((640,480),Image.Resampling.BILINEAR)
            for proposal in proposals(process,image):
                if not disjoint_from_signs(proposal,boxes):continue
                x,y,w,h=map(int,proposal[:4])
                crop=image.crop((x,y,x+w,y+h)).resize((128,128),Image.Resampling.BILINEAR)
                batch.append(np.asarray(crop,dtype=np.float32))
                metadata.append(dict(source_image=path.name,x=x,y=y,w=w,h=h,source_w=ow,source_h=oh))
                if len(batch)>=32:infer()
            count+=1
            if count%500==0:print(f'train frames {count}, high-confidence false proposals {len(candidates)}',flush=True)
        infer()
    finally:
        process.stdin.close();process.stdout.close()
        if process.wait(timeout=10)!=0:raise RuntimeError('Proposal runner failed')
    selected=select_diverse(candidates,args.maximum)
    if not selected:raise RuntimeError('No hard negatives found; do not fabricate samples')
    with (args.dataset/'manifest.csv').open(newline='',encoding='utf-8-sig') as f:
        reader=csv.DictReader(f);fields=list(reader.fieldnames);rows=list(reader)
    fields+=['mining_score','mining_class','mining_margin_pixels']
    args.output.mkdir(parents=True)
    shutil.copy2(args.dataset/'classes.txt',args.output/'classes.txt')
    for row in rows:
        src=args.dataset/row['file'];dest=args.output/row['file'];dest.parent.mkdir(parents=True,exist_ok=True)
        try:os.link(src,dest)
        except OSError:shutil.copy2(src,dest)
    bg_dir=next(Path(r['file']).parent for r in rows if r['split']=='train' and int(r['class_id'])==background_id)
    added=[];review=[]
    exclusions=set()
    if args.exclude_review_csv:
        with args.exclude_review_csv.open(newline='',encoding='utf-8-sig') as f:
            exclusions={r['file'] for r in csv.DictReader(f)}
    for i,info in enumerate(selected):
        source=args.frames/'images/train'/info['source_image']
        with Image.open(source) as image:image=image.convert('RGB').resize((640,480),Image.Resampling.BILINEAR)
        x,y,w,h=(info[k] for k in ('x','y','w','h'))
        patch=image.crop((x,y,x+w,y+h)).resize((128,128),Image.Resampling.BILINEAR)
        rel=bg_dir/f'hard_background_{i:04d}.jpg'
        if rel.as_posix() in exclusions:continue
        patch.save(args.output/rel,quality=95)
        row=dict.fromkeys(fields,'')
        row.update(file=rel.as_posix(),split='train',class_id=background_id,class_name='background',kind='mined_background',
                   source_image=info['source_image'],crop_x1=x*info['source_w']/640,crop_y1=y*info['source_h']/480,
                   crop_x2=(x+w)*info['source_w']/640,crop_y2=(y+h)*info['source_h']/480,
                   mining_score=info['score'],mining_class=info['predicted_class'],mining_margin_pixels=8)
        added.append(row)
        if i<64:review.append((patch,info))
    with (args.output/'manifest.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows+added)
    sheet=Image.new('RGB',(1024,8*144),'#20252b');draw=ImageDraw.Draw(sheet)
    for i,(image,info) in enumerate(review):
        x=(i%8)*128;y=(i//8)*144;sheet.paste(image.resize((120,120)),(x,y+20))
        draw.text((x,y),f"pred {info['predicted_class']} {info['score']:.2f}",fill='white')
    sheet.save(args.output/'hard_negative_review.jpg')
    summary=dict(source=str(args.dataset.resolve()),source_frames=str((args.frames/'images/train').resolve()),
                 train_frames_scanned=count,candidates_above_threshold=len(candidates),added_hard_negatives=len(added),
                 selected_before_review=len(selected),excluded_by_review=len(selected)-len(added),
                 selected_by_predicted_class=dict(Counter(r['mining_class'] for r in added)),
                 unique_source_frames=len({r['source_image'] for r in added}),margin_pixels_vga=8,
                 held_out_unchanged=True,mining_model=str(args.model),
                 mining_model_sha256=hashlib.sha256(args.model.read_bytes()).hexdigest(),
                 note='No annotated target bbox overlap, one crop per source frame. Annotation-derived background labels; review for missing annotations. No detector recall claim or new camera observations.')
    (args.output/'mining_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    prior=json.loads((args.dataset/'augmentation_summary.json').read_text(encoding='utf-8'))
    prior.update(output=str(args.output.resolve()),augmented_rows=prior['augmented_rows']+len(added),mining_summary=summary)
    (args.output/'augmentation_summary.json').write_text(json.dumps(prior,indent=2),encoding='utf-8')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
