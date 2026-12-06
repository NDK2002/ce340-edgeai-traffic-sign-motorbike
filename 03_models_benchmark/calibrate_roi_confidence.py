"""Select a reject-to-background threshold on validation, then evaluate test.

This is a single-crop decision policy, not an ESP32 alert-rate measurement. It
does not change the neural weights. INT8 needs its own validation calibration.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np


def reject_predictions(probabilities, threshold):
    thresholds=np.asarray(threshold,dtype=np.float32)
    if not np.isfinite(thresholds).all() or np.any(thresholds<0) or np.any(thresholds>1):
        raise ValueError('Threshold must be in [0,1]')
    if thresholds.ndim==0:thresholds=np.full(13,float(thresholds),np.float32)
    elif thresholds.shape==(12,):thresholds=np.r_[thresholds,np.float32(0)]
    elif thresholds.shape!=(13,):raise ValueError('Expected scalar or 12/13 class thresholds')
    probabilities=np.asarray(probabilities)
    if probabilities.ndim!=2 or probabilities.shape[1]!=13 or not np.isfinite(probabilities).all():
        raise ValueError('Expected finite [N,13] probabilities')
    predicted=np.argmax(probabilities,axis=1)
    confidence=probabilities.max(axis=1)
    return np.where(confidence>=thresholds[predicted],predicted,12)


def metrics(labels, predicted):
    labels=np.asarray(labels,dtype=np.int64);predicted=np.asarray(predicted,dtype=np.int64)
    if labels.shape!=predicted.shape or labels.ndim!=1 or len(labels)==0:
        raise ValueError('Expected nonempty, equally shaped label and prediction vectors')
    matrix=np.bincount(labels*13+predicted,minlength=169).reshape(13,13)
    support=matrix.sum(axis=1);counts=matrix.sum(axis=0)
    f1=np.divide(2*matrix.diagonal(),support+counts,out=np.zeros(13),where=(support+counts)>0)
    return dict(top1_accuracy=float(matrix.trace()/matrix.sum()),
                macro_f1=float(f1[support>0].mean()),
                background_false_alarm_rate=float(1-matrix[12,12]/support[12]) if support[12] else None,
                signs_missed_as_background_rate=float(matrix[:12,12].sum()/support[:12].sum()) if support[:12].sum() else None)


def select_threshold(labels, probabilities, background_cap=0.05, miss_cap=0.15):
    if not 0<=background_cap<=1 or not 0<=miss_cap<=1:
        raise ValueError('Caps must lie in [0,1]')
    confidence=np.asarray(probabilities,dtype=np.float32).max(axis=1)
    candidates=np.unique(np.concatenate(([0.,0.6,1.],np.nextafter(confidence,np.float32(np.inf)))))
    curve=[]
    for threshold in candidates[candidates<=1]:
        m=metrics(labels,reject_predictions(probabilities,float(threshold)))
        m.update(threshold=float(threshold))
        m['meets_constraints']=(m['background_false_alarm_rate'] is not None and
                                m['signs_missed_as_background_rate'] is not None and
                                m['background_false_alarm_rate']<=background_cap+1e-12 and
                                m['signs_missed_as_background_rate']<=miss_cap+1e-12)
        curve.append(m)
    feasible=[m for m in curve if m['meets_constraints']]
    # Prefer higher Macro-F1, then accuracy, then less rejection at an exact tie.
    if feasible:
        selected=max(feasible,key=lambda m:(m['macro_f1'],m['top1_accuracy'],-m['threshold']))
    else:
        # A hard background cap may be unattainable without rejecting too many signs.
        # Keep the miss budget and minimize background errors, explicitly reporting infeasibility.
        miss_safe=[m for m in curve if m['signs_missed_as_background_rate'] is not None and
                   m['signs_missed_as_background_rate']<=miss_cap+1e-12]
        selected=max(miss_safe or curve,key=lambda m:(-(m['background_false_alarm_rate'] or 0.),
                                                      m['macro_f1'],m['top1_accuracy'],-m['threshold']))
    return selected,curve,bool(feasible)


def select_class_thresholds(labels, probabilities, background_cap=.05, miss_cap=.15):
    """Bounded coordinate search, validation only, never below firmware's 0.6."""
    probabilities=np.asarray(probabilities,dtype=np.float32)
    predicted=probabilities.argmax(axis=1);confidence=probabilities.max(axis=1)
    thresholds=np.full(13,.6,np.float32);thresholds[12]=0
    candidates={cid:np.unique(np.r_[.6,np.nextafter(confidence[predicted==cid],np.float32(np.inf)),1.])
                for cid in range(12)}
    def rank(m,t):
        bg=m['background_false_alarm_rate'];miss=m['signs_missed_as_background_rate']
        if bg is None or miss is None or miss>miss_cap+1e-12:return (-1,0,0,0)
        if bg<=background_cap+1e-12:return (1,m['macro_f1'],m['top1_accuracy'],-float(t.sum()))
        return (0,-bg,m['macro_f1'],-float(t.sum()))
    current=metrics(labels,reject_predictions(probabilities,thresholds))
    for _ in range(6):
        best_t=thresholds.copy();best=current;best_rank=rank(current,thresholds)
        for cid in range(12):
            for value in candidates[cid]:
                if not .6<=value<=1:continue
                trial=thresholds.copy();trial[cid]=value
                m=metrics(labels,reject_predictions(probabilities,trial));r=rank(m,trial)
                if r>best_rank:best_t,best,best_rank=trial,m,r
        if np.array_equal(best_t,thresholds):break
        thresholds,current=best_t,best
    feasible=rank(current,thresholds)[0]==1
    return thresholds.tolist(),current,feasible


def collect(model, dataset, split):
    import tensorflow as tf
    with (dataset/'manifest.csv').open(newline='',encoding='utf-8-sig') as f:
        rows=[r for r in csv.DictReader(f) if r['split']==split]
    files=[str(dataset/r['file']) for r in rows]
    size=model.input_shape[1]
    data=tf.data.Dataset.from_tensor_slices(files)
    def load(path):
        image=tf.io.decode_jpeg(tf.io.read_file(path),channels=3)
        return tf.image.resize(image,[size,size],antialias=True)/127.5-1.
    batch=1 if model.input_shape[0]==1 else 32
    scores=[]
    for images in data.map(load,num_parallel_calls=2).batch(batch).prefetch(1):
        scores.append(model(images,training=False).numpy())
    return np.array([int(r['class_id']) for r in rows]),np.concatenate(scores),rows


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--model',type=Path,required=True)
    p.add_argument('--dataset',type=Path,default=Path('ce340_roi_cls_v1'))
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--background-cap',type=float,default=0.05)
    p.add_argument('--miss-cap',type=float,default=0.15)
    args=p.parse_args()
    if args.output.exists():raise FileExistsError(args.output)
    import tensorflow as tf
    tf.config.threading.set_intra_op_parallelism_threads(2)
    tf.config.threading.set_inter_op_parallelism_threads(2)
    model=tf.keras.models.load_model(args.model,compile=False)
    if model.output_shape[-1]!=13:raise ValueError('Requires a 13-class classifier with background ID 12')
    val_y,val_p,_=collect(model,args.dataset,'val')
    selected,curve,feasible=select_threshold(val_y,val_p,args.background_cap,args.miss_cap)
    threshold=selected['threshold']  # Freeze before loading any test scores.
    class_thresholds,class_val,class_feasible=select_class_thresholds(val_y,val_p,args.background_cap,args.miss_cap)
    test_y,test_p,_=collect(model,args.dataset,'test')
    result=dict(model=str(args.model),model_sha256=hashlib.sha256(args.model.read_bytes()).hexdigest(),
                threshold=threshold,constraints_feasible_on_validation=feasible,
                class_thresholds=class_thresholds[:12],class_constraints_feasible_on_validation=class_feasible,
                proposed_validation_background_cap=args.background_cap,
                proposed_validation_missed_sign_cap=args.miss_cap,
                selection='Maximum validation Macro-F1 within caps. If infeasible, minimize background errors within the missed-sign cap. Infeasibility remains explicit. Threshold frozen before test evaluation.',
                raw={},firmware_default_06={},selected_policy={},class_policy={},
                note='Single-crop metrics only; test is a reused benchmark. No temporal filtering, INT8 or board validation. Recalibrate after INT8.')
    for split,y,probs in (('val',val_y,val_p),('test',test_y,test_p)):
        result['raw'][split]=metrics(y,reject_predictions(probs,0.))
        result['firmware_default_06'][split]=metrics(y,reject_predictions(probs,0.6))
        result['selected_policy'][split]=metrics(y,reject_predictions(probs,threshold))
        result['class_policy'][split]=metrics(y,reject_predictions(probs,class_thresholds))
    args.output.mkdir(parents=True)
    (args.output/'confidence_policy.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    with (args.output/'validation_threshold_curve.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(curve[0]));writer.writeheader();writer.writerows(curve)
    np.savez_compressed(args.output/'probabilities.npz',val_labels=val_y,val_probabilities=val_p,
                        test_labels=test_y,test_probabilities=test_p)
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
