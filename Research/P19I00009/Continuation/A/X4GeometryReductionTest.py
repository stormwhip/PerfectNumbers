"""Deterministic exact regression of the geometry kernel's factored GCD."""
from itertools import product
from math import gcd
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4GeometryFast import _reduce_square


def check(a,m,d):
    g=gcd(a,d)
    before=a*m*m;h=gcd(before,d)
    assert _reduce_square(a//g,d//g,m)==(before//h,d//h),(a,m,d)


def run():
    for a,m,d in product(range(1,55),repeat=3):
        check(a,m,d)
    large=(1,2**1024*3**137,2**137*3**1024,5**1024*7**137,10**2400+1)
    for a,m,d in product(large,repeat=3):
        check(a,m,d)
    return 54**3+len(large)**3


if __name__=='__main__':
    print(f'{run():,} exact reduced-ratio comparisons passed')
