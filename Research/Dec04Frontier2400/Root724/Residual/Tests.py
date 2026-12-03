"""Regression checks for full coverage, missing descendants and inherited overlap."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from Check import check

OLD={78:{'open':[2],'pivot':2551}}


class TestResidual(unittest.TestCase):
    def test_complete(self):
        r=check(H/'Third78-2.json',OLD)
        self.assertTrue(r['complete_child'])
        self.assertEqual(r['third_domain'],[2,4,6,8,10,12])
        e6=next(x for x in r['leaves'] if x['e']==6)
        self.assertEqual(e6['domain'],[2,4,6,10])
        k6=next(x for x in e6['details'] if x['k']==6)
        self.assertEqual(k6['domain'],[1,2,4,6,8,9])

    def test_nested_hole(self):
        obj=json.loads((H/'Third78-2.json').read_bytes())
        obj['cases']['6']['cases']['6']['cases'].pop('1')
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'bad.json';p.write_text(json.dumps(obj),encoding='ascii')
            with self.assertRaisesRegex(ValueError,'omits exact descendant'):
                check(p,OLD)

    def test_inherited_overlap(self):
        with self.assertRaisesRegex(ValueError,'outside open Novel child'):
            check(H/'Third78-2.json',{78:{'open':[4],'pivot':2551}})


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    unittest.main()
