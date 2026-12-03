"""Pinned three-cell discharge, omission, and a bad emitter anchor."""
import runpy,sys,unittest
from pathlib import Path
H=Path(__file__).resolve().parent
V=runpy.run_path(str(H/'Replay.py'))

class Tests(unittest.TestCase):
    def test_pinned(self):
        d=V['replay']();self.assertEqual(d,V['read'](H/'Receipt.json')[0]);self.assertEqual(len(d['remaining']),398)
        self.assertEqual(d['closed'],[1320,1370,1470]);self.assertFalse(d['whole_first_closed'])

    def test_omission(self):
        d=V['replay']({k:v for k,v in V['ROWS'].items() if k!=1470});self.assertIn(1470,d['remaining']);self.assertEqual(len(d['remaining']),399)

    def test_wrong_edge_exponent(self):
        with self.assertRaisesRegex(ValueError,'invalid conditional owner edge'):
            V['replay']({1470:((26479,52957,2),)})

if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    unittest.main()
