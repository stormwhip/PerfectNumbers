"""Pinned first-fiber completion and weakened-witness controls."""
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

    def test_pinned_first_fiber(self):
        r=V['verify'](H/'Packet.json');self.assertEqual(r,V['load'](H/'Receipt.json')[0]);self.assertEqual(r['new_complete'],[162]);self.assertEqual(r['untreated_quotient_digits'],208)

    def test_empty_split_cannot_close(self):
        r=self.mutate(lambda d:d.update(case={'pivot':V['R'],'cases':{}},ecpp={}))
        self.assertEqual(r['result']['remaining'],[4,6,12]);self.assertEqual(r['result']['prepaid'],1)
        self.assertEqual(r['result']['bare_tail'],28);self.assertEqual(r['new_complete'],[])

    def test_remove_owners_breaks_strict_bound(self):
        with self.assertRaisesRegex(ValueError,'does not strictly exceed cap'):
            self.mutate(lambda d:d['case'].update(owners=[]))

if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    unittest.main()
