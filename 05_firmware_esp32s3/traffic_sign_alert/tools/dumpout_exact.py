"""So TỪNG GIÁ TRỊ đầu ra int8 của bo (dòng DUMPOUT) với TFLite trên máy tính, cùng tensor đầu vào (DUMPIN).

  python tools/dumpout_exact.py --header ../../04_tinyml_optimization/traffic_sign_model_int8.h <thư mục log> ...
Mỗi thư mục: các file *.log chứa cặp DUMPIN/DUMPOUT của firmware env esp32s3_qvga_dumpin.
"""
import argparse
import base64
from pathlib import Path

import numpy as np

from dumpin_compare import LABELS, tflite_from_header


def pairs(log: Path):
    lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
    for i, line in enumerate(lines):
        if not line.startswith("DUMPIN,"):
            continue
        p = line.split(",", 7)
        h, w, c = int(p[2]), int(p[3]), int(p[4])
        try:
            raw = base64.b64decode(p[7].strip())
        except ValueError:
            continue
        if len(raw) != h * w * c:
            continue
        out = next((x for x in lines[i + 1:i + 6] if x.startswith(f"DUMPOUT,{p[1]},")), None)
        if out is None:
            continue
        board = np.array([int(v) for v in out.split(",")[4:]], np.int8)
        yield np.frombuffer(raw, np.int8).reshape(1, h, w, c), board


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--header", type=Path, required=True)
    ap.add_argument("dirs", type=Path, nargs="+")
    a = ap.parse_args()
    import tensorflow as tf

    it = tf.lite.Interpreter(model_content=tflite_from_header(a.header),
                             experimental_op_resolver_type=tf.lite.experimental.OpResolverType.BUILTIN_REF)
    it.allocate_tensors()
    i_in, i_out = it.get_input_details()[0]["index"], it.get_output_details()[0]["index"]
    for d in a.dirs:
        n = exact = same_top = 0
        max_diff = 0
        for log in sorted(d.glob("*.log")):
            for q, board in pairs(log):
                it.set_tensor(i_in, q)
                it.invoke()
                ref = it.get_tensor(i_out)[0].astype(np.int8)
                diff = int(np.abs(ref.astype(int) - board.astype(int)).max())
                n += 1
                exact += diff == 0
                same_top += int(np.argmax(ref)) == int(np.argmax(board))
                max_diff = max(max_diff, diff)
                if diff:
                    print(f"  {log.name}: bo {LABELS[int(np.argmax(board))]} / máy {LABELS[int(np.argmax(ref))]}, "
                          f"lệch tối đa {diff} bước lượng tử")
        print(f"{d.name}: {n} khung, khớp từng giá trị {exact}/{n}, cùng top-1 {same_top}/{n}, lệch tối đa {max_diff}")


if __name__ == "__main__":
    main()
