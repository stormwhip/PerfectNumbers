import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from JoinSeven import coverage, gaps, low_receipts, merge


STRICT = {'floor': 2400}


def split(pivot, domain, cases, tail=20):
    return dict(pivot=pivot, domain=domain, cases=cases, tail=tail)


class JoinTest(unittest.TestCase):
    def test_exact_nested_gap_and_completion(self):
        a = split(11, [2, 4], {'2': STRICT, '4': split(13, [2, 6], {'2': STRICT})})
        b = split(11, [2, 4], {'4': split(13, [2, 6], {'6': STRICT})})
        self.assertEqual(list(gaps(merge([a]))), [((11, 4), (13, 6))])
        self.assertEqual(list(gaps(merge([a, b]))), [])

    def test_incompatible_domains_not_merged(self):
        a = split(11, [2, 4], {'2': STRICT})
        for b in (split(13, [2, 4], {'4': STRICT}), split(11, [2, 6], {'6': STRICT}),
                  split(11, [2, 4], {'4': STRICT}, tail=22)):
            with self.assertRaises(ValueError):
                merge([a, b])

    def test_low_replay_partition(self):
        self.assertEqual(coverage(list(low_receipts({
            '2': dict(pivot=11, bare_tail=5, old=[2, 4], closed=[2], open=[4]),
            '4': dict(pivot=13, bare_tail=4, old=[2], closed=[2], open=[]),
        }))), {2: {'open_paths': [((11, 4),)], 'whole_first': False},
               4: {'open_paths': [], 'whole_first': True}})
        with self.assertRaises(ValueError):
            list(low_receipts({'2': dict(pivot=11, bare_tail=5, old=[2, 4], closed=[2], open=[2]), '4': {}}))

    def test_different_firsts_do_not_fill_each_other(self):
        a = dict(key=[7, 24], first=8, sha256='a', proof=split(11, [2, 4], {'2': STRICT}))
        b = dict(key=[7, 24], first=22, sha256='b', proof=split(11, [2, 4], {'4': STRICT}))
        self.assertEqual(coverage([a, b]), {8: {'open_paths': [((11, 4),)], 'whole_first': False},
                                           22: {'open_paths': [((11, 2),)], 'whole_first': False}})
        with self.assertRaises(ValueError):
            coverage([a, a])


if __name__ == '__main__':
    unittest.main()
