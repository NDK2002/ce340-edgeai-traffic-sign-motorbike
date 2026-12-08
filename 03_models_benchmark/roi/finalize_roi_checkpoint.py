"""Recover evaluation/export from a saved ROI checkpoint without retraining.

Use a new output directory. The original checkpoint, failed export directory,
and training data remain available for auditing.
"""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

import numpy as np
import tensorflow as tf

from train_roi_classifier import (build_dataset, calculate_metrics, collect_predictions,
                                 export_fixed_batch_saved_model, load_manifest, make_class_weights,
                                 write_csv, write_report)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--checkpoint',type=Path,required=True)
    p.add_argument('--dataset',type=Path,required=True)
    p.add_argument('--history',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--reference',type=Path,required=True)
    p.add_argument('--config-from',type=Path,required=True)
    p.add_argument('--selection-confidence',type=float,default=.6)
    args=p.parse_args()
    if args.output.exists():raise FileExistsError(args.output)
    tf.config.threading.set_intra_op_parallelism_threads(2)
    tf.config.threading.set_inter_op_parallelism_threads(2)
    rows,names=load_manifest(args.dataset.resolve())
    config=json.loads(args.config_from.read_text(encoding='utf-8'))
    model=tf.keras.models.load_model(args.checkpoint,compile=False)
    reference=tf.keras.models.load_model(args.reference,compile=False)
    same=len(model.get_weights())==len(reference.get_weights()) and all(np.array_equal(a,b) for a,b in zip(model.get_weights(),reference.get_weights()))
    config.update(dataset=str(args.dataset.resolve()),warm_start=str(args.reference),fine_tune_lr=5e-6,
                  fine_tune_layers=90,selection_confidence=args.selection_confidence,
                  selection_metric=f'Maximum validation Macro-F1 after confidence {args.selection_confidence}',
                  recovery=dict(checkpoint=str(args.checkpoint),history=str(args.history),
                                weights_identical_to_reference=same,
                                reason='Training completed; SavedModel export failed after source changed during execution. Re-exported from preserved checkpoint.'))
    counts={split:Counter(int(r['class_id']) for r in rows if r['split']==split) for split in ('train','val','test')}
    config['dataset_counts']={split:{name:counts[split][cid] for cid,name in enumerate(names)} for split in counts}
    weights=make_class_weights(rows,.25)
    args.output.mkdir(parents=True)
    config['metrics']={};config['fixed_confidence_metrics']={};per_class={}
    for split in ('val','test'):
        data=build_dataset(rows,args.dataset.resolve(),split,128,32,weights,42)
        y,pred=collect_predictions(model,data)
        m,matrix,per=calculate_metrics(y,pred,names)
        config['metrics'][split]=m;per_class[split]=per
        y,gate=collect_predictions(model,data,args.selection_confidence)
        config['fixed_confidence_metrics'][split]=calculate_metrics(y,gate,names)[0]
        write_csv(args.output/f'per_class_metrics_{split}.csv',per,list(per[0]))
        with (args.output/f'confusion_matrix_{split}.csv').open('w',newline='',encoding='utf-8-sig') as f:
            writer=csv.writer(f);writer.writerow(['true/pred',*names]);writer.writerows([[name,*row] for name,row in zip(names,matrix)])
    with args.history.open(newline='',encoding='utf-8-sig') as f:
        history=[dict(row,epoch=int(row['epoch'])+1,stage='fine_tune') for row in csv.DictReader(f)]
    write_csv(args.output/'training_history.csv',history,list(history[0]))
    inputs=tf.keras.Input(batch_shape=(1,128,128,3),name='images')
    handoff=tf.keras.Model(inputs,model(inputs,training=False))
    handoff.save(args.output/'mobilenetv2_roi_cls.keras')
    model.save(args.output/'best.keras')
    export_fixed_batch_saved_model(handoff,args.output/'saved_model',128)
    (args.output/'roi_classifier_metrics.json').write_text(json.dumps(config,indent=2,ensure_ascii=False),encoding='utf-8')
    write_report(args.output/'roi_classifier_report.md',config,config['dataset_counts'],config['metrics'],per_class)
    print(json.dumps(dict(weights_identical_to_reference=same,fixed_confidence_metrics=config['fixed_confidence_metrics']),indent=2))


if __name__=='__main__':main()
