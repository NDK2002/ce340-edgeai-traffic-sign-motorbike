"""Build a one-class sign-localization dataset while preserving Dataset v2 splits.

Known sign classes 0..11 become class 0. Images without target signs retain empty
labels. Images are hardlinked when possible, copied otherwise. Source labels and
images are never modified. This is input preparation, NOT a trained detector.
"""
import argparse
import hashlib
import json
import os
import shutil
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source', type=Path, default=Path('01_dataset/processed'))
    p.add_argument('--output', type=Path, default=Path('01_dataset/processed/sign_localizer'))
    args = p.parse_args()
    source, target = args.source.resolve(), args.output.resolve()
    if target.exists():
        raise FileExistsError(f'Refusing to overwrite dataset: {target}')
    splits = {}
    planned = []
    hashes = {}
    for split in ('train', 'val', 'test'):
        counts = dict(images=0, boxes=0, negatives=0)
        for image in sorted((source/'images'/split).glob('*')):
            if image.suffix.lower() not in ('.jpg','.jpeg','.png'): continue
            label = source/'labels'/split/(image.stem+'.txt')
            if not label.is_file(): raise FileNotFoundError(label)
            output_lines = []
            for line in label.read_text(encoding='utf-8').splitlines():
                if not line.strip(): continue
                values = line.split()
                if len(values) != 5: raise ValueError(f'Invalid YOLO label: {label}')
                cid = int(values[0]); cx,cy,w,h = map(float,values[1:])
                if not (0<=cx<=1 and 0<=cy<=1 and 0<w<=1 and 0<h<=1):
                    raise ValueError(f'Invalid box: {label}')
                if 0<=cid<12: output_lines.append('0 '+' '.join(values[1:]))
            digest = hashlib.sha256(image.read_bytes()).hexdigest()
            if digest in hashes and hashes[digest] != split:
                raise ValueError(f'Identical image found across splits: {image}')
            hashes[digest] = split
            counts['images'] += 1; counts['boxes'] += len(output_lines)
            counts['negatives'] += not output_lines
            planned.append((split,image,output_lines))
        if not counts['images']: raise ValueError(f'Empty split {split}')
        splits[split] = counts
    for split,image,lines in planned:
        image_dir=target/'images'/split; label_dir=target/'labels'/split
        image_dir.mkdir(parents=True,exist_ok=True); label_dir.mkdir(parents=True,exist_ok=True)
        dest=image_dir/image.name
        try: os.link(image,dest)
        except OSError: shutil.copy2(image,dest)
        (label_dir/(image.stem+'.txt')).write_text('\n'.join(lines)+('\n' if lines else ''),encoding='utf-8')
    (target/'data.yaml').write_text(
        f'path: {json.dumps(target.as_posix())}\ntrain: images/train\nval: images/val\ntest: images/test\nnc: 1\nnames: [traffic_sign]\n',
        encoding='utf-8')
    report={'source':str(source),'output':str(target),'splits':splits,
            'mapping':'Known sign IDs 0..11 -> traffic_sign ID 0. Unknown IDs omitted.',
            'leakage_check':'No identical image SHA256 across splits; video-group leakage remains governed by Dataset v2 split contract.'}
    (target/'preparation_summary.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))


if __name__=='__main__': main()
