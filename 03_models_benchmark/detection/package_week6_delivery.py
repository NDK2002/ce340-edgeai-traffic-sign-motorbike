"""Package completed local results without putting binary artifacts in Git."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import shutil
import sys
import zipfile

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'03_models_benchmark/runs/week6'
DELIVERY=BASE/'delivery'

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''): h.update(block)
    return h.hexdigest()

def archive(entries,path,prefix=''):
    if path.exists(): raise FileExistsError(path)
    sums=[]
    with zipfile.ZipFile(path,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as zf:
        for file,name in entries:
            zf.write(file,prefix+name)
            sums.append(f'{digest(file)}  {name}')
        zf.writestr(prefix+'SHA256SUMS.txt','\n'.join(sums)+'\n')
    with zipfile.ZipFile(path) as zf:
        if zf.testzip(): raise RuntimeError('ZIP integrity failure')
    print('ZIP',path,path.stat().st_size,flush=True)

def files(folder,prefix):
    return [(path,prefix+path.relative_to(folder).as_posix()) for path in sorted(folder.rglob('*')) if path.is_file()]

def _weather_files(folder: Path) -> list[Path]:
    if not folder.is_dir():
        raise FileNotFoundError(f'Weather dataset directory not found: {folder}')
    paths = sorted(path for path in folder.rglob('*') if path.is_file())
    if not paths:
        raise ValueError(f'Weather dataset directory contains no files: {folder}')
    return paths

def main():
    global DELIVERY
    parser=argparse.ArgumentParser(description='Package the Week 6 model handoff and evidence.')
    parser.add_argument('--output-dir',type=Path,default=DELIVERY,
                        help='Empty/new output directory; defaults to ignored runs/week6/delivery.')
    args=parser.parse_args()
    DELIVERY=args.output_dir.expanduser().resolve()
    if not BASE.is_dir(): raise FileNotFoundError(f'Week 6 outputs not found: {BASE}')
    if DELIVERY.exists() and any(DELIVERY.iterdir()):
        raise FileExistsError(f'Delivery directory must be empty: {DELIVERY}')
    status=json.loads((BASE/'week6_status.json').read_text(encoding='utf-8'))
    DELIVERY.mkdir(parents=True,exist_ok=True)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    with (BASE/'comparison/benchmark_comparison_report.csv').open(encoding='utf-8-sig') as stream:
        rows=list(csv.DictReader(stream))
    conditions=['clean','rain','motion_blur','occlusion','night']
    fig,ax=plt.subplots(figsize=(10,5))
    for variant,color,shift in [('fp32','#2578b8',-.19),('int8','#f19a38',.19)]:
        scores=[100*float(next(r for r in rows if r['scenario']==c and r['variant']==variant)['map50']) for c in conditions]
        bars=ax.bar([i+shift for i in range(5)],scores,.38,label=variant.upper(),color=color)
        ax.bar_label(bars,fmt='%.2f',fontsize=8)
    ax.set_xticks(range(5),conditions)
    ax.set(ylabel='mAP@0.5 (%)',title='SSD 0.35: held-out test, synthetic weather, FP32 versus INT8')
    ax.legend(); ax.grid(axis='y',alpha=.2); ax.set_axisbelow(True)
    fig.tight_layout(); fig.savefig(BASE/'comparison/map50_clean_weather.png',dpi=180); plt.close(fig)
    summary=DELIVERY/'week6_handoff_summary.txt'
    comparison=next(r for r in rows if r['scenario']=='clean' and r['variant']=='int8')
    clean_fp32=next(r for r in rows if r['scenario']=='clean' and r['variant']=='fp32')
    ft_test=json.loads((BASE/'test-baselines/dataset-v2-yolov5u-nano-320ft/benchmark_metrics.json').read_text(encoding='utf-8'))
    lines=['CE340 - Pham Thanh Trung / ptrungdev - Week 6 real-model handoff',
           'Dataset v2: 2307 train / 659 val / 329 test images; exact-pixel cross-split duplicate check passed.',
           'Baselines: YOLOv8n and YOLOv5u nano trained 50 epochs at 160x160 on RTX 3050; SSD alpha=0.35 trained 30 epochs at 160x160 on TensorFlow CPU.',
           'Follow-up: YOLOv5u nano fine-tuned at 320x320 from its 160x160 checkpoint; see training/yolov5u-nano-320ft in this ZIP.',
           'Seed 42; YOLO horizontal/vertical flips disabled.',
           '', 'VALIDATION (same 101-point AP metric engine, classes with ground truth):']
    for model in status['models']:
        lines.append(f"{model['model']}: P={model['precision']:.4f}, R={model['recall']:.4f}, F1={model['f1']:.4f}, mAP50={model['map50']:.4f}, mAP50:95={model['map50_95']:.4f}, conf={model['confidence']:.4f}")
    lines.extend(['',f"YOLOv5u nano 320x320 held-out test (confidence fixed from validation at {ft_test['confidence']:.3f}): P={ft_test['precision']:.4f}, R={ft_test['recall']:.4f}, F1={ft_test['f1']:.4f}, mAP50={ft_test['map50']:.4f}, mAP50:95={ft_test['map50_95']:.4f}.",
                  f"SSD clean test: FP32 mAP50={100*float(clean_fp32['map50']):.4f}%, INT8 mAP50={100*float(comparison['map50']):.4f}%; loss={float(comparison['map50_drop_int8_pp']):.4f} percentage points.",
                  'ZIP includes batch-one Keras/SavedModel + ONNX, checkpoints, INT8 .tflite/.h/.json, calibration subset and metrics.',
                  '', 'LIMITATIONS / GROUP DECISIONS:',
                  'The 75% validation mAP target is NOT met in the current runs.',
                  'Class 5 has no training samples; classes 5 and 10 have no validation/test ground truth. Do not claim all-12-class coverage.',
                  'P.111 mapping is unchanged from merged Dataset v2 and still requires the group decision.',
                  'Weather is synthetic from clean test only; no claim about real outdoor rain/night.',
                  'Host timing is not ESP32 FPS. INT8 operators and static batch passed host checks; Tensor Arena, kernels and soak test need the real board.',
                  'Training/benchmark resize full images; firmware center ROI is a different input distribution and needs board/ROI validation.',
                  'The firmware currently decodes SSD/classifier; YOLO exports are baseline/handoff artifacts, not proven board-ready models.',
                  '', 'Drive upload: not performed by this local packaging script.',
                  'Suggested team update (add the Drive URL after upload):',
                  'Đã train Dataset v2, fine-tune YOLOv5u nano 320x320 đủ 50 epoch, xuất ONNX batch=1; validation mAP50=0.4906, held-out test mAP50=0.3490 tại confidence đã chốt từ validation.',
                  'Mục tiêu validation mAP50 0.75 chưa đạt. SSD FP32/INT8 đã được đối chứng trên clean test và 4 weather set mô phỏng; lớp 5/10 thiếu dữ liệu đánh giá.',
                  'Nhờ Sơn kiểm tra model INT8 trên TFLM và Duy đo FPS/RAM/dòng điện, soak test trên bo thật. Firmware hiện chưa có YOLO decoder.'])
    summary.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    source=[ROOT/'requirements.txt',ROOT/'.gitignore',ROOT/'01_dataset/classes.yaml',
            ROOT/'02_augmentation/augment_weather.py',ROOT/'04_tinyml_optimization/quantize_real_model.py']
    source+=[ROOT/'03_models_benchmark/__init__.py']
    source+=list((ROOT/'03_models_benchmark/detection').glob('*.py'))
    source+=list((ROOT/'03_models_benchmark/roi').glob('*.py'))
    source+=list((ROOT/'03_models_benchmark/tests').glob('*.py'))
    source+=[ROOT/'03_models_benchmark/README.md',ROOT/'03_models_benchmark/week6_detection/week6_real_training.ipynb']
    if (ROOT/'04_tinyml_optimization/README.md').is_file(): source.append(ROOT/'04_tinyml_optimization/README.md')
    archive([(p,p.relative_to(ROOT).as_posix()) for p in source],DELIVERY/'week6_training_code.zip')
    entries=[]
    for name,label in [('handoff-yolov8n-real-batch1','yolov8n'),('handoff-yolov5u-nano-real-batch1','yolov5u-nano'),('handoff-ssd035-real-batch1','ssd035')]:
        folder=BASE/name
        if folder.is_dir(): entries+=files(folder,f'models/{label}/')
    extra_handoff=BASE/'handoff-yolov5u-nano-320ft-real-batch1'
    if extra_handoff.is_dir(): entries+=files(extra_handoff,'models/yolov5u-nano-320ft/')
    entries+=files(BASE/'real-int8','int8/')
    entries+=files(BASE/'calibration','calibration/')
    entries+=files(BASE/'validation','validation/')
    entries+=files(BASE/'comparison','comparison/')
    entries+=files(BASE/'test-baselines','test-baselines/')
    training_runs=[('yolov8n','dataset-v2-yolov8n-160'),('yolov5u-nano','dataset-v2-yolov5u-nano-160'),
                   ('ssd035','dataset-v2-mobilenetv2-ssd035-160'),('yolov5u-nano-320ft','dataset-v2-yolov5u-nano-320ft')]
    for name,folder in training_runs:
        for filename in ('args.yaml','results.csv','ce340_run_config.json','training_log.json','train_log.csv'):
            source_file=BASE/folder/filename
            if source_file.is_file(): entries.append((source_file,f'training/{name}/{filename}'))
    for p in [BASE/'benchmark_real_summary.csv',BASE/'week6_status.json',BASE/'dataset_audit.json',BASE/'weather_test_analysis.csv',summary,
              ROOT/'01_dataset/classes.yaml',DELIVERY/'week6_training_code.zip']:
        entries.append((p,p.name))
    report=ROOT/'06_reports_slides/week6_ai_real_report.md'
    if report.is_file(): entries.append((report,'week6_ai_real_report.md'))
    archive(entries,DELIVERY/'ce340_week6_real_handoff.zip','week6_real_outputs/')
    weather=ROOT/'01_dataset/processed/test_weather'
    # Existing YAMLs contain local absolute paths; provide relative roots in the portable archive.
    weather_zip=DELIVERY/'ce340_week6_test_weather.zip'
    weather_files = _weather_files(weather)
    if shutil.disk_usage(BASE).free < sum(path.stat().st_size for path in weather_files)*1.05:
        print('Weather ZIP deferred: not enough free disk; uncompressed weather remains available.',flush=True)
    else:
        import yaml
        with zipfile.ZipFile(weather_zip,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as zf:
            for path in weather_files:
                relative='test_weather/'+path.relative_to(weather).as_posix()
                if path.name=='data.yaml':
                    config=yaml.safe_load(path.read_text(encoding='utf-8'))
                    config['path']='.'
                    config.pop('source_data_yaml',None)
                    zf.writestr(relative,yaml.safe_dump(config,sort_keys=False))
                else: zf.write(path,relative)
        with zipfile.ZipFile(weather_zip) as zf:
            sums='\n'.join(f"{hashlib.sha256(zf.read(name)).hexdigest()}  {name}"
                           for name in zf.namelist())
        with zipfile.ZipFile(weather_zip,'a',zipfile.ZIP_DEFLATED,compresslevel=6) as zf:
            zf.writestr('test_weather/SHA256SUMS.txt',sums+'\n')
        with zipfile.ZipFile(weather_zip) as zf:
            assert zf.testzip() is None
        print('ZIP',weather_zip,weather_zip.stat().st_size,flush=True)
    (DELIVERY/'delivery_checksums.txt').write_text('\n'.join(f'{digest(p)}  {p.name}' for p in sorted(DELIVERY.glob('*.zip')))+'\n',encoding='utf-8')
    print('DELIVERY COMPLETE',flush=True)

if __name__=='__main__': main()
