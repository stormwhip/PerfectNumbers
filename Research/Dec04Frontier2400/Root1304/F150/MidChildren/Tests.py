"""Cold controls for the added direct f150 witness."""
import json,runpy,sys,tempfile,unittest
from pathlib import Path
H=Path(__file__).resolve().parent
V=runpy.run_path(str(H/'Check.py'))


class Tests(unittest.TestCase):
    def mutate(self,f):
        d=json.loads((H/'Packet.json').read_bytes());f(d)
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'mutant.json';p.write_text(json.dumps(d),encoding='ascii')
            return V['verify'](p)

    def test_pinned_scope(self):
        r=V['verify'](H/'Packet.json');self.assertEqual(r,V['load'](H/'Receipt.json')[0]);self.assertEqual(r['new_exact'],[24]);self.assertEqual(r['complete_exact_count'],14)
        self.assertEqual(r['new_complete'],[])

    def test_omission_preserves_residual(self):
        r=self.mutate(lambda d:d.update(cases={},ecpp={}))
        self.assertIn(24,r['remaining']);self.assertEqual(r['complete_exact_count'],13)

    def test_weak_witness_fails(self):
        with self.assertRaisesRegex(ValueError,'non-strict or inconsistent'):
            self.mutate(lambda d:d['cases']['24'].update(owners=[]))

if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    unittest.main()
