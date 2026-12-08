"""Prevent known sign overlap and duplicate source frames in mined negatives."""
import importlib.util
import sys
import unittest
from pathlib import Path

PARENT=Path(__file__).resolve().parents[1]/'roi'
sys.path.insert(0,str(PARENT))
spec=importlib.util.spec_from_file_location('mine_roi_hard_negatives',PARENT/'mine_roi_hard_negatives.py')
mine=importlib.util.module_from_spec(spec);spec.loader.exec_module(mine)


class HardNegativeTests(unittest.TestCase):
    def test_excludes_overlap_and_nearby_boxes(self):
        boxes=[(100,100,140,140)]
        self.assertFalse(mine.disjoint_from_signs([90,90,60,60],boxes))
        self.assertFalse(mine.disjoint_from_signs([145,105,20,20],boxes))
        self.assertTrue(mine.disjoint_from_signs([150,105,20,20],boxes))
        self.assertTrue(mine.disjoint_from_signs([100,70,20,20],boxes))
        self.assertTrue(mine.disjoint_from_signs([100,100,20,20],[]))

    def test_one_crop_per_source_and_limit(self):
        rows=[dict(source_image='a',predicted_class=0,score=.99),
              dict(source_image='a',predicted_class=1,score=.98),
              dict(source_image='b',predicted_class=1,score=.8),
              dict(source_image='c',predicted_class=0,score=.9)]
        result=mine.select_diverse(rows,3)
        self.assertEqual(len(result),3)
        self.assertEqual(len({r['source_image'] for r in result}),3)
        self.assertEqual(len(mine.select_diverse(rows,1)),1)

    def test_round_robin_keeps_rare_error_class(self):
        rows=[dict(source_image=f'frame{i}',predicted_class=0,score=.99) for i in range(10)]
        rows.append(dict(source_image='rare',predicted_class=9,score=.61))
        result=mine.select_diverse(rows,2)
        self.assertEqual({r['predicted_class'] for r in result},{0,9})


if __name__=='__main__':unittest.main()
