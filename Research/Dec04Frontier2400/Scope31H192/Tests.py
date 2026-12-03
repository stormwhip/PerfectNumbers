"""Read-only exact forest, historical-domain, and gap controls."""
import json,runpy,sys,unittest
from pathlib import Path
H=Path(__file__).resolve().parent
V=runpy.run_path(str(H/'Replay.py'))


class Tests(unittest.TestCase):
    def test_exact_domain_and_receipt(self):
        r=V['replay']();self.assertEqual(r,json.loads((H/'Receipt.json').read_bytes()))
        h=r['h192'];self.assertEqual((h['old_open'],h['scoped_open_after']),(407,402))
        self.assertEqual(h['new_exact_closed'],[1408,1426,1428,1446,1460])
        self.assertEqual(len(h['remaining_v3']),402); self.assertFalse(h['whole_first_closed'])

    def test_wrong_named_atom_fails(self):
        with self.assertRaisesRegex(ValueError,'invalid named forced roots'):
            V['replay'](roots=(438301,12364016391))

    def test_prior_scopes_not_introduced_as_strict(self):
        v=V['ab_comparison']();self.assertEqual([v[s]['scalar_and_joint_b_free_floor'] for s in 'AB'],[1709,1809])
        self.assertEqual([v[s]['minimum_internal_units'] for s in 'AB'],[0,3])

if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    unittest.main()
