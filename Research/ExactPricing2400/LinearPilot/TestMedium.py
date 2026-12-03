"""Fast failure controls for the medium mass and supplier certificate."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from MediumAnalytic import square
from SmallBudget import ROUGH, verify


class MediumControls(unittest.TestCase):
    def test_owner_cap_cannot_overlap_prepaid_blocks(self):
        with self.assertRaisesRegex(ValueError, 'prime scan parameters'):
            verify(10**80, owner_cap=ROUGH, eu_min=10**571)

    def test_false_medium_hint_is_not_a_divisor(self):
        with self.assertRaisesRegex(ValueError, 'bad suggested prime'):
            verify(10**80, owner_cap=10**11, eu_min=10**571, extras={(3, 2): [11]})

    def test_noncovering_supplier_cap_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'multiplier budget'):
            square(10**80, 10**571, 7_900_000_000_000, 11, multiplier_limit=933_776)


if __name__ == '__main__':
    unittest.main()
