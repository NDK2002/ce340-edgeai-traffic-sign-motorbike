#!/usr/bin/env python3
"""tflite INT8 -> header firmware, dùng đúng export_model_to_c_header của quantize_real_model.py."""
import hashlib
import importlib.util
import sys
from pathlib import Path

import tensorflow as tf

repo, tfl_path, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
spec = importlib.util.spec_from_file_location("q", repo / "04_tinyml_optimization" / "quantize_real_model.py")
q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(q)
b = tfl_path.read_bytes()
it = tf.lite.Interpreter(model_content=b)
it.allocate_tensors()
qp = {"inputs": [], "outputs": []}
for key, det in (("inputs", it.get_input_details()), ("outputs", it.get_output_details())):
    for d in det:
        s, z = d["quantization"]
        qp[key].append({"name": d["name"], "shape": [int(x) for x in d["shape"]], "scale": float(s), "zero_point": int(z)})
q.export_model_to_c_header(b, out, qp)
print("tflite", hashlib.sha256(b).hexdigest(), len(b))
print("header", hashlib.sha256(out.read_bytes()).hexdigest())
print(qp)
