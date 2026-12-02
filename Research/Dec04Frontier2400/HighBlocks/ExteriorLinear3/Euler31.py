"""Exact mixed M=31, K=1 pure-output tail for all affordable heights."""
from collections import Counter
from hashlib import sha256
from math import gcd,isqrt
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Band40Count import first
from Cofactor import BAN
from PureTail import F,H,run,unique
from Tail import D,X,iroot,phi,prime64

W31=iroot(H*31**78//F,40)
L=isqrt(W31//2)+1


def direct_rows(lower):
    assert lower==L==2255734225802465968941246705
    assert 2*(L-1)**2<=W31<2*L**2 and L*3**58>W31
    geom=[];counts=Counter()
    for h in range(2,58,2):
        d=h+1
        if not prime64(d):continue
        hi=min(10**8,iroot(W31//L,h))
        if hi<3:continue
        lo=first(3,hi+1,lambda r:phi(d,r)>=L)
        end=first(lo,hi+1,lambda r:phi(d,r)*r**h>W31)
        if end==lo:continue
        geom.append((h,lo,end-1))
        roots=[a for a in range(31) if (sum(pow(a,j,31) for j in range(d))+1)%31==0]
        if h==4:
            assert roots==[28]
            assert [a for a in range(28,961,31) if (1+sum(a**j for j in range(5)))%961==0]==[400]
        for a in roots:
            for r in range(lo+(a-lo)%31,end,31):
                if r%2==0 or not prime64(r) or gcd(r,BAN)>1:continue
                q=phi(d,r)
                assert q>=L and q*r**h<=W31 and (q+1)%31==0
                if q%4!=1 or (q+1)%961==0 or gcd((q+1)//31,BAN)>1 or gcd(q,BAN*D*X)>1:continue
                counts[h]+=1
                yield 1,r,h,q
    assert geom==[(4,6891631,7515376),(6,36215,38367),(10,544,562),(12,191,195),(16,52,52)]
    assert counts=={4:719,6:3}


def main():
    assert __debug__
    raw=(HERE/'Euler31Ledger.json').read_bytes().replace(b'\r\n',b'\n')
    assert sha256(raw).hexdigest()=='f8590724421e453abc498991010a4daa0a012960c8cb4460c480a653c9bf48e0'
    out=run(json.loads(raw,object_pairs_hook=unique),L,None,(57,1),euler31=True)
    assert out==dict(relaxed_cases=57,compositeness_witnesses=665,trial=722,
                     large_satellite_exclusions=56,small_satellite_exclusions=1,unresolved=[])
    print(json.dumps(out,sort_keys=True))

if __name__=='__main__':main()
