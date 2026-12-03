"""Positive replay, cross-key transfer, and fail-closed rule mutations."""
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import runpy
import unittest


HERE = Path(__file__).resolve().parent
R = runpy.run_path(str(HERE / 'Replay.py'))
S = R['frozen'](R['SINGLE'])
D = R['frozen'](R['DOUBLE'])


class ReplayTests(unittest.TestCase):
    def test_frozen_receipt_and_no_coverage_credit(self):
        expected = json.loads((HERE / 'Receipt.json').read_bytes())
        actual = json.loads(json.dumps(R['report']()))
        self.assertEqual(expected, actual)
        self.assertEqual(actual['library']['unique_rules'], 264)
        self.assertEqual(actual['midday']['strong_control_hit_cells'], 6)
        self.assertEqual(actual['claude']['strong_control_hit_cells'], 0)
        for field in ('complete_fibers_claimed', 'complete_keys_claimed', 'shards_claimed'):
            self.assertEqual(actual[field], 0)

    def test_missing_tail_and_wrong_parity_fail(self):
        d = deepcopy(S[0])
        d['rows'].pop(5)
        with self.assertRaisesRegex(ValueError, 'coverage'):
            R['replay_single'](d)
        d = deepcopy(S[0])
        d['rows'][-1][2] = False
        with self.assertRaisesRegex(ValueError, 'coverage'):
            R['replay_single'](d)

    def test_tail_cannot_use_output_of_its_first_exponent(self):
        d = deepcopy(S[0])
        # 29 divides sigma(5^13), but not sigma(7^2); v5=13 is a tail representative.
        self.assertEqual(R['sigma'](5, 13) % 29, 0)
        self.assertNotEqual(R['sigma'](7, 2) % 29, 0)
        d['rows'][-1][-1].append(29)
        with self.assertRaisesRegex(ValueError, 'does not divide'):
            R['replay_single'](d)

    def test_invalid_double_witnesses_fail(self):
        row = next(d for d in D if d[:4] == [11, 5, 3, 11])
        for witness, error in [([5, 5], 'repeated'), ([25], 'external odd prime'),
                               ([3], 'external odd prime'), ([19], 'does not divide')]:
            with self.subTest(witness=witness), self.assertRaisesRegex(ValueError, error):
                R['replay_double'](row[:4] + [witness])
        with self.assertRaisesRegex(ValueError, 'invalid double-class atoms'):
            R['replay_double']([11, 4, 3, 11, [5, 23]])

    def test_euler_discount_cannot_be_omitted(self):
        row = [11, 5, 3, 11, [5]]
        abundance = R['ratio'](11, 4) * R['ratio'](3, 10)
        forced = {5: 1}
        self.assertGreater(R['lower_bound'](abundance, forced, False), 2)
        self.assertLess(R['lower_bound'](abundance, forced, True), 2)
        with self.assertRaisesRegex(ValueError, 'not strict'):
            R['replay_double'](row)

    def test_at_most_one_euler_discount(self):
        r = R['ratio']
        self.assertEqual(R['lower_bound'](Fraction(1), {5: 1, 13: 1}),
                         min(r(5, 1) * r(13, 2), r(5, 2) * r(13, 1)))
        self.assertGreater(R['lower_bound'](Fraction(1), {5: 1, 13: 1}), r(5, 1) * r(13, 1))

    def test_overlapping_outputs_add_valuations(self):
        row = [13, 3, 7, 9, [3, 19, 37]]
        a, b = R['sigma'](13, 2), R['sigma'](7, 8)
        forced = R['certified_factors'](row[-1], a * b, (13, 7))
        self.assertGreater(forced[3], max(R['valuation'](a, 3), R['valuation'](b, 3)))
        self.assertGreater(R['replay_double'](row)[1], 0)

    def test_same_rule_transfers_across_keys_but_not_to_siblings(self):
        rule = R['replay_single'](next(d for d in S if (d['p'], d['h'], d['q']) == (31, 5, 3)))[0]
        for key in ((19, 14), (19, 44)):
            for e in range(4, 81, 10):
                rows = key, (31, e)
                _, support = R['context'](rows)
                self.assertIn(3, support)
                self.assertTrue(rule.matches(dict(rows), support))
                self.assertFalse(rule.matches(dict(rows), support - {3}))
                self.assertFalse(rule.matches({**dict(rows), 31: e + 2}, support))
                self.assertFalse(rule.matches(dict((key,)), support))
                # Adding compatible exact context preserves previously matched atoms.
                self.assertTrue(rule.matches({**dict(rows), 101: 2}, support | {101}))

    def test_duplicate_exact_prime_and_two_euler_rows_fail(self):
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            R['context'](((19, 14), (19, 2)))
        with self.assertRaisesRegex(ValueError, 'Euler'):
            R['context'](((19, 14), (5, 1), (13, 1)))


if __name__ == '__main__':
    unittest.main()
