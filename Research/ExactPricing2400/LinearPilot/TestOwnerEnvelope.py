"""Exhaustive small cases for the distinct free-owner abundance relaxer."""
from fractions import Fraction
from itertools import combinations
from math import prod
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from SmallBudget import distinct_tail_short,sieve


class Envelope(unittest.TestCase):
    def test_cannot_stop_when_a_feasible_true_support_reaches_target(self):
        free=19
        primes=sieve(free)
        for start in (3,7,18,20,22):
            for excluded in (set(),{3,13,23},{7,11,29}):
                actual=[p for p in sieve(31) if p>=start and p not in excluded]
                for limit in (1,121,529,1210,10000,85000):
                    vals=[prod(Fraction(p,p-1) for p in u) for l in range(4)
                          for u in combinations(actual,l) if prod(p*p for p in u)<=limit]
                    best=max(vals)
                    self.assertFalse(distinct_tail_short(start,limit,best,primes,free,excluded))

    def test_empty_owner_support_has_abundance_one(self):
        self.assertFalse(distinct_tail_short(23,528,Fraction(1),sieve(19),19,set()))
        self.assertTrue(distinct_tail_short(23,528,Fraction(101,100),sieve(19),19,set()))


if __name__=='__main__':
    unittest.main()
