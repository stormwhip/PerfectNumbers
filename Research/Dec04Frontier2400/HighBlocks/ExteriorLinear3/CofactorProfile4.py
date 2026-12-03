"""Height-four cofactor envelope and streamed workload profile; not an exclusion."""
from collections import Counter
from hashlib import sha256
from math import gcd
from pathlib import Path
import argparse,json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Cofactor import BAN
from Tail import W,iroot
from ResidueStrip4 import polynomial,primes_upto,rows,mr_witness
from ResidueAbundance import abundant_class
from ResidueClosure5 import branch


def envelope(lower):
    assert 10**23<=lower<2*10**25
    rmax=iroot(W//lower,4)
    bound=polynomial(rmax)//lower
    # Smallest eligible nonramified factor; 5 may appear at most once.
    spf=[0]*(bound+1)
    for p in primes_upto(bound):
        if p%10!=1 or gcd(p,BAN)>1:continue
        for n in range(p,bound+1,p):
            if not spf[n]:spf[n]=p
    valid=bytearray(bound+1);valid[1]=1
    if bound>=5:valid[5]=1
    for n in range(2,bound+1):
        p=spf[n]
        if p:valid[n]=valid[n//p]
    # r odd gives Φ5(r) ≡ 1 mod 4, so Euler q≡1 mod4 makes n≡1 mod4.
    keep=[n for n in range(1,bound+1,4) if valid[n]]
    return dict(raw_bound=bound,base_max=rmax,multiplicative_cofactors=len(keep),largest_allowed=max(keep))


def profile(lower,upper):
    by=Counter();passes=Counter();removed=Counter();hash_=sha256()
    for r,q,n in rows(lower,upper):
        assert n%4==1 and n*q==polynomial(r)
        by[n]+=1
        if any(mr_witness(q,a) for a in range(2,38)):continue
        passes[n]+=1
        if abundant_class(r,4,n) or branch(r,n):removed[n]+=1
        hash_.update(f'{r},{q},{n}\n'.encode('ascii'))
    return dict(envelope=envelope(lower),scoped=sum(by.values()),survivors=sum(passes.values()),
                residue_removed=sum(removed.values()),realized_cofactors=len(by),
                survivor_cofactors=len(passes),largest_realized=max(by),
                largest_survivor_cofactor=max(passes),top=passes.most_common(12),
                survivor_sha256=hash_.hexdigest())

if __name__=='__main__':
    assert __debug__
    p=argparse.ArgumentParser();p.add_argument('--lower',type=int,default=10**23)
    p.add_argument('--upper',type=int,default=2*10**25);a=p.parse_args()
    print(json.dumps(profile(a.lower,a.upper),sort_keys=True),flush=True)
