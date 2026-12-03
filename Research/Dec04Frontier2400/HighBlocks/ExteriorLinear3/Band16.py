"""Cold h=4 coverage from 1.6e25, independent of the segmented sieve."""
import json,sys
from hashlib import sha256
from math import gcd
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Cofactor import BAN,max_cap
from Tail import D,X,W,iroot,phi,prime64
from Band40Count import first
from PureTail import run,unique

L=16*10**24
U=18*10**24


def direct_rows(lower,upper):
    assert (lower,upper)==(L,U)
    h,d=4,5
    hi=min(10**8,iroot(W//lower,h))
    M=phi(d,hi)//lower
    assert M==49 and M<min(lower,5*41,41**2)
    assert [p for p in range(11,M+1,10) if gcd(p,BAN)==1 and prime64(p)]==[41]
    assert max_cap(4,5,41)==17511899107383722371277422
    # Root-order theorem and LTE: m is 1, 5, or 41. The two small
    # divisibilities determine m uniquely when an actual q > M exists.
    for m in (1,5,41):
        lo=first(3,hi+1,lambda r:phi(d,r)>=m*lower)
        end=first(lo,hi+1,lambda r:phi(d,r)>=m*upper or phi(d,r)*r**h>m*W)
        for r in range(lo|1,end,2):
            if gcd(r,BAN)>1 or not prime64(r):continue
            a=phi(d,r)
            if (5 if a%5==0 else 1)*(41 if a%41==0 else 1)!=m:continue
            if a%(41**2)==0:continue
            q=a//m
            assert lower<=q<upper and q*r**h<=W
            if q%4!=1 or gcd(a*(q+1),BAN)>1 or gcd(q,D*X)>1:continue
            yield m,r,h,q


def main():
    assert __debug__
    from ResidueStrip4 import rows
    direct={(r,q,m) for m,r,h,q in direct_rows(L,U)}
    assert len(direct)==1991 and direct==set(rows(L,U))
    raw=(HERE/'Band16Ledger.json').read_bytes().replace(b'\r\n',b'\n')
    assert sha256(raw).hexdigest()=='f04aad446e1aa6552824ab15621a4843da28c4e989291b2b3cba8f553811c5db'
    out=run(json.loads(raw,object_pairs_hook=unique),L,U,(268,12),height_four=True)
    assert out==dict(relaxed_cases=268,compositeness_witnesses=1723,trial=1991,
                     large_satellite_exclusions=256,small_satellite_exclusions=12,unresolved=[])
    print(json.dumps(out,sort_keys=True))

if __name__=='__main__':main()
