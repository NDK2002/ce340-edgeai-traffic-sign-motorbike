"""Confidence gating must report missed signs and infeasible caps honestly."""
import importlib.util
from pathlib import Path
import unittest

import numpy as np

MODULE=Path(__file__).resolve().parents[1]/'calibrate_roi_confidence.py'
spec=importlib.util.spec_from_file_location('calibrate_roi_confidence',MODULE)
cal=importlib.util.module_from_spec(spec);spec.loader.exec_module(cal)


def row(cid, confidence, other=12):
    values=np.zeros(13,np.float32)
    values[cid]=confidence;values[other]=1-confidence
    return values


class ConfidenceTests(unittest.TestCase):
    def test_exact_threshold_accepts_and_low_confidence_rejects(self):
        probs=np.stack([row(8,.6),row(8,.59)])
        self.assertEqual(cal.reject_predictions(probs,.6).tolist(),[8,12])
        with self.assertRaises(ValueError):cal.reject_predictions(probs,float('nan'))

    def test_selection_can_reduce_background_errors_without_missing_signs(self):
        probs=np.stack([row(7,.9),row(8,.85),row(7,.55),row(12,.9,other=7)])
        selected,_,feasible=cal.select_threshold([7,8,12,12],probs)
        self.assertTrue(feasible)
        self.assertEqual(selected['macro_f1'],1.)
        self.assertEqual(selected['background_false_alarm_rate'],0.)
        self.assertEqual(selected['signs_missed_as_background_rate'],0.)

    def test_infeasible_caps_are_not_reported_as_achieved(self):
        probs=np.stack([row(7,.65),row(7,.99)])
        selected,_,feasible=cal.select_threshold([7,12],probs)
        self.assertFalse(feasible)
        self.assertFalse(selected['meets_constraints'])

    def test_metrics_include_both_rejection_tradeoffs(self):
        result=cal.metrics([7,7,12,12],[7,12,7,12])
        self.assertEqual(result['top1_accuracy'],.5)
        self.assertEqual(result['macro_f1'],.5)
        self.assertEqual(result['background_false_alarm_rate'],.5)
        self.assertEqual(result['signs_missed_as_background_rate'],.5)

    def test_class_thresholds_index_predicted_class(self):
        thresholds=np.full(12,.6);thresholds[7]=.8
        probs=np.stack([row(7,.7),row(8,.7)])
        self.assertEqual(cal.reject_predictions(probs,thresholds).tolist(),[12,8])

    def test_class_policy_can_reject_one_class_without_rejecting_other_signs(self):
        probs=np.stack([row(7,.7),row(8,.9),row(11,.95),row(11,.8)])
        thresholds,summary,feasible=cal.select_class_thresholds([7,8,11,12],probs)
        self.assertTrue(feasible)
        self.assertEqual(summary['macro_f1'],1.)
        self.assertEqual(cal.reject_predictions(probs,thresholds).tolist(),[7,8,11,12])


if __name__=='__main__':unittest.main()
