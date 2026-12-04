"""Regression checks independent of the witness sampler and proof-tree producer."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from EdgePilot import WITNESSES, run


class ReceiverPriceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.qs, cls.min_mu, price = run(cut=2000, explicit_limit=64, factor_limit=60000,
                                       small_receivers=True, exact_abundance_limit=10,
                                       receiver_upgrade=True, second_edge=True)
        cls.price = staticmethod(price)

    def test_second_receiver_scope_and_negative_control(self):
        self.assertEqual(self.qs, [5,17,23,29,37,41,43,47,53,59,61,67,71,73,79,83,89,97,101,103,107,109])
        mu, eta, margin = WITNESSES[53]
        self.assertGreater(margin, 0)
        self.assertEqual(self.price(self.qs.index(53), mu, eta), margin)
        # On the same fixed settings the adjacent branch is not proved.
        self.assertLessEqual(self.price(self.qs.index(47), mu, eta), 0)

    def test_tail_acceptance_is_directional(self):
        with self.assertRaisesRegex(ValueError, 'unsafe signed tail weights'):
            self.price(self.qs.index(53), self.min_mu - 1, 0)
        with self.assertRaisesRegex(ValueError, 'unsafe signed tail weights'):
            self.price(self.qs.index(53), 1850, 1)


if __name__ == '__main__':
    unittest.main()
