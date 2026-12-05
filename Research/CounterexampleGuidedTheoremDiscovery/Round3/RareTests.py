"""Proof-facing regression tests for exact-scope and strict-size enforcement."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from RareReplay import HERE, replay


class RareTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((HERE / 'RareCertificate.json').read_bytes())

    def checked(self):
        # Fast negative tests repeat the independent exact-domain checks and f150
        # inherited subtree, but skip the separate 122-cell archival CLI replay.
        with tempfile.TemporaryDirectory() as root:
            p = Path(root) / 'RareTest.json'
            p.write_text(json.dumps(self.data), encoding='ascii')
            return replay(p, cold=False)

    def test_historical_overlap_rejected(self):
        self.data['direct']['136'] = self.data['direct']['40']
        with self.assertRaisesRegex(ValueError, 'case scope'):
            self.checked()

    def test_false_pivot_rejected(self):
        self.data['splits']['150.52']['pivot'] = 3
        with self.assertRaisesRegex(ValueError, 'pivot not certified forced'):
            self.checked()

    def test_impossible_child_rejected(self):
        c = self.data['splits']['150.52']['cases']
        c['0'] = c['4']
        with self.assertRaisesRegex(ValueError, 'out of domain child'):
            self.checked()

    def test_nonstrict_forest_rejected(self):
        self.data['direct']['22'] = {'roots': [], 'owners': [], 'head': 64}
        with self.assertRaisesRegex(ValueError, 'non-strict'):
            self.checked()


if __name__ == '__main__':
    unittest.main()
