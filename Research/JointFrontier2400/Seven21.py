"""Exact certificate for the alpha=21 layer of canonical (7,906)."""
from math import gcd,isqrt,prod
from functools import lru_cache
import json
from pathlib import Path
PACK=json.loads(Path(__file__).with_name('Seven13.json').read_bytes())
A=(7**907-1)//6
C=10**55
# Hints are checked by trial division or a complete n-1 factor certificate.
EXTRA={13:[128011456717],17:[87415373,2141993519227],41:[4499415031],53:[1354343,82244999],73:[461561,123518407],109:[1359997,10175728663],229:[398341412240537151131351],233:[4494621011],349:[7639721,941727139]}
BIG=398341412240537151131351

@lru_cache(None)
def prime(n):
    if str(n) in PACK['factors'] or n==5765873397908981449919023:
        ds=PACK['factors'].get(str(n),{2:1,3:4,7:3,18647494153:1,5564619689:1}); f=prod(int(t)**e for t,e in ds.items());assert (n-1)%f==0 and f*f>n and all(int(t)<n and prime(int(t)) for t in ds)
        return all(any(pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//int(p),n)-1,n)==1 for a in range(2,1000)) for p in ds)
    if n==BIG:
        factors=[2,5,5,11,23,229,547620341,251101831]; assert prod(factors)==n-1 and all(prime(p) for p in factors)
        return all(any(pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//p,n)-1,n)==1 for a in range(2,100)) for p in set(factors))
    return n>=2 and all(n%d for d in range(2,isqrt(n)+1))

def v(n):
    x=0
    while n%7==0:x+=1;n//=7
    return x

def verify(h,cutoff):
    assert (h,cutoff) in ((21,800),(17,20000),(13,200000))
    assert {21:800**19>C,17:20000**13>4*C,13:200000**11>49*C}[h]
    small=[p for p in range(3,200000,2) if prime(p)]
    counts=[0]*3; live=[]
    for q in range(5,cutoff,4):
        if not prime(q):continue
        S=(q**(h+1)-1)//(q-1); u=v(S)
        if q**h>C*7**(2*u):counts[0]+=1;continue
        if S%19==0 or (S*q)%15==0:counts[1]+=1;continue
        fs={p for p in small if p!=7 and S%p==0 and A%p}; fs.update(EXTRA.get(q,[]) if h==21 else [])
        if h==13:
            fs.update(PACK['hints'].get(str(q),[]))
            if q==18521:fs.add(5765873397908981449919023)
        assert all(prime(p) and p not in (7,q) and S%p==0 and A%p for p in fs)
        d=sum(v(p*p+p+1) for p in fs if p%7 in (2,4));
        if q**h*prod(fs)**2 > C*7**(2*(d+u)):counts[2]+=1
        elif h==13 and q in (13,17):
            p=5229043 if q==13 else 22796593
            assert p in fs and p%7==1
            lhs=q**h*prod(fs)**2; rhs=C*7**(2*(d+u))
            # At h_p >= 6 the relative premium is >= p^(h_p-2)/(h_p+1)^2.
            assert lhs*p**4>rhs*49
            for f,children in ((2,([31,4051,72577051] if q==13 else [50989,3397364629])),(4,([151,151841] if q==13 else []))):
                assert len(children)==len(set(children)) and all(prime(z) and z not in fs|{7,q} and A%z and (p**(f+1)-1)//(p-1)%z==0 for z in children)
                discount=sum(v(z*z+z+1) for z in children if z%7 in (2,4))
                assert lhs*p**(f-2)*prod(children)**2>rhs*7**(2*discount),(q,f)
            counts[2]+=1
        else:live.append(q)
    assert not live,live
    print('PASS 7:906 / Euler exponent',h,'; exterior prime candidates by terminal',counts)
if __name__=='__main__':
    if not __debug__:raise SystemExit('Require assertions')
    verify(21,800);verify(17,20000);verify(13,200000)
    # Interior h=9: reciprocity gives order 1 or 3 mod 7, hence u=0.
    assert 47000000**9>10**69
    xs=range(1+3628*((10**7-1)//3628+1),47000000,3628)
    assert len(xs)==10198 and gcd(prod(xs),A)==1
    print('PASS interior h=9: gcd=1 on all 10198 CRT lifts')
