"""Cold acceptance and negative coverage/abundance mutations."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from Check import verify


class Tests(unittest.TestCase):
    def verify_mutant(self, change, *, allow_partial=False):
        obj=json.loads((H/'Completion.json').read_bytes())
        change(obj['tree']['cases'])
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'packet.json'
            path.write_text(json.dumps(obj),encoding='ascii')
            return verify(path,allow_partial=allow_partial)

    def test_cold_complete(self):
        r=verify(H/'Completion.json')
        self.assertEqual(r['new_complete'],[72])
        self.assertEqual(r['result']['leaf_count'],11)
        self.assertEqual(r['result']['children']['2']['min_exponents'],{'3':1,'5':1,'11':1})

    def test_omitted_live_child_does_not_close(self):
        with self.assertRaisesRegex(ValueError,'omits exact descendant'):
            self.verify_mutant(lambda branches:branches.pop('2'))
        r=self.verify_mutant(lambda branches:branches.pop('2'),allow_partial=True)
        self.assertEqual(r['result']['open'],[2])
        self.assertEqual(r['new_complete'],[])

    def test_duplicate_unforced_and_insufficient_atoms(self):
        for atoms,error in (([3,3,5,11],'distinct forced'),([3,5,11,17],'distinct forced'),
                            ([3,5],'does not exceed 2')):
            with self.subTest(atoms=atoms),self.assertRaisesRegex(ValueError,error):
                self.verify_mutant(lambda branches:branches['2'].update(abundance=atoms))


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    unittest.main()
