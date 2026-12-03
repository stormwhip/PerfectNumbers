"""Test complete union, omission, and a weakened numerical witness."""
import json,runpy,sys,tempfile,unittest
from pathlib import Path
H=Path(__file__).resolve().parent
V=runpy.run_path(str(H/'Check.py'))


class Tests(unittest.TestCase):
    def mutate(self,f):
        d=json.loads((H/'Packet.json').read_bytes());f(d)
        labels={x for a in d['cases'].values() for x in a['roots']+[p for p,_ in a['owners']]}
        d['ecpp']={q:p for q,p in d['ecpp'].items() if int(q) in labels}
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'mutant.json';p.write_text(json.dumps(d),encoding='ascii')
            return V['verify'](p)

    def test_full_exact_union(self):
        r=V['verify'](H/'Packet.json');self.assertEqual(r,V['load'](H/'Receipt.json')[0]);self.assertEqual(r['new_complete'],[166])
        self.assertFalse(r['key_closed']);self.assertEqual(r['shards_claimed'],0)

    def test_omission_leaves_first_fiber_open(self):
        r=self.mutate(lambda d:d['cases'].pop('L2'))
        self.assertEqual(r['remaining'],['L2']);self.assertEqual(r['new_complete'],[])

    def test_weakened_forest(self):
        with self.assertRaisesRegex(ValueError,'not strictly over bound'):
            self.mutate(lambda d:d['cases']['K6'].update(owners=[]))


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    unittest.main()
