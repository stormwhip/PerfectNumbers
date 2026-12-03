"""Cold scope, exact-child omission, and out-of-domain controls."""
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
        r=V['verify'](H/'Packet.json');self.assertEqual(r,V['load'](H/'Receipt.json')[0]);self.assertEqual(r['new_exact'],[18])
        self.assertEqual(r['children']['12']['remaining'],[2]);self.assertEqual(r['children']['16']['remaining'],[2,4]);self.assertEqual(r['new_complete'],[])

    def test_empty_packet_has_no_exact_credit(self):
        def erase(d):d.update(cases={},ecpp={})
        self.assertEqual(self.mutate(erase)['new_exact'],[])

    def test_out_of_domain_child(self):
        with self.assertRaisesRegex(ValueError,'out-of-domain'):
            self.mutate(lambda d:d['cases']['18']['cases'].update({'2':{}}))


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    unittest.main()
