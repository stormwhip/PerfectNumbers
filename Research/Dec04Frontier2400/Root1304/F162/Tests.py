"""Cold controls for an exact f162 split packet."""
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

    def test_pinned_receipt(self):
        r=V['verify'](H/'Packet.json');self.assertEqual(r,V['load'](H/'Receipt.json')[0]);self.assertEqual(r['result']['domain'],list(range(2,21,2)))
        self.assertEqual(r['result']['prepaid'],1);self.assertEqual(r['result']['bare_tail'],42)
        self.assertEqual(r['new_complete'],[] if r['result']['remaining'] else [162])

    def test_out_of_domain_exact_child(self):
        with self.assertRaisesRegex(ValueError,'out-of-domain'):
            self.mutate(lambda d:d['cases'].update({'22':{}}))

    def test_empty_packet_never_closes(self):
        def erase(d):
            d['cases'].clear();d['ecpp']={str(d['pivot']):d['ecpp'][str(d['pivot'])]}
        r=self.mutate(erase)
        self.assertEqual(r['result']['remaining'],list(range(2,21,2)));self.assertEqual(r['new_complete'],[])


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    unittest.main()
