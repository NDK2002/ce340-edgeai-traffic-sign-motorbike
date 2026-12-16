"""Check split preservation, negative examples and overwrite/leakage rejection."""
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

MODULE = Path(__file__).resolve().parents[1]/'roi'/'prepare_sign_proposal_dataset.py'
spec = importlib.util.spec_from_file_location('prepare_sign_proposal_dataset', MODULE)
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class ProposalDatasetTests(unittest.TestCase):
    def source(self, base):
        source = base/'source'
        for split in ('train','val','test'):
            images = source/'images'/split; labels = source/'labels'/split
            images.mkdir(parents=True); labels.mkdir(parents=True)
            # Byte content is enough here: the builder handles metadata, not decoding.
            (images/'sign.jpg').write_bytes(split.encode())
            (images/'negative.jpg').write_bytes((split+' negative').encode())
            (labels/'sign.txt').write_text('0 0.5 0.5 0.2 0.3\n11 0.2 0.2 0.1 0.1\n')
            (labels/'negative.txt').write_text('')
        return source

    def build(self, source, out):
        with patch.object(sys,'argv',['prepare', '--source',str(source),'--output',str(out)]):
            builder.main()

    def test_preserves_split_boxes_and_negative_images(self):
        with tempfile.TemporaryDirectory() as name:
            base=Path(name); source=self.source(base); out=base/'output'
            self.build(source,out)
            for split in ('train','val','test'):
                self.assertEqual((out/'labels'/split/'sign.txt').read_text(),
                                 '0 0.5 0.5 0.2 0.3\n0 0.2 0.2 0.1 0.1\n')
                self.assertEqual((out/'labels'/split/'negative.txt').read_text(),'')
                self.assertEqual((out/'images'/split/'sign.jpg').read_bytes(), split.encode())
            stats=json.loads((out/'preparation_summary.json').read_text())
            self.assertEqual(stats['splits']['test'],dict(images=2,boxes=2,negatives=1))
            with self.assertRaises(FileExistsError): self.build(source,out)

    def test_rejects_identical_image_across_splits_before_writing(self):
        with tempfile.TemporaryDirectory() as name:
            base=Path(name); source=self.source(base); out=base/'output'
            (source/'images/test/sign.jpg').write_bytes(b'train')
            with self.assertRaises(ValueError): self.build(source,out)
            self.assertFalse(out.exists())

    def test_missing_labels_are_not_silently_negative(self):
        with tempfile.TemporaryDirectory() as name:
            base=Path(name); source=self.source(base); out=base/'output'
            (source/'labels/val/sign.txt').unlink()
            with self.assertRaises(FileNotFoundError): self.build(source,out)
            self.assertFalse(out.exists())


if __name__=='__main__': unittest.main()
