"""Quadratic reciprocity obstruction for Phi_l feedback from sources r meeting q+1."""
from math import isqrt

def check(limit=2000):
    primes=[p for p in range(3,limit,2) if all(p%d for d in range(2,isqrt(p)+1))]
    cases=0
    for q in primes:
        if q%4!=1:continue
        for r in primes:
            if r>=q or (q+1)%r or r%4!=3:continue
            assert pow(r,(q-1)//2,q)==q-1
            cases+=1
    assert cases>0
    return cases

if __name__=='__main__':print('finite reciprocity checks',check())
