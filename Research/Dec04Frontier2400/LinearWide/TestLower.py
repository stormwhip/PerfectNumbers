"""Negative controls for strict endpoints and exact order refusal."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from LowerShort import FLOOR,LIMIT,P,Q,S,check
from LowerBands import candidates
from Projected546 import domains,union
import json


class Controls(unittest.TestCase):
    def test_undercut_order_floor_is_rejected(self):
        with self.assertRaisesRegex(ValueError,'outside checked order'):
            check((1,1),Q)

    def test_strict_cap_does_not_include_next_multiplier(self):
        here=Path(__file__).resolve().parent
        rows=json.loads((here/'LowerShort550.json').read_bytes())['rows']
        for row in rows:
            i,j=row['ij'];m=P**i*S**j;k=row['kmax']
            self.assertLessEqual(FLOOR,2*m-1)
            self.assertTrue(1<=k<=LIMIT)
            self.assertLess(2*m*k-1,Q)
            self.assertGreaterEqual(2*m*(k+1)-1,Q)

    def test_lower_bands_are_actual_disjoint_coordinate_sets(self):
        previous=set()
        for low,high in ((8004,25000),(25001,80000),(80001,250000)):
            row=set(candidates(low,high))
            self.assertTrue(row.isdisjoint(previous))
            previous.update(row)
        self.assertEqual(len(previous),60)

    def test_stronger_cap_does_not_double_count_a_prior_window(self):
        m,curr,old=domains()
        self.assertTrue({ij for ij in m if 10**546<=2*m[ij]-1<Q}<=old)
        s=union((8003,))
        self.assertEqual((len(curr),s['new'],s['remaining']),(22819,105,22658))

    def test_overlarge_scan_is_not_a_complete_window(self):
        here=Path(__file__).resolve().parent
        row=json.loads((here/'LowerShort550.json').read_bytes())['rows'][0]
        i,j=row['ij'];m=P**i*S**j
        with self.assertRaisesRegex(ValueError,'outside checked order'):
            check((i,j),(LIMIT+1)*2*m)


if __name__=='__main__':
    unittest.main()
