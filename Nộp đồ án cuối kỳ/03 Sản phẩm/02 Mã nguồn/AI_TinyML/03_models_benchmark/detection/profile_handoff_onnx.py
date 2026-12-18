"""Count convolution MACs from the exact exported, fixed-batch ONNX graph.

No latency extrapolation. One multiply-accumulate is one MAC; comparisons to
FLOPs require an explicitly stated convention. Non-convolution ops are listed
but excluded, so this is not an estimate of all runtime work.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path


def profile(path: Path) -> dict:
    import onnx
    from onnx import shape_inference

    model = onnx.load(str(path))
    onnx.checker.check_model(model)
    graph = shape_inference.infer_shapes(model, strict_mode=True).graph
    shapes = {}
    for value in [*graph.input, *graph.value_info, *graph.output]:
        dims = value.type.tensor_type.shape.dim
        if all(d.HasField('dim_value') and d.dim_value > 0 for d in dims):
            shapes[value.name] = [d.dim_value for d in dims]
    for tensor in graph.initializer:
        shapes[tensor.name] = list(tensor.dims)
    inputs = {v.name: shapes.get(v.name) for v in graph.input}
    if list(inputs.values()) != [[1, 3, 640, 640]]:
        raise ValueError(f'Expected fixed [1,3,640,640], got {inputs}')
    convs = []
    for node in graph.node:
        if node.op_type != 'Conv':
            continue
        output = shapes[node.output[0]]
        weight = shapes[node.input[1]]
        if len(output) != 4 or len(weight) != 4:
            raise ValueError('Expected 2-D convolution')
        n, cout, height, width = output
        wout, cin_per_group, kh, kw = weight
        assert cout == wout
        macs = n * cout * height * width * cin_per_group * kh * kw
        convs.append(dict(name=node.name, output_shape=output,
                          weight_shape=weight, macs=macs))
    counts = dict(sorted(Counter(n.op_type for n in graph.node).items()))
    if not convs or any(op in counts for op in ('MatMul', 'Gemm', 'ConvTranspose')):
        raise ValueError('Empty or additional weighted operators need review')
    total = sum(n['macs'] for n in convs)
    return dict(onnx_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                onnx_bytes=path.stat().st_size, input_shapes=inputs,
                convolution_macs=total, convolution_gmacs=total / 1e9,
                formula='N*Cout*Hout*Wout*(Cin/groups)*Kh*Kw; 1 MAC = 1 multiply-accumulate',
                included='Conv only, graph after ONNX export/fusion',
                excluded='bias, activation, resize, pooling, decoder, elementwise ops, NMS and data transfer',
                latency_measured=False, esp32_verified=False,
                onnx_version=onnx.__version__, op_counts=counts, convolutions=convs)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--onnx', required=True, type=Path)
    p.add_argument('--output', required=True, type=Path)
    args = p.parse_args()
    result = profile(args.onnx)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in result.items() if k != 'convolutions'}, indent=2))


if __name__ == '__main__':
    main()
