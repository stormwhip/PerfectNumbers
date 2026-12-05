"""Tests against the checked-in real research sources (no certificate execution)."""

import json
from pathlib import Path
import unittest

if __package__:
    from .Frontier import extract, H42, LEDGER, OBLIGATIONS, ORIGINAL, X2
else:
    from Frontier import extract, H42, LEDGER, OBLIGATIONS, ORIGINAL, X2


REPO = Path(__file__).resolve().parents[3]


class FrontierTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = extract(REPO)
        cls.p19 = [r for r in cls.rows if r['key'] == [19, 30]]

    def test_normalization_order_and_provenance(self):
        self.assertEqual(self.rows, extract(REPO))
        self.assertEqual(len(self.rows), len({r['id'] for r in self.rows}))
        self.assertEqual(self.rows[0]['key'], [19, 30])
        self.assertEqual(self.rows[0]['scope'], 'key')
        for row in self.rows:
            self.assertEqual(row['key'], [int(p) for p in row['key']])
            self.assertIn(row['status'], ('OPEN', 'CLOSED'))
            for column in ('path', 'source'):
                self.assertFalse(Path(row[column]).is_absolute())
                self.assertTrue((REPO / row[column]).is_file(), (row['id'], column))
        json.dumps(self.rows)

    def test_formal_ledger_incidence_and_closure(self):
        official = json.loads((REPO / LEDGER).read_bytes())
        rows = [r for r in self.rows if r['scope'] == 'key']
        open_rows = [r for r in rows if r['status'] == 'OPEN']
        incidence = {','.join(map(str, r['key'])): r['arithmetic']['shards'] for r in open_rows}
        self.assertEqual(incidence, official['KeyToShards'])
        self.assertEqual(len(open_rows), 37)
        self.assertEqual(len({s for v in incidence.values() for s in v}), 30)
        self.assertEqual(sum(map(len, incidence.values())), 40)
        self.assertEqual([r['key'] for r in rows if r['status'] == 'CLOSED'], [[19, 18]])
        self.assertEqual(self.p19[0]['status'], 'OPEN')
        self.assertEqual(open_rows[0]['arithmetic']['ledger_totals'], dict(total_shards=3072, closed_shards=3042))

    def test_latest_p19_cell_and_original_triple_complements(self):
        checkpoint = json.loads((REPO / ORIGINAL).read_bytes())
        live_cells = {tuple(r['coordinates']) for r in self.p19 if r['status'] == 'OPEN' and r['scope'] == 'second_cell'}
        live_triples = {tuple(r['coordinates'][2:]) for r in self.p19 if r['status'] == 'OPEN' and r['scope'] == 'original_triple'}
        self.assertEqual(live_cells, {(int(f), h) for f, hs in checkpoint['remaining_cells'].items() for h in hs})
        self.assertEqual(live_cells, {(2, 6), (18, 1), (18, 2), (18, 4), *((12, h) for h in (2, 4, 6, 8, 10, 30, 40, 42))})
        self.assertEqual(live_triples, {(2, 719850697, 2), (2, 719850697, 4), (22, 47, 2)})
        self.assertEqual({tuple(r['coordinates']) for r in self.p19 if r['status'] == 'CLOSED' and r['scope'] == 'second_cell'},
                         {(12, h) for h in (14, 16, 18, 26, 28, 66)})
        self.assertNotIn((18, 6), live_cells)
        obligations = [r for r in self.p19 if r['scope'] == 'obligation']
        self.assertEqual({tuple(r['coordinates'][:2]) for r in obligations}, live_cells)
        self.assertEqual({tuple(r['coordinates'][2:5]) for r in obligations if r['coordinates'][:2] == [2, 6]}, live_triples)

    def test_p19_overlay_does_not_revive_closed_ancestors_or_siblings(self):
        receipts = {r['id']: r for r in self.p19 if r['scope'] == 'axis_value'}
        self.assertTrue(receipts)
        coords = {tuple(r['coordinates']): r for r in self.p19 if r['scope'] == 'obligation'}
        x2 = (2, 6, 2, 719850697, 2, 9163816273)
        self.assertEqual({s[6] for s in coords if s[:6] == x2}, {1, 2, 4, 6, 8, 16, 22})
        self.assertEqual({s[8] for s in coords if s[:7] == (*x2, 1) and s[7] == 111753857},
                         {2, 4, 6, 8, 10, 14, 22})
        self.assertNotIn((*x2, 1), coords)
        self.assertEqual(coords[(*x2, 1, 111753857, 10)]['source'], X2 + 'EulerLowReceipt.json')
        h42 = (12, 42, 2879327920921, 2, 58777774029199, 2, 11514856938241, 2, 12462616249229936551)
        self.assertEqual(coords[(*h42, 6)]['source'], H42)
        self.assertNotIn((12, 42, 2879327920921, 2), coords)
        self.assertEqual(coords[(18, 1, 3, 18, 5, 6)]['evidence_status'], 'pending_unified_replay')
        for row in receipts.values():
            bad = tuple(row['coordinates'])
            self.assertFalse(any(coord[:len(bad)] == bad for coord in coords), bad)

    def test_exact_arithmetic_and_scoped_bans(self):
        archived = json.loads((REPO / OBLIGATIONS).read_bytes())['rows']
        old = {tuple(r['scope']): r for r in archived}
        checks = 0
        for row in self.p19:
            coord = tuple(row['coordinates'])
            if row['scope'] != 'obligation':
                continue
            ar = row['arithmetic']
            self.assertGreater(int(ar['unpaid_multiplier_cap']), 0)
            self.assertTrue(all(isinstance(p, int) and gap > 0 for p, gap in ar['required_returns']))
            self.assertEqual(10**2400 // (int(ar['fixed_mass']) * int(ar['forced_odd_divisor'])),
                             int(ar['unpaid_multiplier_cap']))
            if coord in old:
                previous = old[coord]
                self.assertEqual(ar['unpaid_multiplier_cap'], previous['unpaid_multiplier_cap'])
                self.assertEqual(ar['required_returns'], [[int(p), v] for p, v in previous['required_returns']])
                checks += 1
            if coord[:2] == (2, 6):
                self.assertIn(5, ar['banned_primes'])
            if coord[:5] == (2, 6, 2, 719850697, 2):
                self.assertIn(7, ar['banned_primes'])
                self.assertIn([9163816273, coord[6]], ar['fixed_rows'])
        self.assertGreater(checks, 600)
        self.assertEqual(self.p19[0]['arithmetic'].get('banned_primes'), None)

    def test_scoped_rule_measures_do_not_promote_closure(self):
        triple, = [r for r in self.p19 if r['coordinates'] == [2, 6, 2, 719850697, 2]]
        self.assertEqual(triple['status'], 'OPEN')
        audits = triple['arithmetic']['rule_audits']
        self.assertEqual([(r['excluded'], r['tested']) for r in audits], [(33, 40), (2, 9)])
        census = triple['arithmetic']['rule_census']
        self.assertEqual([(sum(r['terminal_counts'].values()), r['open_terminals']) for r in census],
                         [(136, 0), (28, 0), (106, 10)])
        self.assertTrue(all('OPEN' not in r['terminal_counts'] for r in census))

    def test_cross_key_overlays(self):
        euler, = [r for r in self.rows if r['scope'] == 'euler_projection']
        ar = euler['arithmetic']
        self.assertEqual(euler['key'], [31, 268])
        self.assertEqual((ar['positive_coordinates'], ar['axis_origin_coordinates']), (19370, 230))
        self.assertEqual((int(ar['q_lower_exclusive']), int(ar['q_upper_exclusive'])), (10**149, 10**518))
        ordered, = [r for r in self.rows if r['scope'] == 'ordered_child']
        ar = ordered['arithmetic']
        self.assertEqual(ordered['key'], [3, 12])
        self.assertEqual(ar['remaining_exponents'], [18, 30, 42])
        self.assertEqual((ar['tested_exponents'], ar['excluded_exponents']), (352, 349))
        self.assertEqual(ar['required_returns'], [[3, 12], [398581, 107]])
        self.assertEqual(ar['euler_fixed'], 797161)
        samples = [r for r in self.rows if r['scope'] == 'first_fiber']
        self.assertEqual([r['coordinates'] for r in samples], [[4], [126], [130]])
        self.assertTrue(all(r['key'] == [13, 6] and r['evidence_status'] == 'frozen_open_sample' for r in samples))


if __name__ == '__main__':
    unittest.main()
