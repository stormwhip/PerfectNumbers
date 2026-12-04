"""Useful exact predicates for the t=12 root; no whole-fiber claim."""
from math import gcd, isqrt, prod
from pathlib import Path
import json
import sys

H=Path(__file__).resolve().parent
R=H.parents[1]
sys.path.insert(0,str(R/'ProofTreeV22'))
from BigPrime import prime64, load_registry

Q=109912203092239643840221
B=10**2400
ROOTS=(53,1536238159,240943431511667)


def sigma(p,e):
    return (p**(e+1)-1)//(p-1)


def peel(n,p):
    while n%p==0:
        n//=p
    return n


def initial():
    assert load_registry(R/'Dec04Frontier2400/LowKeys/Registry.json')(Q) and sigma(19,18)==Q
    X=19**18*Q**12
    D=sigma(Q,12)
    assert gcd(X,D)==1 and D%13!=0
    assert all(prime64(p) and D%p==0 and D%p**2!=0 for p in ROOTS)
    Y=D//prod(ROOTS)
    assert all((p%26)==1 for p in ROOTS)
    assert Y%2==1 and Y%26==1 and Y%4==1
    assert pow(2,Y-1,Y)!=1 and isqrt(Y)**2!=Y
    # Since Q has order 13 modulo every prime of D, each odd prime is
    # 1 modulo 26. Trial candidates need not themselves be prime.
    assert all(Y%(26*k+1) for k in range(1,(10**6-1)//26+1))
    return X,D,Y


def internal_r_min(D,i):
    """When internal Euler has positive Q-return, all three named roots
    occur in the complement. Correct CRT using s=1 mod 26 as well.
    """
    m=Q**i
    assert i>=1 and gcd(m,52)==1
    U=D//prod(ROOTS)
    target=U%4
    s0=next(s for s in range(1,53,26) if s%4==target)
    s=s0+52*(((-U-s0)*pow(52,-1,m))%m)
    assert s%26==1 and s%4==target and (s+U)%m==0
    a=2*m-1
    # Internal Euler prime must itself be 1 mod 52 (order 13 restriction,
    # Euler mod 4), so use the exact least positive representative.
    a+=m*((1-a)*pow(m,-1,52)%52)
    assert a%52==1 and (a+1)%m==0 and a>max(ROOTS)
    return a,s,U


def main():
    assert __debug__
    X,D,Y=initial()
    internal={}
    for i in range(1,12):
        a,s,U=internal_r_min(D,i)
        internal[i]=dict(still_open=a*s<=U, min_r_floor10=len(str(a))-1,
                         min_complement_floor10=len(str(s))-1)
    print(json.dumps(dict(t=12, status='OPEN', unknown_roughness_strict=10**6,
                          unknown_odd_digits=len(str(Y)), internal_positive_windows=internal)))


if __name__=='__main__':
    main()
