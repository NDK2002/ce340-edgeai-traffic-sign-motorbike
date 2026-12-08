"""Temperature calibration must remain stable and preserve the class argmax."""
import importlib.util
import sys
from pathlib import Path
import unittest

import numpy as np

PARENT=Path(__file__).resolve().parents[1]/'roi';sys.path.insert(0,str(PARENT))
spec=importlib.util.spec_from_file_location('calibrate_roi_temperature',PARENT/'calibrate_roi_temperature.py')
cal=importlib.util.module_from_spec(spec);spec.loader.exec_module(cal)


class TemperatureTests(unittest.TestCase):
    def test_stable_for_large_logits(self):
        result=cal.softmax([[1000.,0.,-1000.]],2.)
        self.assertTrue(np.isfinite(result).all())
        np.testing.assert_allclose(result.sum(axis=1),1.)

    def test_preserves_argmax_and_softens_confidence(self):
        logits=np.array([[1.,0.,-1.],[-3.,0.,4.]])
        before=cal.softmax(logits,1.);after=cal.softmax(logits,3.)
        np.testing.assert_array_equal(before.argmax(axis=1),after.argmax(axis=1))
        self.assertTrue(np.all(after.max(axis=1)<before.max(axis=1)))

    def test_rejects_invalid_temperature(self):
        for value in (0,-1,float('nan')):
            with self.assertRaises(ValueError):cal.softmax([[1.,0.]],value)


if __name__=='__main__':unittest.main()
