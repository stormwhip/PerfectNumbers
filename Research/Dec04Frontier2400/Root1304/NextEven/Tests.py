"""Regression controls for a partial exact certificate."""
import json,runpy,sys,tempfile,unittest
from pathlib import Path
H=Path(__file__).resolve().parent
V=runpy.run_path(str(H/'Check.py'))


class Tests(unittest.TestCase):
    def mutate(self,f):
        d=json.loads((H/'Split166.json').read_bytes());f(d)
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'mutant.json';p.write_text(json.dumps(d),encoding='ascii')
            return V['verify'](p)

    def test_pinned_nested_residual(self):
        r=V['verify'](H/'Split166.json');self.assertEqual(r,V['load'](H/'Receipt.json')[0]);self.assertEqual(r['new_complete'],[])
        t=r['result'];self.assertEqual(t['open'],[6]);s=t['children']['6'];self.assertEqual(s['open'],[1,2])
        self.assertEqual(s['children']['1']['open'],[4,6]);self.assertEqual(s['children']['2']['open'],[1,2])

    def test_out_of_domain_child(self):
        with self.assertRaisesRegex(ValueError,'out-of-domain child'):
            self.mutate(lambda d:d['cases']['6']['cases'].update({'3':{}}))

    def test_removed_roots_do_not_prove_bound(self):
        with self.assertRaisesRegex(ValueError,'non-strict or inconsistent'):
            self.mutate(lambda d:d['cases']['8'].update(roots=[]))


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    unittest.main()
