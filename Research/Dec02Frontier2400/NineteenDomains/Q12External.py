"""Conservative factor-free budget and odd-prime emitter valuation lower for exterior source."""
from JointCore import *
from math import gcd
from fractions import Fraction as F


def ext(a,j,R=ROUGH+1):
    """Z disjoint from external r, π; exact ordinary parity reserve independent."""
    if isqrt(Z)**2==Z:return None
    ell=2*19**a*q**j-1
    return X*Z*ell*R*((2*ell+2)//3)>B

if __name__=='__main__':
    lv=load(HERE/'JointLevelsLarge.json')['remaining'];old=[(a,j) for a,j in lv if not ext(a,j,1)]
    from collections import Counter
    for s in (1,ROUGH+1,7561728053):
        left=[(a,j) for a,j in lv if not ext(a,j,s)]
        print(s,'external only open',len(left),Counter(j for a,j in left),'new no exterior',sorted(set(old)-set(left)),flush=True)
