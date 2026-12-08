"""Add explicitly synthetic speed symbols and out-of-scope hard negatives to train.

No held-out pixels, labels or fonts are downloaded. Font files are not copied.
This dataset supplements real crops; rendered graphics are not camera evidence.
"""
import argparse
import csv
import hashlib
import json
import os
import random
import shutil
from collections import Counter
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def render_speed(speed, background, font_path, rng):
    side=rng.randint(82,108)
    patch=Image.new('RGB',(128,128),(0,0,0));mask=Image.new('L',(128,128),0)
    draw=ImageDraw.Draw(patch);alpha=ImageDraw.Draw(mask)
    x=(128-side)//2+rng.randint(-3,3);y=(128-side)//2+rng.randint(-3,3)
    box=(x,y,x+side,y+side)
    draw.ellipse(box,fill=(rng.randint(180,240),rng.randint(0,30),rng.randint(0,30)))
    alpha.ellipse(box,fill=255)
    rim=rng.randint(4,8);white=rng.randint(205,255)
    draw.ellipse((x+rim,y+rim,x+side-rim,y+side-rim),fill=(white,white,white))
    font=ImageFont.truetype(str(font_path),round(side*(.52 if len(str(speed))==2 else .42)))
    bounds=draw.textbbox((0,0),str(speed),font=font)
    tx=x+(side-(bounds[2]-bounds[0]))/2-bounds[0]
    ty=y+(side-(bounds[3]-bounds[1]))/2-bounds[1]
    draw.text((tx,ty),str(speed),font=font,fill=(rng.randint(0,35),)*3)
    pixels=np.asarray(patch)
    a=np.asarray(mask)
    rotation=cv2.getRotationMatrix2D((64,64),rng.uniform(-9,9),1.)
    pixels=cv2.warpAffine(pixels,rotation,(128,128));a=cv2.warpAffine(a,rotation,(128,128))
    if rng.random()<.35:
        bg=np.full((128,128,3),(rng.randint(0,35),rng.randint(45,120),rng.randint(120,220)),np.uint8)
    else:bg=np.asarray(background.resize((128,128))).copy()
    result=pixels*(a[...,None]/255.)+bg*(1-a[...,None]/255.)
    result=np.clip(result*rng.uniform(.65,1.15),0,255).astype(np.uint8)
    # Simulate a sign observed at a lower effective resolution, then cropped/upscaled.
    low=rng.choice((24,32,48,64,96,128))
    result=cv2.resize(cv2.resize(result,(low,low),interpolation=cv2.INTER_AREA),(128,128),interpolation=cv2.INTER_LINEAR)
    ys,xs=np.nonzero(a>127)
    return Image.fromarray(result),(int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dataset',type=Path,default=Path('01_dataset/processed/roi_context_aug_v2'))
    p.add_argument('--output',type=Path,default=Path('01_dataset/processed/roi_speed_synthetic_v1'))
    p.add_argument('--font-dir',type=Path,default=Path('C:/Windows/Fonts'))
    p.add_argument('--seed',type=int,default=43)
    args=p.parse_args();rng=random.Random(args.seed)
    fonts=[args.font_dir/name for name in ('arialbd.ttf','bahnschrift.ttf','tahomabd.ttf','calibrib.ttf','segoeuib.ttf','impact.ttf','timesbd.ttf') if (args.font_dir/name).is_file()]
    if not fonts:fonts=sorted(args.font_dir.glob('*.ttf'))[:12]
    if not fonts:raise FileNotFoundError('No supported local fonts; pass --font-dir')
    if args.output.exists():raise FileExistsError(args.output)
    with (args.dataset/'manifest.csv').open(newline='',encoding='utf-8-sig') as f:
        reader=csv.DictReader(f);fields=list(reader.fieldnames);rows=list(reader)
    fields+=['rendered_number','font_name']
    backgrounds=[r for r in rows if r['split']=='train' and r['kind']=='scene']
    classes=[c.strip() for c in (args.dataset/'classes.txt').read_text(encoding='utf-8-sig').splitlines() if c.strip()]
    if classes[-1]!='background':raise ValueError('classes.txt must end with background')
    speed_id={n:classes.index(f'toc_do_{n}') for n in (40,50,60)}
    background_id=len(classes)-1  # 10 in ce340_roi_cls_v2, 12 in v1
    args.output.mkdir(parents=True)
    shutil.copy2(args.dataset/'classes.txt',args.output/'classes.txt')
    for row in rows:
        source=args.dataset/row['file'];dest=args.output/row['file'];dest.parent.mkdir(parents=True,exist_ok=True)
        try:os.link(source,dest)
        except OSError:shutil.copy2(source,dest)
    added=[];counts=Counter()
    plan=[(n,speed_id[n],200) for n in (40,50,60)]+[(n,background_id,100) for n in (30,70,80,100)]
    for number,cid,count in plan:
        for i in range(count):
            bg=rng.choice(backgrounds);font=rng.choice(fonts)
            with Image.open(args.dataset/bg['file']) as image:
                rendered,box=render_speed(number,image.convert('RGB'),font,rng)
            folder=next(Path(r['file']).parent for r in rows if r['split']=='train' and int(r['class_id'])==cid)
            rel=folder/f'render_speed_{number}_{i:04d}.jpg';rendered.save(args.output/rel,quality=95)
            row=dict.fromkeys(fields,'')
            row.update(file=rel.as_posix(),split='train',class_id=cid,class_name=classes[cid],kind='rendered_speed',
                       source_image=rel.name,crop_x1=0,crop_y1=0,crop_x2=128,crop_y2=128,
                       background_source=bg['file'],augmentation='procedural_speed_symbol',rendered_number=number,font_name=font.name)
            row.update(dict(zip(('box_x1','box_y1','box_x2','box_y2'),box)))
            added.append(row);counts[str(cid)]+=1
    with (args.output/'manifest.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows+added)
    prior=json.loads((args.dataset/'augmentation_summary.json').read_text(encoding='utf-8'))
    summary=dict(prior,source=str(args.dataset.resolve()),output=str(args.output.resolve()),seed=args.seed,
                 augmented_rows=prior['augmented_rows']+len(added),new_rendered_rows=len(added),
                 rendered_per_class=dict(counts),font_names=[p.name for p in fonts],
                 font_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in fonts},
                 note='Train-only rendered speed symbols, plus prior train-only composites. Out-of-scope speeds 30/70/80/100 use the background class (last id). No new real-world/camera observations.')
    (args.output/'augmentation_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
