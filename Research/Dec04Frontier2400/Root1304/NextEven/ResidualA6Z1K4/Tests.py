"""Pinned scope and tampered-witness checks."""
import json,runpy,sys,tempfile,unittest
from pathlib import Path
H=Path(__file__).resolve().parent
V=runpy.run_path(str(H/'Check.py'))


class Tests(unittest.TestCase):
    def test_pinned_scope(self):
        r=V['verify'](H/'Forest.json')
        self.assertEqual(r,V['load'](H/'Receipt.json')[0])
        self.assertEqual(r['newly_closed_exact_exponents'],[4]);self.assertEqual(r['remaining_under_A6_Z1'],[6])
        self.assertEqual(r['remaining_under_A6_Z2'],[1,2]); self.assertEqual(r['new_complete'],[])

    def test_weak_forest_is_not_proof(self):
        r=json.loads((H/'Forest.json').read_bytes());r['leaf']['owners']=[];r['ecpp']={}
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'mutant.json';p.write_text(json.dumps(r),encoding='ascii')
            with self.assertRaisesRegex(ValueError,'not strictly over bound'):
                V['verify'](p)


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    unittest.main()
