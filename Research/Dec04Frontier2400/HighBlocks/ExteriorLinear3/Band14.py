"""Cold h=4 coverage for the disjoint [1.4e25, 1.6e25) band."""
from collections import Counter
from hashlib import sha256
from math import gcd
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Band40Count import first
from Cofactor import BAN
from PureTail import mr_witness,run,unique
from Tail import D,X,W,iroot,phi,prime64

L=14*10**24
U=16*10**24


def direct_rows(lower,upper):
    assert (lower,upper)==(L,U)
    h,d=4,5
    hi=min(10**8,iroot(W//lower,h))
    M=phi(d,hi)//lower
    assert M==64 and M<min(lower,5*41,41**2)
    primes=[p for p in range(11,M+1,10) if gcd(p,BAN)==1 and prime64(p)]
    assert primes==[41,61]
    # LTE allows the sole ramified prime 5 once; all pairwise products of
    # distinct nonramified primes and all their squares exceed M.
    for m in (1,5,*primes):
        lo=first(3,hi+1,lambda r:phi(d,r)>=m*lower)
        end=first(lo,hi+1,lambda r:phi(d,r)>=m*upper or phi(d,r)*r**h>m*W)
        for r in range(lo|1,end,2):
            if gcd(r,BAN)>1 or not prime64(r):continue
            v=phi(d,r)
            if v%m:continue
            q=v//m
            if any(q%p==0 for p in (5,*primes)):continue
            assert lower<=q<upper and q*r**h<=W
            if q%4!=1 or gcd(v*(q+1),BAN)>1 or gcd(q,D*X)>1:continue
            yield m,r,h,q


def main():
    assert __debug__
    from ResidueStrip4 import rows
    direct={(r,q,m) for m,r,h,q in direct_rows(L,U)}
    assert direct==set(rows(L,U))
    assert Counter(m for r,q,m in direct)=={1:1359,5:476,41:315,61:30}
    assert Counter(m for r,q,m in direct if not any(mr_witness(q,a) for a in range(2,38)))=={1:201,5:80,41:42,61:4}
    raw=(HERE/'Band14Ledger.json').read_bytes().replace(b'\r\n',b'\n')
    assert sha256(raw).hexdigest()=='0ae430edd1cf1db8e7383993e6b537b8f119fc4360947e3986dfee39025457fb'
    out=run(json.loads(raw,object_pairs_hook=unique),L,U,(327,9),height_four=True)
    assert out==dict(relaxed_cases=327,compositeness_witnesses=1853,trial=2180,
                     large_satellite_exclusions=318,small_satellite_exclusions=9,unresolved=[])
    print(json.dumps(out,sort_keys=True),flush=True)

if __name__=='__main__':main()
