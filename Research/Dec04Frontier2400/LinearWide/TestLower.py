"""Negative controls for strict endpoints and exact order refusal."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from LowerShort import FLOOR,LIMIT,P,Q,S,check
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

    def test_overlarge_scan_is_not_a_complete_window(self):
        here=Path(__file__).resolve().parent
        row=json.loads((here/'LowerShort550.json').read_bytes())['rows'][0]
        i,j=row['ij'];m=P**i*S**j
        with self.assertRaisesRegex(ValueError,'outside checked order'):
            check((i,j),(LIMIT+1)*2*m)


if __name__=='__main__':
    unittest.main()
