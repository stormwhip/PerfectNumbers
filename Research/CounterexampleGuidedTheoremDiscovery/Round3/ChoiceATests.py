"""Cold partition regression and negative controls for ChoiceA."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ChoiceA as A


class ChoiceATest(unittest.TestCase):
    def test_full_ordered_predecessor_difference(self):
        result = A.replay(with_baseline=True)
        self.assertEqual(result['stock']['refined_cutoff_removed'],
                         [137, 139, 149, 151, 157, 163, 167, 173, 179, 181,
                          191, 193, 197, 199, 211, 223, 227])
        self.assertEqual(result['root_margin'], 82445042007582764)
        self.assertEqual({int(q): w['margin'] for q, w in result['excluded_siblings'].items()},
                         {107: 28017237124018812, 109: 164990492540112252,
                          113: 336064915347204652, 127: 439996932185395868,
                          131: 578244414074435212})
        self.assertEqual(result['open_siblings'],
                         [5,17,23,29,37,41,43,47,53,59,61,67,71,73,79,83,89,97,101,103])
        self.assertFalse(result['whole_A_closed'])

    def test_nonpositive_and_malformed_duals(self):
        for params in ((1100, -800_000_000, 131), (0, -800_000_000, 137),
                       (1100, 800_000_000, 137)):
            with self.subTest(params=params), patch.object(A, 'ROOT_DUAL', params):
                with self.assertRaises(ValueError):
                    A.replay()

    def test_missing_optional_and_mandatory_menus(self):
        # Before sibling 17, output to 5 is forbidden; the first column's
        # negative score does not apply because it would emit that ban.
        m = ((5,17), ((5, 0, ()), (17, 0, ((300,0,0), (500,0,2)))), 0,0,0,0,0,())
        self.assertIsNone(A.score(m, 1, 0, 0))    # mandatory 5 has an empty menu
        self.assertEqual(A.score(m, 1, 0, 1), 500) # do not take max with 0
        self.assertEqual(A.score(m, 1, 0), 0)      # both 5 and 17 absent
        malformed = (m[0], m[1][1:], *m[2:])
        with self.assertRaises(ValueError):
            A.score(malformed, 1, 0, 0)


if __name__ == '__main__':
    unittest.main()
