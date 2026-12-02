"""Reconstruct at most one Euler candidate per (r,h,d), even if cofactors repeat."""
from math import gcd
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Cofactor import BAN,caps,max_cap
from Tail import D,X,P,S,W,iroot,phi,prime64
from Band40Count import first


def plans(lower,min_height=2):
    assert lower>10**8
    for h in range(2,40,2):
        if h<min_height:continue
        hi=min(10**8,iroot(W//lower,h))
        if hi<3:continue
        for d in range(3,h+2,2):
            if (h+1)%d or max_cap(h,d,1)<lower:continue
            lo=first(3,hi+1,lambda r:phi(d,r)>=lower)
            if lo>hi:continue
            m=phi(d,hi)//lower
            assert 0<m<lower
            if prime64(d):
                # Prime cyclotomic index: the ramified prime or order-d primes.
                possible=range(2*d+1,m+1,2*d)
                factors=([d] if d<=m and gcd(d,BAN)==1 else [])
            else:
                # Deliberately make no assertion about ramified factors of a
                # composite cyclotomic index: simply strip all small primes.
                possible=range(3,m+1,2)
                factors=[]
            factors.extend(p for p in possible if gcd(p,BAN)==1 and prime64(p))
            yield (h,d,lo,hi,m,tuple(factors))


def band_rows(lower,upper,min_height=2):
    assert lower<upper
    seen=set()
    for h,d,lo,hi,m,factors in plans(lower,min_height):
        for r in range(lo|1,hi+1,2):
            if gcd(r,BAN)>1 or not prime64(r):continue
            v=(r**(h+1)-1)//(r-1)
            if gcd(v,BAN)>1:continue
            a=v if d==h+1 else phi(d,r)
            q=a
            for p in factors:
                while q%p==0:q//=p
            if not lower<=q<upper or a//q>m or q*r**h>W or q%4!=1:continue
            if gcd(q+1,BAN)>1 or gcd(q,D*X)>1:continue
            key=(r,h,q)
            if key in seen:continue  # Possible overlaps for uncertified composite q only.
            seen.add(key)
            yield v//q,r,h,q


def band20_rows(lower,upper):
    assert (lower,upper)==(2*10**25,3*10**25)
    assert lower>max(z for _,_,z in caps()[0])
    yield from band_rows(lower,upper)
