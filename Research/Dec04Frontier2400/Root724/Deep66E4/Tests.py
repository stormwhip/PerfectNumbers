"""Pinned partial replay and exact-domain mutation controls."""
import json,runpy,sys,tempfile,unittest
from pathlib import Path
H=Path(__file__).resolve().parent
V=runpy.run_path(str(H/'Check.py'))


class Tests(unittest.TestCase):
    def test_pinned_residual(self):
        got=V['verify'](H/'Split632591.json')
        self.assertEqual(got,json.loads((H/'Receipt.json').read_bytes()))
        self.assertEqual(got['remaining'],[2,4,12,16,18])
        self.assertEqual(len(got['leaves']),9)
        self.assertFalse(got['complete_e4']);self.assertEqual(got['new_complete'],[])

    def test_bad_domain_is_rejected(self):
        d=json.loads((H/'Split632591.json').read_bytes());d['cases']['8']=d['cases'].pop('6')
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'bad.json';p.write_text(json.dumps(d),encoding='ascii')
            with self.assertRaisesRegex(ValueError,'unexpected exact child'):
                V['verify'](p)


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    unittest.main()
