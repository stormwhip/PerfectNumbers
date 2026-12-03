"""Novel-only split completeness and mutation controls."""
import json
from pathlib import Path
import runpy
import sys
import tempfile
import unittest

HERE=Path(__file__).resolve().parent
V=runpy.run_path(str(HERE/'Check.py'))


class Tests(unittest.TestCase):
    def test_complete_and_partial_are_not_equivalent(self):
        packet=HERE/'Split16.json'
        detail=V['check'](packet,{16})
        self.assertTrue(detail['complete'])
        self.assertEqual(detail['domain'],[4,6,10,12])
        obj=json.loads(packet.read_bytes())
        removed=obj['cases'].pop('12')
        relevant={obj['pivot']}
        for leaf in obj['cases'].values():
            relevant.update(leaf['roots'])
            relevant.update(q for q,_ in leaf['owners'])
        obj['ecpp']={q:v for q,v in obj['ecpp'].items() if int(q) in relevant}
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'packet.json'
            path.write_text(json.dumps(obj),encoding='ascii')
            partial=V['check'](path,{16})
            self.assertFalse(partial['complete'])
            self.assertEqual(partial['open'],[12])
            obj['cases']['14']=removed
            path.write_text(json.dumps(obj),encoding='ascii')
            with self.assertRaisesRegex(ValueError,'unexpected exact split cases'):
                V['check'](path,{16})

    def test_parent_overlap_rejected(self):
        with self.assertRaisesRegex(ValueError,'outside novel first domain'):
            V['check'](HERE/'Split16.json',{28})

    def test_duplicate_json_key_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'packet.json'
            path.write_text('{"first":16,"first":28}',encoding='ascii')
            with self.assertRaisesRegex(ValueError,'duplicate JSON key'):
                V['load'](path)


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    unittest.main()
