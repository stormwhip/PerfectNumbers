"""Exact-domain and pinned f136 cold replay controls."""
import json,runpy,sys,tempfile,unittest
from pathlib import Path
H=Path(__file__).resolve().parent
V=runpy.run_path(str(H/'Check.py'))

class Tests(unittest.TestCase):
    def change(self,f):
        d=json.loads((H/'Packet.json').read_bytes());f(d)
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'m.json';p.write_text(json.dumps(d),encoding='ascii');return V['verify'](p)

    def test_receipt(self):
        r=V['verify'](H/'Packet.json');self.assertEqual(r,V['load'](H/'Receipt.json')[0]);self.assertEqual(r['result']['domain'],[6,10,12,16,18,22]);self.assertEqual(r['result']['bare_tail'],46);self.assertEqual(r['result']['remaining'],[6,10,12]);self.assertEqual(r['new_complete'],[])

    def test_illegal_child(self):
        with self.assertRaisesRegex(ValueError,'out-of-domain'):
            self.change(lambda d:d['cases'].update({'2':{}}))

    def test_no_proof_without_witnesses(self):
        def erase(d):d.update(cases={},ecpp={str(d['pivot']):d['ecpp'][str(d['pivot'])]})
        r=self.change(erase);self.assertEqual(r['result']['remaining'],[6,10,12,16,18,22]);self.assertEqual(r['new_complete'],[])

if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    unittest.main()
