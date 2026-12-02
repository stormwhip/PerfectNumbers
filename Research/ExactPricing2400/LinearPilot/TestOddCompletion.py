"""Small exact endpoint and no-hit/refusal controls for the segmented prime scan."""
from math import isqrt
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from OddCompletion import no_progression_prime_divisor


def prime(n):
    return n>1 and all(n%p for p in range(2,isqrt(n)+1))


class TestOddCompletion(unittest.TestCase):
    def test_against_direct_prime_census(self):
        for ell,start,stop in ((11,101,1400),(103,903,3010),(269,3900,9700)):
            live=[r for r in range(start,stop+1) if r%(2*ell)==1 and prime(r)]
            self.assertTrue(live)
            self.assertEqual(no_progression_prime_divisor(1,ell,start,stop),len(live))
            for p in live[:2]+live[-2:]:
                with self.assertRaisesRegex(ValueError,'rough prime divisor'):
                    no_progression_prime_divisor(p*p,ell,start,stop)
                self.assertEqual(no_progression_prime_divisor(1,ell,p,p),1)

    def test_empty_and_invalid_ranges(self):
        self.assertEqual(no_progression_prime_divisor(1,269,4100,4099),0)
        with self.assertRaisesRegex(ValueError,'rough scan scope'):
            no_progression_prime_divisor(1,269,10,4100)


if __name__=='__main__':
    unittest.main()
