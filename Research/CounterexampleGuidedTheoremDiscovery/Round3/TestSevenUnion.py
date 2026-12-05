from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from VerifySevenUnion import compose


class CoverageTests(unittest.TestCase):
    def setUp(self):
        self.key = [7, 24]
        self.old = {'key': self.key, 'pivot': 31280679788951,
                    'domain': [2, 4, 6, 8], 'complete': [2], 'remaining': [4, 6, 8]}

    def record(self, value, key=None):
        return {'key': key or self.key, 'first': value, 'new_complete': [value]}

    def test_partial_proof_remains_open(self):
        p = compose(self.key, self.old, [self.record(4)], [self.record(8)])
        self.assertEqual(p['remaining'], [6])
        self.assertFalse(p['canonical_key_proved'])

    def test_full_disjoint_union_closes_key_but_does_not_register_shard(self):
        p = compose(self.key, self.old, [self.record(4)], [self.record(8), self.record(6)])
        self.assertTrue(p['canonical_key_proved'])
        self.assertEqual(p['shards_claimed'], 0)

    def test_invalid_cover_is_rejected(self):
        for candidate in (self.record(2), self.record(10), self.record(4), self.record(6, [7, 4])):
            with self.assertRaises(ValueError):
                compose(self.key, self.old, [self.record(4)], [candidate])
        with self.assertRaises(ValueError):
            compose(self.key, dict(self.old, remaining=[4]), [], [])


if __name__ == '__main__':
    unittest.main()
