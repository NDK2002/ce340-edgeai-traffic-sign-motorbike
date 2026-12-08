"""Create train-only ROI composites with traced train scene backgrounds.

Validation/test images and labels are copied unchanged. This augments existing
training evidence; it does not create new independent road/camera observations.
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


BLUE_SIGNS={'vong_xuyen','huong_di_thang'}
YELLOW_SIGNS={'di_cham','giao_nhau_den_tin_hieu'}


def foreground(image, row):
    """Keep the annotated sign; use its coloured outer contour when unambiguous."""
    h,w=image.shape[:2]
    crop=np.array([float(row[k]) for k in ('crop_x1','crop_y1','crop_x2','crop_y2')])
    box=np.array([float(row[k]) for k in ('box_x1','box_y1','box_x2','box_y2')])
    rel=(box-crop[[0,1,0,1]])/np.maximum(1.,(crop[[2,3,2,3]]-crop[[0,1,0,1]]))
    x1,y1,x2,y2=np.rint(rel*np.array([w,h,w,h])).astype(int)
    x1,y1=max(0,x1),max(0,y1);x2,y2=min(w,x2),min(h,y2)
    if x2<=x1 or y2<=y1: raise ValueError('Invalid sign rectangle: '+row['file'])
    hsv=cv2.cvtColor(image,cv2.COLOR_BGR2HSV)
    hue,sat,value=cv2.split(hsv)
    # Rim colour by class name, so the same code works for ROI v1 (13 classes) and v2 (11 classes).
    name=row.get('class_name','')
    if name in BLUE_SIGNS: colour=(hue>=90)&(hue<=140)&(sat>65)&(value>45)
    elif name in YELLOW_SIGNS: colour=(hue>=12)&(hue<=42)&(sat>65)&(value>45)
    else: colour=((hue<13)|(hue>165))&(sat>65)&(value>45)
    allowed=np.zeros((h,w),np.uint8);allowed[y1:y2,x1:x2]=255
    colour=(colour.astype(np.uint8)*255)&allowed
    colour=cv2.morphologyEx(colour,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    contours,_=cv2.findContours(colour,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    mask=np.zeros((h,w),np.uint8); method='annotated_rectangle'
    candidates=[]
    for contour in contours:
        x,y,cw,ch=cv2.boundingRect(contour)
        area=cv2.contourArea(contour)
        if cw*ch>=0.25*(x2-x1)*(y2-y1) and area>=0.25*cw*ch and 0.45<cw/ch<2.0:
            candidates.append((area,contour))
    if candidates:
        contour=max(candidates,key=lambda x:x[0])[1]
        cv2.fillConvexPoly(mask,cv2.convexHull(contour),255)
        mask=cv2.dilate(mask,np.ones((3,3),np.uint8))
        # Never take pixels outside the trusted annotated rectangle plus one pixel.
        mask &= cv2.dilate(allowed,np.ones((3,3),np.uint8))
        method='colour_hull'
    else: mask[y1:y2,x1:x2]=255
    ys,xs=np.nonzero(mask)
    return image[ys.min():ys.max()+1,xs.min():xs.max()+1],mask[ys.min():ys.max()+1,xs.min():xs.max()+1],method


def composite(sign, mask, background, rng):
    canvas=cv2.resize(background,(128,128)).copy()
    patch_h,patch_w=sign.shape[:2]
    scale=rng.uniform(0.65,0.86)*128/max(patch_h,patch_w)
    sw,sh=max(1,round(patch_w*scale)),max(1,round(patch_h*scale))
    sign=cv2.resize(sign,(sw,sh));mask=cv2.resize(mask,(sw,sh),interpolation=cv2.INTER_LINEAR)
    padded=np.zeros((128,128,3),np.uint8);alpha=np.zeros((128,128),np.uint8)
    x=(128-sw)//2+rng.randint(-5,5);y=(128-sh)//2+rng.randint(-5,5)
    padded[y:y+sh,x:x+sw]=sign;alpha[y:y+sh,x:x+sw]=mask
    transform=cv2.getRotationMatrix2D((64,64),rng.uniform(-7,7),1.0)
    padded=cv2.warpAffine(padded,transform,(128,128))
    alpha=cv2.warpAffine(alpha,transform,(128,128)).astype(np.float32)[...,None]/255.
    # Sharper alpha avoids dark edge interpolation bleeding too far into the sign.
    alpha=np.clip(alpha*1.1,0,1)
    result=padded.astype(np.float32)*alpha+canvas.astype(np.float32)*(1-alpha)
    gamma=rng.uniform(0.8,1.25)
    result=np.clip(255.*np.power(np.clip(result/255.,0,1),gamma),0,255).astype(np.uint8)
    if rng.random()<0.2: result=cv2.GaussianBlur(result,(3,3),0.5)
    ys,xs=np.nonzero(alpha[...,0]>=0.5)
    return result,(int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dataset',type=Path,default=Path('ce340_roi_cls_v2'))
    p.add_argument('--output',type=Path,default=Path('01_dataset/processed/roi_context_aug'))
    p.add_argument('--per-class',type=int,default=300)
    p.add_argument('--seed',type=int,default=42)
    args=p.parse_args();rng=random.Random(args.seed)
    source=args.dataset.resolve();out=args.output.resolve()
    if out.exists(): raise FileExistsError(out)
    with (source/'manifest.csv').open(newline='',encoding='utf-8-sig') as f:
        reader=csv.DictReader(f);fields=list(reader.fieldnames);rows=list(reader)
    fields+=['parent_file','background_source','augmentation']
    backgrounds=[r for r in rows if r['split']=='train' and r['kind']=='scene']
    if not backgrounds: raise ValueError('Need train-only scene backgrounds')
    out.mkdir(parents=True)
    shutil.copy2(source/'classes.txt',out/'classes.txt')
    preserved=0
    for row in rows:
        src=source/row['file'];dest=out/row['file'];dest.parent.mkdir(parents=True,exist_ok=True)
        try: os.link(src,dest)
        except OSError: shutil.copy2(src,dest)
        if row['split']!='train':
            assert hashlib.sha256(src.read_bytes()).digest()==hashlib.sha256(dest.read_bytes()).digest()
            preserved+=1
    synthetic=[];methods=Counter();counts=Counter()
    # Each observed training sign contributes at most twice; rare classes aren't fabricated as new classes.
    classes=[c.strip() for c in (source/'classes.txt').read_text(encoding='utf-8-sig').splitlines() if c.strip()]
    for cid in range(len(classes)-1):  # every sign class; background is the last id
        group=[r for r in rows if r['split']=='train' and r['kind']=='sign' and int(r['class_id'])==cid]
        choices=group*2;rng.shuffle(choices)
        for index,row in enumerate(choices[:args.per_class]):
            bg=rng.choice(backgrounds)
            image=cv2.imread(str(source/row['file']));scene=cv2.imread(str(source/bg['file']))
            if image is None or scene is None: raise ValueError('Unreadable train image')
            sign,mask,method=foreground(image,row)
            result,new_box=composite(sign,mask,scene,rng)
            rel=Path(row['file']).parent/f'context_{cid:02d}_{index:04d}.jpg'
            if not cv2.imwrite(str(out/rel),result,[cv2.IMWRITE_JPEG_QUALITY,95]): raise OSError(out/rel)
            augmented=dict(row,file=rel.as_posix(),kind='synthetic_sign',parent_file=row['file'],
                           background_source=bg['file'],augmentation=method)
            augmented.update(dict(zip(('box_x1','box_y1','box_x2','box_y2'),new_box)))
            augmented.update(crop_x1=0,crop_y1=0,crop_x2=128,crop_y2=128)
            synthetic.append(augmented);counts[str(cid)]+=1;methods[method]+=1
    with (out/'manifest.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows+synthetic)
    summary=dict(source=str(source),output=str(out),seed=args.seed,original_rows=len(rows),
                 augmented_rows=len(synthetic),generated_per_class=dict(counts),mask_methods=dict(methods),
                 unchanged_val_test_images=preserved,
                 note='Only training foregrounds and training scene backgrounds used. No new real-world/camera observations. Original labels/splits retained.')
    (out/'augmentation_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
