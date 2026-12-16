"""Load public YOLO model tensors using PyTorch's restricted weights unpickler.

Only installed Torch, NumPy and Ultralytics types are permitted. The arbitrary
classes/functions referenced by an unknown pickle are never automatically allowed.
"""
import importlib
import numpy as np
import torch


def load_public_yolo(path):
    from ultralytics import YOLO
    allowed=[]
    for name in torch.serialization.get_unsafe_globals_in_checkpoint(str(path)):
        if name=='numpy._core.multiarray.scalar':
            allowed.append((np.core.multiarray.scalar,name)); continue
        if not name.startswith(('ultralytics.nn.','ultralytics.utils.','torch.nn.')) and name!='numpy.dtype':
            raise ValueError('Unsupported checkpoint global: '+name)
        module,attr=name.rsplit('.',1)
        allowed.append(getattr(importlib.import_module(module),attr))
    allowed.extend([type(np.dtype('float64')),type(np.dtype('float32'))])
    with torch.serialization.safe_globals(allowed):
        checkpoint=torch.load(path,map_location='cpu',weights_only=True)
    network=checkpoint.get('ema') or checkpoint['model']
    network=network.float().eval()
    if hasattr(network,'criterion'): network.criterion=None
    # Instantiate only the known installed architecture, not a YAML expression
    # obtained from the downloaded checkpoint, then attach the restricted model.
    model=YOLO('yolov8n.yaml',task='detect')
    model.model=network
    model.overrides=dict(task='detect',mode='predict',imgsz=640)
    return model
