"""Explore temperature/threshold calibration on validation logits only.

Scores are tested without altering deployed weights or firmware. Test is a reused
benchmark, not a fresh holdout. Any INT8 model requires separate calibration.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

from calibrate_roi_confidence import metrics, reject_predictions, select_threshold


def softmax(logits, temperature):
    if not np.isfinite(temperature) or temperature<=0:raise ValueError('Positive temperature required')
    scaled=np.asarray(logits,dtype=np.float64)/temperature
    scores=np.exp(scaled-scaled.max(axis=1,keepdims=True))
    return (scores/scores.sum(axis=1,keepdims=True)).astype(np.float32)


def collect_logits(model, dataset, split):
    import tensorflow as tf
    dense=model.get_layer('probabilities')
    features=tf.keras.Model(model.input,dense.input)
    with (dataset/'manifest.csv').open(newline='',encoding='utf-8-sig') as f:
        rows=[r for r in csv.DictReader(f) if r['split']==split]
    paths=[str(dataset/r['file']) for r in rows]
    def load(path):
        return tf.image.resize(tf.io.decode_jpeg(tf.io.read_file(path),channels=3),[128,128],antialias=True)/127.5-1.
    logits=[]
    for x in tf.data.Dataset.from_tensor_slices(paths).map(load,num_parallel_calls=2).batch(32).prefetch(1):
        logits.append((tf.linalg.matmul(features(x,training=False),dense.kernel)+dense.bias).numpy())
    return np.array([int(r['class_id']) for r in rows]),np.concatenate(logits)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--model',type=Path,required=True)
    p.add_argument('--dataset',type=Path,default=Path('ce340_roi_cls_v2'))
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    if args.output.exists():raise FileExistsError(args.output)
    import tensorflow as tf
    tf.config.threading.set_intra_op_parallelism_threads(2)
    tf.config.threading.set_inter_op_parallelism_threads(2)
    model=tf.keras.models.load_model(args.model,compile=False)
    y,logits=collect_logits(model,args.dataset,'val')
    trials=[]
    for temp in (.75,1.,1.25,1.5,2.,3.):
        selected,_,feasible=select_threshold(y,softmax(logits,temp),.05,.15)
        trials.append(dict(temperature=temp,feasible=feasible,**selected))
    feasible=[r for r in trials if r['feasible']]
    if feasible:
        chosen=max(feasible,key=lambda r:(r['macro_f1'],r['top1_accuracy'],-abs(r['temperature']-1)))
    else:
        chosen=min(trials,key=lambda r:(r['background_false_alarm_rate'],-r['macro_f1']))
    # Freeze both parameters before reading test logits.
    test_y,test_logits=collect_logits(model,args.dataset,'test')
    result=dict(source_model=str(args.model),source_sha256=hashlib.sha256(args.model.read_bytes()).hexdigest(),
                selected_temperature=chosen['temperature'],selected_threshold=chosen['threshold'],
                feasible_on_validation=bool(feasible),validation=chosen,
                test=metrics(test_y,reject_predictions(softmax(test_logits,chosen['temperature']),chosen['threshold']),test_logits.shape[1]),
                reference_test_06=metrics(test_y,reject_predictions(softmax(test_logits,1.),.6),test_logits.shape[1]),
                activated=False,note='Validation-only parameter selection; reused test benchmark. Not folded into weights, not applied to firmware, no INT8/board validation.')
    args.output.mkdir(parents=True)
    (args.output/'temperature_analysis.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    with (args.output/'temperature_trials.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(trials[0]));writer.writeheader();writer.writerows(trials)
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
