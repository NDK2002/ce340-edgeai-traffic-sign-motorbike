"""Audit ROI manifests and image quality without changing labels or splits."""
import argparse
import csv
import hashlib
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dataset',type=Path,default=Path('ce340_roi_cls_v2'))
    p.add_argument('--output',type=Path,default=Path('03_models_benchmark/roi_data_audit'))
    args=p.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    with (args.dataset/'manifest.csv').open(newline='',encoding='utf-8-sig') as f: rows=list(csv.DictReader(f))
    classes=(args.dataset/'classes.txt').read_text(encoding='utf-8-sig').splitlines()
    results=[];sources=defaultdict(set);digests=defaultdict(set);corrupt=[];bad_labels=[]
    for row in rows:
        path=args.dataset/row['file'];image=cv2.imread(str(path))
        if image is None: corrupt.append(row['file']);continue
        cid=int(row['class_id']);split=row['split']
        if not 0<=cid<len(classes) or classes[cid]!=row['class_name'] or Path(row['file']).parts[0]!=split:
            bad_labels.append(row['file'])
        sources[row['source_image']].add(split)
        digests[hashlib.sha256(path.read_bytes()).hexdigest()].add(split)
        hsv=cv2.cvtColor(image,cv2.COLOR_BGR2HSV);h,s,v=cv2.split(hsv)
        border=np.ones(image.shape[:2],dtype=bool);bh,bw=border.shape
        border[max(1,bh//10):-max(1,bh//10),max(1,bw//10):-max(1,bw//10)]=False
        blue=(h>=90)&(h<=140)&(s>65)&(v>45)
        gray=cv2.cvtColor(image,cv2.COLOR_BGR2GRAY)
        results.append(dict(file=row['file'],split=split,class_id=cid,class_name=row['class_name'],
                            kind=row['kind'],source_image=row['source_image'],
                            border_blue_fraction=float(blue[border].mean()),
                            laplacian_variance=float(cv2.Laplacian(gray,cv2.CV_64F).var()),
                            mean_brightness=float(gray.mean())))
    distributions=[]
    for cid,name in enumerate(classes):
        for split in ('train','val','test'):
            group=[r for r in results if r['class_id']==cid and r['split']==split]
            distributions.append(dict(class_id=cid,class_name=name,split=split,samples=len(group),
                                      median_border_blue=float(np.median([r['border_blue_fraction'] for r in group])) if group else None,
                                      median_laplacian_variance=float(np.median([r['laplacian_variance'] for r in group])) if group else None,
                                      unique_source_images=len({r['source_image'] for r in group})))
    for filename,data in (('image_quality.csv',results),('class_split_summary.csv',distributions)):
        with (args.output/filename).open('w',newline='',encoding='utf-8-sig') as f:
            writer=csv.DictWriter(f,fieldnames=list(data[0]));writer.writeheader();writer.writerows(data)
    summary=dict(manifest_rows=len(rows),readable_images=len(results),corrupt_images=corrupt,
                 metadata_mismatches=bad_labels,cross_split_source_images=sum(len(s)>1 for s in sources.values()),
                 cross_split_exact_image_hashes=sum(len(s)>1 for s in digests.values()),
                 empty_classes=[name for cid,name in enumerate(classes) if not any(r['class_id']==cid for r in results)],
                 definitions={'border_blue':'HSV blue fraction in outer 10% border; this is a colour statistic, not proof of mislabeling.',
                              'laplacian_variance':'Blur proxy only, not a calibrated quality threshold.'},
                 label_review='No automatic relabeling performed. Visual review sheets are evidence for human review, not independent annotations.')
    (args.output/'audit_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    for cid in (1,2,3,6,7,8,9,11):
        sheet=Image.new('RGB',(1024,432),'#20252b');draw=ImageDraw.Draw(sheet)
        for index,split in enumerate(('train','val','test')):
            group=[r for r in results if r['class_id']==cid and r['split']==split]
            selected=random.Random(42).sample(group,min(8,len(group)))
            draw.text((5,index*144),f'{cid:02d} {classes[cid]} {split}',fill='white')
            for j,row in enumerate(selected):
                with Image.open(args.dataset/row['file']) as image:
                    sheet.paste(image.convert('RGB').resize((120,120)),(j*128,index*144+20))
        sheet.save(args.output/f'class_{cid:02d}_review.jpg')
    print(json.dumps(summary,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
