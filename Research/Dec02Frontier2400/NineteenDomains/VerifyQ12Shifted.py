"""Extend the pinned trillion-roughness replay using actual linear Euler lower bounds."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Q12Shifted import *
from VerifyQ12PrimeExtension import R25
from Q12External import ext
from hashlib import sha256


def close(a,j,rough,expect):
    rows=domain(a,j,rough);assert len(rows)==1
    k,c,l,h=rows[0];assert (k,c)==(2,4)
    m=19**a*q**j;u=maxmult(a,j,k,c,l,h,rough);assert u==expect
    assert lower_for_pi(a,j,k,c,l,h,2*m*u-1,rough)
    assert not lower_for_pi(a,j,k,c,l,h,2*m*(u+1)-1,rough)
    # π is large and divides Φ_7(r); it cannot be the exceptional factor 7.
    # Its sigma valuation class additionally enforces t odd and coprime to 19q.
    assert C.sigma(19,46)==q and 2*m-1>7 and ext(a,j,1)
    checked=[]
    for t in range(1,u+1,2):
        if gcd(t,19*q)!=1:continue
        pi=2*m*t-1
        if pi%14!=1:continue
        residue=pow(2,pi-1,pi)
        assert residue!=1,('indeterminate prime candidate',a,j,t)
        checked.append(t)
    return checked


def main():
    if not __debug__: raise SystemExit("Assertions must be enabled") and isqrt(Z)**2!=Z
    p=load(HERE/'JointLevelsLarge.json');prior=set(map(tuple,p['remaining']))-{(25,10)};assert len(prior)==206
    excluded={(24,10):18,(23,10):360};assert set(excluded)<=prior
    for (a,j),u in excluded.items():
        t=close(a,j,R25+1,u);print('PASS q12 shifted Euler level',(a,j),'max multiplier',u,'exact Fermat contradictions',len(t),flush=True)
    rest=prior-set(excluded)
    assert len(rest)==204 and len({(a,j) for a,j in rest if not ext(a,j,R25+1)})==77
    print('PASS q12 222 = 18 excluded + 204 open, assuming separately replayed roughness through',R25)

if __name__=='__main__':main()
