"""Test the exhaustive composition and standalone witness controls."""
import json,runpy,sys,tempfile,unittest
from pathlib import Path
H=Path(__file__).resolve().parent
V=runpy.run_path(str(H/'Check.py'))

class Tests(unittest.TestCase):
    def changed(self,f):
        d=json.loads((H/'Packet.json').read_bytes());f(d)
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'m.json';p.write_text(json.dumps(d),encoding='ascii');return V['verify'](p)

    def test_complete(self):
        r=V['verify'](H/'Packet.json');self.assertEqual(r,V['load'](H/'Receipt.json')[0]);self.assertEqual(r['new_complete'],[136]);self.assertEqual(r['remaining'],[]);self.assertFalse(r['key_closed'])

    def test_weakened_forest(self):
        with self.assertRaisesRegex(ValueError,'does not strictly exceed cap'):
            self.changed(lambda d:d['forest'].update(owners=[]))

    def test_wrong_root(self):
        def wrong(d):d['forest']['roots'][0]=13
        with self.assertRaisesRegex(ValueError,'unexpected direct roots'):
            self.changed(wrong)

if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    unittest.main()
