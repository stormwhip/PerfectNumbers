"""Check the finite-satellite admission and optional Pocklington path."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from SmallBudget import verify
from SatellitePrimes import CERT, certified, pocklington


class SatelliteControls(unittest.TestCase):
    def test_cannot_admit_composite_satellite(self):
        with self.assertRaisesRegex(ValueError, 'satellite not prime'):
            verify(10**108, eu_min=10**563, satellites=(10**14+1,))

    def test_large_primes_and_bad_witness(self):
        for n, rows in CERT.items():
            self.assertTrue(certified(n))
            t, e, _ = rows[0]
            self.assertFalse(pocklington(n, ((t, e, 1),)+rows[1:]))
            self.assertFalse(pocklington(n, rows+(rows[0],)))


if __name__ == '__main__':
    unittest.main()
