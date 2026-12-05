"""Independent exact enumerations for the optional-vector recurrence."""
from fractions import Fraction
from itertools import product
from math import prod
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H1DiscountBudget import combined, optional_cap
from H1AbundanceBudget import pareto


class Controls(unittest.TestCase):
    def test_abundance_dominance_against_census(self):
        n=((7,{(0,1):Fraction(1,81),(1,0):Fraction(1,16)}),
           (13,{(0,1):Fraction(16,81),(1,0):Fraction(1,16)}),
           (23,{(0,1):Fraction(25,81),(1,0):Fraction(9,16)}))
        for cap in (0,1,2,4,8):
            charge=lambda p: 40//p
            out={}
            for u in product(*[[(0,0,Fraction(1),0),*((j,a,x,charge(p)) for (j,a),x in d.items())] for p,d in n]):
                j=sum(r[0] for r in u); a=sum(r[1] for r in u)
                if j>1 or a>1 or sum(r[3] for r in u)>cap:continue
                cost=prod(r[2] for r in u); out[j,a]=min(out.get((j,a),1),cost)
            self.assertEqual(pareto(n,1,1,cap,charge,2,3),out)

    def test_independent_vector_census(self):
        T,L=11,5
        cols=[{(1,0):Fraction(4,T**4),(0,1):Fraction(81,L**4)},
              {(1,1):Fraction(49,T**4*L**4),(0,1):Fraction(121,L**4)},
              {(1,0):Fraction(441,T**4)}]
        for J,A in product(range(2), repeat=2):
            clipped=[{(j,a):x for (j,a),x in col.items() if j<=J and a<=A} for col in cols]
            oracle={}
            for rows in product(*[[(0,0,Fraction(1)),*((j,a,x) for (j,a),x in col.items())] for col in clipped]):
                j=sum(r[0] for r in rows); a=sum(r[1] for r in rows)
                if j<=J and a<=A:
                    z=prod(r[2] for r in rows)
                    oracle[j,a]=min(z,oracle.get((j,a),Fraction(1)))
            got=optional_cap(clipped,(J,A),T,L)
            self.assertEqual(got,oracle)
            named={(j,a,0):Fraction((j+a+1)**2,17) for j,a in oracle}
            self.assertEqual(combined(named,got,J,A), min(x*y for (j,a,_),x in named.items()
                for (k,b),y in oracle.items() if j+k<=J and a+b<=A))


if __name__=='__main__':
    unittest.main()
