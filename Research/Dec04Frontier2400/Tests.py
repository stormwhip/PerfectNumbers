"""Negative controls for the baseline, scope, and finite-sieve conventions."""
import copy
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import CheckBaseline as ledger
import Rough13x618 as rough
import ZelinskyScreen as zs
import NearOrigin31 as origin
import NearOriginForest as forest
from Verify import State

spec = importlib.util.spec_from_file_location('root710', HERE/'Root710/VerifyFibers.py')
root710 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(root710)


class Controls(unittest.TestCase):
    def test_duplicate_properties(self):
        with self.assertRaises(ValueError):
            json.loads('{"x":1,"x":1}', object_pairs_hook=ledger.strict_object)

    def test_wrong_ledger_reverse_and_aggregate(self):
        base = json.loads(ledger.LEDGER.read_bytes())
        wrong = copy.deepcopy(base)
        wrong['KeyToShards']['7,10'] = ['P7_I00000']
        with self.assertRaises(ValueError):
            ledger.recount(wrong)
        wrong = copy.deepcopy(base)
        wrong['closed'] += 1
        with self.assertRaises(ValueError):
            ledger.recount(wrong)
        wrong = copy.deepcopy(base)
        wrong['ShardRemainders']['P7_I00004'].append([7,10])
        with self.assertRaises(ValueError):
            ledger.recount(wrong)

    def test_reject_open_and_mismatched_fiber(self):
        seed = root710.seed(212)
        proof = (HERE/'Root710/Certificates/212.tree').read_text(encoding='ascii')
        from Verify import verify_summary
        rv = verify_summary(seed, proof, collect_open=False)
        self.assertTrue(rv.proved)
        with self.assertRaises(ValueError):
            verify_summary(seed, proof.rsplit('\n', 2)[0]+'\n', collect_open=False)
        with self.assertRaises(ValueError):
            verify_summary(root710.seed(2), proof, collect_open=False)
        self.assertFalse(verify_summary(seed, 'V22CERT1\nopen\n', collect_open=False).proved)

    def test_segment_boundaries(self):
        self.assertEqual(rough.audit(200_000,band=7), rough.audit(200_000,band=1024))
        with self.assertRaises(ValueError):
            rough.audit(rough.TARGET+1)

    def test_near_origin_scope_and_ownership(self):
        eligible = origin.scope(1000, 10000)
        self.assertTrue(origin.PRIOR <= eligible.keys())
        self.assertTrue(all(q % 84 == 29 for q in eligible))
        with self.assertRaises(ValueError):
            origin.prices(1289, [3,3], [])
        with self.assertRaises(ValueError):
            origin.prices(1289, [17], [])
        with self.assertRaises(ValueError):
            origin.scope(999, 10000)

    def test_near_forest_prior_tamper(self):
        with tempfile.TemporaryDirectory() as directory:
            tampered = Path(directory)/'prior.json.gz'
            tampered.write_bytes(forest.FIRST.read_bytes()+b'\x00')
            with self.assertRaisesRegex(ValueError,'digest mismatch'):
                forest.prior_pairs(tampered)

    def test_zelinsky_existing_conflict_precedence(self):
        s = State(((13,6),),frozenset({3,5,7}),frozenset({7}))
        self.assertEqual(zs.screen(s, (3,5,7)), ('conflict',None,None,None))


if __name__ == '__main__':
    unittest.main()
