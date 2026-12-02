"""Scope and pinned residual controls."""
import json,runpy,sys,tempfile,unittest
from pathlib import Path
H=Path(__file__).resolve().parent
V=runpy.run_path(str(H/'Check.py'))


class Tests(unittest.TestCase):
    def test_exact_residual(self):
        r=V['verify'](H/'Third66.json')
        self.assertEqual(r,json.loads((H/'Receipt.json').read_bytes()))
        self.assertEqual(r['new_complete'],[])
        self.assertEqual(r['packet']['remaining'],[1,2,4,6])
        self.assertEqual(r['under_third_exponent_1']['open'],[12])
        self.assertEqual(set(r['under_third_exponent_1']['leaves']),{'2','4','6','10'})

    def test_bad_exponent_and_inherited_overlap(self):
        obj=json.loads((H/'Third66.json').read_bytes()); obj['cases']['27']=obj['cases'].pop('5')
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'mutation.json';p.write_text(json.dumps(obj),encoding='ascii')
            with self.assertRaisesRegex(ValueError,'unexpected third exponent'):
                V['verify'](p)
            obj['second']=4;p.write_text(json.dumps(obj),encoding='ascii')
            with self.assertRaisesRegex(ValueError,'outside open Novel child'):
                V['verify'](p)


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    unittest.main()
