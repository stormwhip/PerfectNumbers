"""Offline proof tests: clean packets, exact gap accounting, and targeted rejections."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from SevenReplay import HERE,verify


class ReplayTests(unittest.TestCase):
    def test_packets_match_receipts(self):
        for path in sorted(HERE.glob('SevenF*Receipt.json')):
            with self.subTest(path=path.name):
                expected=json.loads(path.read_bytes())
                packet=path.with_name(path.name.removesuffix('Receipt.json')+'.json')
                # Exact prefixes are tuples in memory and arrays on disk.
                self.assertEqual(json.loads(json.dumps(verify(packet))),expected)

    def check_f26(self,mutate):
        data=json.loads((HERE/'SevenF26.json').read_bytes())
        mutate(data)
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/'packet.json'
            path.write_text(json.dumps(data),encoding='ascii')
            return verify(path)

    def test_branch_omission_is_not_whole(self):
        # Keep precisely the subjects the retained tree still uses.
        def shorten(d):
            d['proof']['cases'].pop('9')
            vertices={d['proof']['pivot']}
            for forest in d['proof']['cases'].values():
                vertices.update(forest['roots'])
                vertices.update(p for p,z in forest['owners'])
            d['ecpp']={q:c for q,c in d['ecpp'].items() if int(q) in vertices}
        r=self.check_f26(shorten)
        self.assertEqual(r['new_complete'],[])
        self.assertEqual(r['proof']['missing'],[9])
        self.assertEqual(len(r['open_paths']),1)
        self.assertEqual(len(r['strict_leaf_paths']),6)

    def test_invalid_child(self):
        def mutate(d):
            d['proof']['cases']['3']=d['proof']['cases']['4']
        with self.assertRaisesRegex(ValueError,'outside complete'):
            self.check_f26(mutate)

    def test_unproven_large_pivot(self):
        def mutate(d):
            del d['ecpp'][str(d['proof']['pivot'])]
        with self.assertRaisesRegex(ValueError,'unforced split pivot'):
            self.check_f26(mutate)

    def test_extra_subject(self):
        def mutate(d):
            d['ecpp']['2']=[]
        with self.assertRaisesRegex(ValueError,'unused ECPP'):
            self.check_f26(mutate)


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    unittest.main()
