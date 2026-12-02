"""Check exact residual, forced atoms and strict abundance."""
import json,runpy,sys,tempfile,unittest
from pathlib import Path
H=Path(__file__).resolve().parent
V=runpy.run_path(str(H/'Check.py'))

class Tests(unittest.TestCase):
    def mutant(self,atoms):
        d=json.loads((H/'Packet.json').read_bytes());d['abundance_atoms']=atoms
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'m.json';p.write_text(json.dumps(d),encoding='ascii');return V['verify'](p)

    def test_pinned_scope(self):
        r=V['verify'](H/'Packet.json');self.assertEqual(r,V['load'](H/'Receipt.json')[0]);self.assertEqual(r['domain'],[1]);self.assertEqual(r['remaining'],[6,12]);self.assertEqual(r['new_complete'],[])

    def test_weakened_abundance(self):
        with self.assertRaisesRegex(ValueError,'not strictly above two'):self.mutant([3,5])

    def test_nonforced_atom(self):
        with self.assertRaisesRegex(ValueError,'invalid forced ordinary prime'):self.mutant([3,5,19])

if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    unittest.main()
