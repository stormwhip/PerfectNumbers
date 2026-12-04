"""Negative and exact-arithmetic controls for the shared h1 price screen."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import H1JointPrice as P


class Controls(unittest.TestCase):
    def test_round_numbers_and_strict_boundary(self):
        b = 10**2400
        self.assertFalse(b*b>b*b)
        self.assertTrue((b+1)**2>b*b)
        for p in (5,7,13,19,23,97,1999):
            for h in range(2,100,2):
                z=(p**(h+1)-1)//(p-1)
                self.assertEqual(P.return_t(p,h),P.val(z,P.T))
                self.assertEqual(P.return_3(p,h),P.val(z,3))

    def test_root_complete_and_mutation(self):
        from unittest.mock import patch
        self.assertEqual(len(P.roots(3,1)),2)
        self.assertEqual(len(P.roots(3,2)),2)
        P.roots.cache_clear()
        good = P.lift(P.T,3,1)
        for bad in (good[:1], good[:1]*2, (1,good[1])):
            with patch.object(P,'lift',return_value=bad), self.assertRaises(AssertionError):
                P.roots(3,1)
        P.roots.cache_clear()

    def test_invalid_euler_beta_and_price_range(self):
        for fixed,bans,w,L in (({**P.F,P.S:5},(3,),3,1601),({**P.F,3:5},(),3,1601),
                               (P.F,(),3,1601),(P.F,(3,),5,1601),(P.F,(3,),3,P.CAP+1),
                               ({**P.F,3:6},(3,),3,1601),(P.F,(3,19),3,1601)):
            with self.assertRaises(AssertionError):
                P._proof_inputs(fixed,bans,L,w)


if __name__=='__main__':
    unittest.main()
