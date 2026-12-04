"""Exclude a dominant square T-return in the h1/v3=0 layer, wherever its base lies."""
from math import gcd, isqrt
from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H1CarrierTail import run as carrier_tail, verified_roots
from H1Five import B, F, S, T, HERE, inputs, sig_mod, state, val


def run():
    assert __debug__
    X,D,Z,support,_=inputs()
    assert not support and gcd(D,T)==1 and D==Z*5*4241
    _,y,_=state(F)
    assert tuple(F[p]-val(y,p) for p in (19,T,S))==(29,17,0)
    tail=carrier_tail()
    assert tail['exact_tail_t_return']==8
    cap=B//X
    # Only inspect provably small windows; count all longer ones as open.
    limit=20000
    rs=[]
    for j in range(9,18):
        m=T**j
        for r in verified_roots(3,j):
            # For j>=9 the common carrier tail excludes q|Z, and
            # the fixed named primes 5 and 4241 can be checked directly.
            assert all(sig_mod(p,2,m) for p in (5,4241))
            # q is disjoint from D and not fixed; q ≡5 mod 6 by absence of 3.
            base=r+((5-r)*pow(m,-1,6)%6)*m
            assert 0<base<6*m and base%6==5
            # Payment A: all of raw D and q² (no overlap).
            ub1=isqrt(B//(X*D))
            # Payment B: q² and the fresh output q²+q+1 stripped of
            # fixed receiver powers. The stripped output is coprime to q;
            # no old D is added to this separate lower bound. Here m=T^j
            # for the exact j, 42409 is full and 19 has capacity 29.
            ub2=isqrt(isqrt(cap*m*19**29))
            bound=min(ub1,ub2)
            n=max(0,1+(bound-base)//(6*m))
            if n>limit:
                rs.append([j,n,-1])
                continue
            count=0
            for q in range(base,bound+1,6*m):
                if q in F or q in (5,4241):continue
                if any(q!=p and q%p==0 for p in (7,11,13,17,19,23,29,31,37,41,43)):continue
                if sig_mod(q,2,T*m)==0 or sig_mod(q,2,S)==0:continue
                # Exact primality is not asserted; a failed Fermat only
                # rules out candidates, and can be skipped on an empty loop.
                if pow(2,q-1,q)!=1:continue
                count+=1
            rs.append([j,n,count])
    return dict(scope=[18,1,0],checked=rs,exact_excluded_j=[j for j in range(9,18) if all(not k for t,_,k in rs if t==j)])


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:
        assert z==json.loads((HERE/'H1DominantSquareReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
