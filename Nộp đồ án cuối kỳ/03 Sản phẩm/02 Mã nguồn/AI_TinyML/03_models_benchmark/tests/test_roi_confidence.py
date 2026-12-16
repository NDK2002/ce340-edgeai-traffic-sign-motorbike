"""Confidence gating must report missed signs and infeasible caps honestly."""
import importlib.util
from pathlib import Path
import unittest

import numpy as np

MODULE=Path(__file__).resolve().parents[1]/'roi'/'calibrate_roi_confidence.py'
spec=importlib.util.spec_from_file_location('calibrate_roi_confidence',MODULE)
cal=importlib.util.module_from_spec(spec);spec.loader.exec_module(cal)


N=11  # ce340_roi_cls_v2: 10 sign classes + background (id 10)
BG=N-1


def row(cid, confidence, other=BG, n=N):
    values=np.zeros(n,np.float32)
    values[cid]=confidence;values[other]=1-confidence
    return values


class ConfidenceTests(unittest.TestCase):
    def test_exact_threshold_accepts_and_low_confidence_rejects(self):
        probs=np.stack([row(8,.6),row(8,.59)])
        self.assertEqual(cal.reject_predictions(probs,.6).tolist(),[8,BG])
        with self.assertRaises(ValueError):cal.reject_predictions(probs,float('nan'))

    def test_selection_can_reduce_background_errors_without_missing_signs(self):
        probs=np.stack([row(7,.9),row(8,.85),row(7,.55),row(BG,.9,other=7)])
        selected,_,feasible=cal.select_threshold([7,8,BG,BG],probs)
        self.assertTrue(feasible)
        self.assertEqual(selected['macro_f1'],1.)
        self.assertEqual(selected['background_false_alarm_rate'],0.)
        self.assertEqual(selected['signs_missed_as_background_rate'],0.)

    def test_infeasible_caps_are_not_reported_as_achieved(self):
        probs=np.stack([row(7,.65),row(7,.99)])
        selected,_,feasible=cal.select_threshold([7,BG],probs)
        self.assertFalse(feasible)
        self.assertFalse(selected['meets_constraints'])

    def test_metrics_include_both_rejection_tradeoffs(self):
        result=cal.metrics([7,7,BG,BG],[7,BG,7,BG],N)
        self.assertEqual(result['top1_accuracy'],.5)
        self.assertEqual(result['macro_f1'],.5)
        self.assertEqual(result['background_false_alarm_rate'],.5)
        self.assertEqual(result['signs_missed_as_background_rate'],.5)

    def test_class_thresholds_index_predicted_class(self):
        thresholds=np.full(N-1,.6);thresholds[7]=.8
        probs=np.stack([row(7,.7),row(8,.7)])
        self.assertEqual(cal.reject_predictions(probs,thresholds).tolist(),[BG,8])

    def test_class_policy_can_reject_one_class_without_rejecting_other_signs(self):
        probs=np.stack([row(7,.7),row(8,.9),row(9,.95),row(9,.8)])
        thresholds,summary,feasible=cal.select_class_thresholds([7,8,9,BG],probs)
        self.assertTrue(feasible)
        self.assertEqual(summary['macro_f1'],1.)
        self.assertEqual(cal.reject_predictions(probs,thresholds).tolist(),[7,8,9,BG])

    def test_old_13_class_layout_still_works(self):
        probs=np.stack([row(8,.6,other=12,n=13),row(8,.59,other=12,n=13)])
        self.assertEqual(cal.reject_predictions(probs,.6).tolist(),[8,12])
        self.assertEqual(cal.metrics([8,12],[8,12],13)['macro_f1'],1.)

    def test_metrics_reject_ids_outside_the_class_count(self):
        with self.assertRaises(ValueError):cal.metrics([7,12],[7,12],N)


if __name__=='__main__':unittest.main()
