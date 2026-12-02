"""Frozen residual, non-strict witness, and wrong-scope controls."""
import json,runpy,sys,tempfile,unittest
from pathlib import Path
H=Path(__file__).resolve().parent
V=runpy.run_path(str(H/'Check.py'))

class Tests(unittest.TestCase):
    def changed(self,f):
        d=json.loads((H/'Packet.json').read_bytes());f(d)
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'m.json';p.write_text(json.dumps(d),encoding='ascii');return V['verify'](p)

    def test_pinned_receipt(self):
        r=V['verify'](H/'Packet.json');self.assertEqual(r,V['load'](H/'Receipt.json')[0]);self.assertEqual(r['remaining'],[6]);self.assertEqual(r['new_complete'],[])

    def test_weakened_forest(self):
        with self.assertRaisesRegex(ValueError,'does not strictly exceed cap'):
            self.changed(lambda d:d['forest'].update(owners=[]))

    def test_wrong_packet_shape(self):
        with self.assertRaisesRegex(ValueError,'wrong packet shape'):
            self.changed(lambda d:d.update(exponent=6))

if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    unittest.main()
