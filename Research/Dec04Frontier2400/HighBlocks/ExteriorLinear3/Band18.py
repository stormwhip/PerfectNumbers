"""Cold h=4 coverage from 1.8e25, independent of the segmented sieve."""
import json,sys
from hashlib import sha256
from math import gcd
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Cofactor import BAN
from Tail import D,X,W,iroot,phi,prime64
from Band40Count import first
from PureTail import run,unique

L=18*10**24
U=2*10**25


def direct_rows(lower,upper):
    assert (lower,upper)==(L,U)
    h,d=4,5
    hi=min(10**8,iroot(W//lower,h))
    M=phi(d,hi)//lower
    assert M<41 and M<lower
    assert next(p for p in range(11,41+1,10) if gcd(p,BAN)==1 and prime64(p))==41
    # The ramified 5 occurs once at most; all remaining possible primes are >=41.
    for m in (1,5):
        lo=first(3,hi+1,lambda r:phi(d,r)>=m*lower)
        end=first(lo,hi+1,lambda r:phi(d,r)>=m*upper or phi(d,r)*r**h>m*W)
        for r in range(lo|1,end,2):
            if gcd(r,BAN)>1 or not prime64(r):continue
            a=phi(d,r)
            if (5 if a%5==0 else 1)!=m:continue
            q=a//m
            assert lower<=q<upper and q*r**h<=W
            if q%4!=1 or gcd(a*(q+1),BAN)>1 or gcd(q,D*X)>1:continue
            yield m,r,h,q


def main():
    assert __debug__
    raw=(HERE/'Band18Ledger.json').read_bytes().replace(b'\r\n',b'\n')
    assert sha256(raw).hexdigest()=='4f2152e244be28c68d27880d3b071378f279e34022502b72c867e05cd1d4c76c'
    out=run(json.loads(raw,object_pairs_hook=unique),L,U,(178,3),height_four=True)
    assert out==dict(relaxed_cases=178,compositeness_witnesses=1644,trial=1822,
                     large_satellite_exclusions=175,small_satellite_exclusions=3,unresolved=[])
    print(json.dumps(out,sort_keys=True))

if __name__=='__main__':main()
