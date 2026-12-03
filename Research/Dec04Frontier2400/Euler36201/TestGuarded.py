"""Negative controls for the independent exact q457 closure."""
import sys
from pathlib import Path
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import GuardedJoint457 as G


class TestGuarded(unittest.TestCase):
    def setUp(self):
        self.bound, self.state = G._seed(G.seed(102, 201, 457))

    def test_weak_root_and_relaxed_representative_are_open(self):
        self.assertEqual(G.check(self.state, self.bound, 7, 6)['result'], 'OPEN_WEIGHT')
        report = G.check(self.state, self.bound, 2, 1)
        self.assertEqual((report['result'], report['orders'], report['crt_pairs']),
                         ('OPEN_RELAXED_CRT_WITNESS', [1, 3], 7))
        self.assertGreater(report['base'], 2**64)

    def test_missing_interior_branch_cannot_pass(self):
        original = G._split

        def drop_eight(state, arithmetic, q, bound):
            return [r for r in original(state, arithmetic, q, bound) if dict(r.exact)[q] != 8]

        with patch.object(G, '_split', drop_eight), self.assertRaises(AssertionError):
            G.split_report()

    def test_unchecked_anchor_cannot_transfer(self):
        with patch.object(G, 'check', return_value={'result': 'OPEN_ENUMERATION_LIMIT', 'crt_pairs': 2_000_001}):
            with self.assertRaises(AssertionError):
                G.split_report()


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions required')
    unittest.main()
