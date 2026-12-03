"""Check exact residual and reject incorrect abundance assignments."""
import json,runpy,sys,tempfile,unittest
from pathlib import Path
H=Path(__file__).resolve().parent
R=runpy.run_path(str(H/'Check.py'))


class Tests(unittest.TestCase):
    def test_pinned_partial(self):
        got=R['verify'](H/'Split2551.json')
        self.assertEqual(got,json.loads((H/'Receipt.json').read_bytes()))
        self.assertEqual(got['open'],[2]);self.assertFalse(got['complete_k18'])
        self.assertEqual(len(got['leaves']),10)

    def test_invalid_abundance_witness(self):
        d=json.loads((H/'Split2551.json').read_bytes());d['cases']['14']['abundance']=[3,5,7]
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'bad.json';p.write_text(json.dumps(d),encoding='ascii')
            with self.assertRaisesRegex(ValueError,'unforced or repeated'):
                R['verify'](p)


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    unittest.main()
