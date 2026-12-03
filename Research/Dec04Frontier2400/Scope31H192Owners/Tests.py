"""Independent replay, valid same-cell alternate, and an invalid owner."""
import runpy,sys,unittest
from pathlib import Path
H=Path(__file__).resolve().parent
V=runpy.run_path(str(H/'Replay.py'))


class Tests(unittest.TestCase):
    def test_pinned_residual(self):
        r=V['replay'](); self.assertEqual(r,V['read'](H/'Receipt.json')[0]);self.assertEqual(r['prior_open'],402)
        self.assertEqual(r['root_only_strict'],[]);self.assertEqual(r['new_exact_closed'],[1388]);self.assertEqual(len(r['remaining']),401)

    def test_alternate_floor_2400_is_strict(self):
        t=V['replay']((29,83341))['targeted']
        self.assertTrue(t['strict_over_cap']);self.assertEqual(t['strict_floor'],2400)

    def test_wrong_owner_rejected(self):
        with self.assertRaisesRegex(ValueError,'invalid targeted owner edge'):
            V['replay']((1072825811,5557))


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    unittest.main()
