"""Check the pinned partial, exact membership, and forced-witness controls."""
import json,runpy,sys,tempfile,unittest
from pathlib import Path
H=Path(__file__).resolve().parent
V=runpy.run_path(str(H/'Check.py'))


class Tests(unittest.TestCase):
    def test_partial(self):
        r=V['verify'](H/'Split2551.json')
        self.assertEqual(r,json.loads((H/'Receipt.json').read_bytes()))
        self.assertEqual(r['remaining'],[2]);self.assertFalse(r['complete_e6'])
        self.assertEqual(len(r['leaves']),18);self.assertEqual(r['new_complete'],[])

    def test_nonforced_witness_and_wrong_domain(self):
        d=json.loads((H/'Split2551.json').read_bytes())
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'mutated.json'
            d['cases']['14']['abundance'].append(7);p.write_text(json.dumps(d),encoding='ascii')
            with self.assertRaisesRegex(ValueError,'not distinct forced'):
                V['verify'](p)
            d['cases']['8']=d['cases'].pop('14');p.write_text(json.dumps(d),encoding='ascii')
            with self.assertRaisesRegex(ValueError,'unexpected exact exponent'):
                V['verify'](p)


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    unittest.main()
