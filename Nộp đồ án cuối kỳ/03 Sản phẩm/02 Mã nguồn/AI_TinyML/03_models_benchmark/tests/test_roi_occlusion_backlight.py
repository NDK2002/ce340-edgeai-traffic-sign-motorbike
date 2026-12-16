"""Augment che khuất / ngược sáng của train_roi_classifier.py (thêm 12/12 sau bench trên bo).

Chạy: python -m pytest 03_models_benchmark/tests/test_roi_occlusion_backlight.py (cần TensorFlow).
"""
import importlib.util
import tempfile
import unittest
from pathlib import Path

import numpy as np

try:
    import tensorflow as tf
except ImportError:  # pragma: no cover
    tf = None

MODULE = Path(__file__).resolve().parents[1] / "roi" / "train_roi_classifier.py"


@unittest.skipIf(tf is None, "TensorFlow not installed")
class OcclusionBacklightTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("train_roi_classifier", MODULE)
        cls.m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.m)

    def test_occlude_covers_a_flat_rectangle(self):
        tf.random.set_seed(1)
        img = tf.fill([64, 64, 3], 10.0)
        out = self.m.occlude(img, 64).numpy()
        changed = np.any(out != 10.0, axis=-1)
        frac = changed.mean()
        self.assertGreater(frac, 0.0)
        self.assertLessEqual(frac, 0.31)
        ys, xs = np.nonzero(changed)
        box = changed[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        self.assertTrue(box.all(), "vùng che phải là một hình chữ nhật liền")

    def test_backlight_darkens_and_adds_glare(self):
        tf.random.set_seed(2)
        img = tf.fill([64, 64, 3], 200.0)
        out = self.m.backlight(img, 64).numpy()
        self.assertEqual(out.shape, (64, 64, 3))
        self.assertLess(out.min(), 200.0 * 0.6 + 1e-3)  # phía tối nhất bị kéo xuống
        self.assertGreater(out.max() - out.min(), 1.0)  # có gradient chói

    def test_dataset_applies_only_to_train_and_stays_in_range(self):
        from PIL import Image

        self.m.NUM_CLASSES = 2
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            rows = []
            for split in ("train", "val"):
                for i in range(4):
                    f = f"{split}/{i}.jpg"
                    (d / split).mkdir(exist_ok=True)
                    Image.fromarray(np.full((40, 40, 3), 128, np.uint8)).save(d / f)
                    rows.append({"file": f, "split": split, "class_id": str(i % 2)})
            kw = dict(dataset_dir=d, image_size=32, batch_size=4, class_weights=[1.0, 1.0], seed=0)
            val = next(iter(self.m.build_dataset(rows, split="val", occlusion_probability=1.0,
                                                 backlight_probability=1.0, **kw)))[0].numpy()
            self.assertTrue(np.allclose(val, 128 / 127.5 - 1.0, atol=1e-5), "val không được augment")
            tr = next(iter(self.m.build_dataset(rows, split="train", occlusion_probability=1.0,
                                                backlight_probability=1.0, **kw)))[0].numpy()
            self.assertEqual(tr.shape, (4, 32, 32, 3))
            self.assertGreaterEqual(tr.min(), -1.0)
            self.assertLessEqual(tr.max(), 1.0)
            self.assertGreater(np.abs(tr - val).max(), 0.05)


if __name__ == "__main__":
    unittest.main()
