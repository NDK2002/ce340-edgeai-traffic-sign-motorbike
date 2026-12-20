"""Thử nhanh knowledge distillation: teacher s11 (MobileNetV2 a0.5, 128) dạy student MobileNetV2 a0.35 ở input nhỏ.

python kd_train.py --size 64 --kd 0.7 --out run_kd64      (kd=0: student tự học, không distill)
Ảnh tăng cường ở 128 (cùng pipeline train_roi_classifier.py), teacher nhìn bản 128, student nhìn bản thu nhỏ.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import tensorflow as tf

REPO = Path("/Users/duyvu/Downloads/CE340.G12.LT.TTNT - Trí tuệ nhân tạo cho hệ thống nhúng/ce340-edgeai-traffic-sign-motorbike")
sys.path.insert(0, str(REPO / "03_models_benchmark/roi"))
import train_roi_classifier as trc  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--size", type=int, default=64)
ap.add_argument("--alpha", type=float, default=0.35)
ap.add_argument("--kd", type=float, default=0.7, help="trọng số loss distill (0 = không distill)")
ap.add_argument("--temp", type=float, default=4.0)
ap.add_argument("--epochs", type=int, default=25)
ap.add_argument("--teacher", default=str(Path.home() / "ce340-data/runs/s11/best.keras"))
ap.add_argument("--out", required=True)
a = ap.parse_args()
out = Path.home() / "ce340-data/kd" / a.out
out.mkdir(parents=True, exist_ok=True)
tf.keras.utils.set_random_seed(42)

ds_dir = Path.home() / "ce340-data/roi_ctx_v3"
rows, names = trc.load_manifest(ds_dir)
cw = trc.make_class_weights(rows, 0.25)
train = trc.build_dataset(rows, ds_dir, "train", 128, 32, cw, 42, True, 0.0, 0.3, 0.2, 0.3, 0.0)
val = trc.build_dataset(rows, ds_dir, "val", 128, 64, cw, 42)
test = trc.build_dataset(rows, ds_dir, "test", 128, 64, cw, 42)


def small(x):
    return tf.image.resize(x, [a.size, a.size], antialias=True)


teacher = tf.keras.models.load_model(a.teacher, compile=False)
teacher.trainable = False
backbone = tf.keras.applications.MobileNetV2(input_shape=(a.size, a.size, 3), alpha=a.alpha, include_top=False,
                                             weights="imagenet")
inp = tf.keras.Input((a.size, a.size, 3))
h = tf.keras.layers.GlobalAveragePooling2D()(backbone(inp))
h = tf.keras.layers.Dropout(0.25)(h)
logits = tf.keras.layers.Dense(trc.NUM_CLASSES)(h)
student = tf.keras.Model(inp, logits)
opt = tf.keras.optimizers.Adam(1e-3)
ce = tf.keras.losses.SparseCategoricalCrossentropy(from_logits=True, reduction="none")


@tf.function
def step(x, y, w):
    t_prob = teacher(x, training=False)
    t_logit = tf.math.log(tf.clip_by_value(t_prob, 1e-7, 1.0))
    with tf.GradientTape() as tape:
        s = student(small(x), training=True)
        hard = tf.reduce_mean(ce(y, s) * w)
        pt = tf.nn.softmax(t_logit / a.temp)
        soft = tf.reduce_mean(tf.reduce_sum(pt * (tf.math.log(pt + 1e-8) - tf.nn.log_softmax(s / a.temp)), -1)) * a.temp ** 2
        loss = (1 - a.kd) * hard + a.kd * soft
    g = tape.gradient(loss, student.trainable_variables)
    opt.apply_gradients(zip(g, student.trainable_variables))
    return loss


def macro_f1(ds):
    yt, yp = [], []
    for x, y, _ in ds:
        yt.append(y.numpy())
        yp.append(np.argmax(student(small(x), training=False).numpy(), 1))
    yt, yp = np.concatenate(yt), np.concatenate(yp)
    f1 = []
    for c in range(trc.NUM_CLASSES):
        tp = np.sum((yp == c) & (yt == c))
        fp = np.sum((yp == c) & (yt != c))
        fn = np.sum((yp != c) & (yt == c))
        f1.append(0 if tp == 0 else 2 * tp / (2 * tp + fp + fn))
    return float(np.mean(f1)), float(np.mean(yt == yp))


best, hist = -1, []
for ep in range(a.epochs):
    if ep == a.epochs // 3:
        opt.learning_rate.assign(3e-4)
    if ep == 2 * a.epochs // 3:
        opt.learning_rate.assign(1e-4)
    losses = [float(step(x, y, w)) for x, y, w in train]
    vf1, vacc = macro_f1(val)
    hist.append({"epoch": ep, "loss": float(np.mean(losses)), "val_f1": vf1, "val_acc": vacc})
    print(json.dumps(hist[-1]), flush=True)
    if vf1 > best:
        best = vf1
        student.save(out / "best.keras")
student = tf.keras.models.load_model(out / "best.keras", compile=False)
tf1, tacc = macro_f1(test)
vf1, vacc = macro_f1(val)
res = {"size": a.size, "alpha": a.alpha, "kd": a.kd, "val_f1": vf1, "val_acc": vacc, "test_f1": tf1, "test_acc": tacc}
(out / "result.json").write_text(json.dumps({"result": res, "history": hist}, indent=1))
print("RESULT", json.dumps(res))
