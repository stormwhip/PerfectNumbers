"""Scope, numerical bound, and omitted exact descendant controls."""
import json,runpy,sys,tempfile,unittest
from pathlib import Path
H=Path(__file__).resolve().parent
V=runpy.run_path(str(H/'Check.py'))


class Tests(unittest.TestCase):
    def mutate(self, f):
        d=json.loads((H/'Split.json').read_bytes()); f(d)
        def all_roots():
            return {p for x in d['cases'].values() for p in x['roots']+[q for q,_ in x['owners']]}
        d['ecpp']={k:v for k,v in d['ecpp'].items() if int(k) in all_roots()}
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'mutant.json';p.write_text(json.dumps(d),encoding='ascii')
            return V['verify'](p)

    def test_pinned_composition(self):
        r=V['verify'](H/'Split.json')
        self.assertEqual(r,json.loads((H/'Receipt.json').read_bytes()))
        self.assertEqual(r['new_complete'],[168]);self.assertEqual(r['remaining'],[])
        self.assertEqual(len(r['inherited_direct']),12);self.assertEqual(r['inherited_stock_verified'],[10,12])
        self.assertEqual(r['prepaid_powers'],1);self.assertEqual(r['bare_tail'],37)

    def test_omitting_exact_child_cannot_close(self):
        r=self.mutate(lambda d:d['cases'].pop('2'))
        self.assertEqual(r['remaining'],[2]);self.assertEqual(r['new_complete'],[])

    def test_tampered_numerical_witness(self):
        with self.assertRaisesRegex(ValueError,'strictly above bound'):
            self.mutate(lambda d:d['cases']['2'].update(roots=[]))


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    unittest.main()
