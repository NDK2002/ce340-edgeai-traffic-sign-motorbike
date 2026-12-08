"""Protect sign interiors and held-out images during train-only augmentation."""
import csv
import importlib.util
import random
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import cv2
import numpy as np

MODULE=Path(__file__).resolve().parents[1]/'roi'/'augment_roi_backgrounds.py'
spec=importlib.util.spec_from_file_location('augment_roi_backgrounds',MODULE)
aug=importlib.util.module_from_spec(spec);spec.loader.exec_module(aug)


class ContextAugmentationTests(unittest.TestCase):
    def row(self):
        return dict(file='train/00/sign.jpg',split='train',class_id='0',class_name='class0',kind='sign',
                    source_image='train.jpg',box_x1='15',box_y1='15',box_x2='113',box_y2='113',
                    crop_x1='0',crop_y1='0',crop_x2='128',crop_y2='128')

    def ring(self):
        image=np.full((128,128,3),240,np.uint8)
        cv2.circle(image,(64,64),45,(0,0,220),5)
        cv2.rectangle(image,(58,43),(67,80),(0,0,0),-1)
        return image

    def test_coloured_rim_keeps_white_interior_and_symbol(self):
        image=self.ring();patch,mask,method=aug.foreground(image,self.row())
        self.assertEqual(method,'colour_hull')
        self.assertGreater(mask[mask.shape[0]//2,mask.shape[1]//2],200)
        self.assertTrue(np.any(np.all(patch<20,axis=2)&(mask>200)))
        self.assertTrue(np.any(np.all(patch>200,axis=2)&(mask>200)))
        result,box=aug.composite(patch,mask,np.zeros((128,128,3),np.uint8),random.Random(42))
        self.assertEqual(result.shape,(128,128,3))
        self.assertTrue(0<=box[0]<box[2]<=128 and 0<=box[1]<box[3]<=128)

    def test_missing_colour_uses_annotated_rectangle(self):
        patch,mask,method=aug.foreground(np.full((128,128,3),128,np.uint8),self.row())
        self.assertEqual(method,'annotated_rectangle')
        self.assertEqual(patch.shape,(98,98,3))
        self.assertTrue(np.all(mask==255))

    def test_generation_changes_only_training_and_traces_sources(self):
        with tempfile.TemporaryDirectory() as name:
            source=Path(name)/'input';out=Path(name)/'output';source.mkdir()
            (source/'classes.txt').write_text('\n'.join(f'class{i}' for i in range(13)))
            rows=[]
            for split in ('train','val','test'):
                row=dict(self.row(),split=split,file=f'{split}/00/sign.jpg',source_image=f'{split}.jpg')
                path=source/row['file'];path.parent.mkdir(parents=True)
                self.assertTrue(cv2.imwrite(str(path),self.ring()))
                rows.append(row)
            bg=dict(self.row(),file='train/12/background.jpg',class_id='12',class_name='class12',
                    kind='scene',source_image='background.jpg')
            path=source/bg['file'];path.parent.mkdir(parents=True)
            cv2.imwrite(str(path),np.full((128,128,3),70,np.uint8));rows.append(bg)
            with (source/'manifest.csv').open('w',newline='') as f:
                writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
            original={split:(source/f'{split}/00/sign.jpg').read_bytes() for split in ('val','test')}
            with patch.object(sys,'argv',['augment','--dataset',str(source),'--output',str(out),'--per-class','2']):
                aug.main()
            with (out/'manifest.csv').open(newline='') as f: generated=list(csv.DictReader(f))
            synth=[r for r in generated if r['kind']=='synthetic_sign']
            self.assertEqual(len(synth),2)
            self.assertTrue(all(r['split']=='train' and r['parent_file'].startswith('train/') and
                                r['background_source'].startswith('train/') for r in synth))
            for split in ('val','test'):self.assertEqual((out/f'{split}/00/sign.jpg').read_bytes(),original[split])


if __name__=='__main__':unittest.main()
