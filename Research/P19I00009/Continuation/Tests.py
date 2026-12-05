"""Test exact set-difference guards in the continuation verifier."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Verify import json_shape,subtract


class CoverageControls(unittest.TestCase):
    def test_positive_difference(self):
        self.assertEqual(subtract({(18,1),(2,6),(12,70)},[(12,70)]),{(18,1),(2,6)})

    def test_json_replay_compares_canonical_shape(self):
        self.assertEqual(json_shape({'seconds':[(12,70)],'partial':{6:([2,4],)}}),
                         {'seconds':[[12,70]],'partial':{'6':[[2,4]]}})

    def test_repeated_or_wrong_level_claim(self):
        base={(18,1),(12,70)}
        for bad in [[(18,1),(18,1)],[(18,1,40)],[(12,72)],[(19,30)]]:
            with self.assertRaises(AssertionError):
                subtract(base,bad)


if __name__=='__main__':
    unittest.main()
