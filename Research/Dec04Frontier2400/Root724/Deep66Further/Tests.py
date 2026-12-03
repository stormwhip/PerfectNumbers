"""Exact fifth-pivot coverage and missing-descendant controls."""
import json,runpy,sys,tempfile,unittest
from pathlib import Path
H=Path(__file__).resolve().parent
V=runpy.run_path(str(H/'Check.py'))


class Tests(unittest.TestCase):
    def test_replayed_completion(self):
        report=V['verify'](H/'Split2551.json')
        self.assertTrue(report['fourth_12_closed'])
        self.assertEqual(report['remaining_third_exponents'],[2,4,6])
        self.assertEqual(report['new_complete'],[])

    def test_omitted_and_extra_live_branch_are_not_completion(self):
        obj=json.loads((H/'Split2551.json').read_bytes())
        leaf=obj['cases'].pop('2')
        with tempfile.TemporaryDirectory() as w:
            path=Path(w)/'partial.json';path.write_text(json.dumps(obj),encoding='ascii')
            report=V['verify'](path)
            self.assertFalse(report['fourth_12_closed'])
            self.assertEqual(report['open'],[2])
            obj['cases']['8']=leaf;path.write_text(json.dumps(obj),encoding='ascii')
            with self.assertRaisesRegex(ValueError,'invalid continuation exponent'):
                V['verify'](path)


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    unittest.main()
