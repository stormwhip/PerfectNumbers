"""One disjoint ordinary cofactor-mass price per height-four cofactor."""
from collections import Counter
from functools import cache
from fractions import Fraction
from math import gcd,prod
from pathlib import Path
import argparse,json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from CofactorProfile4 import polynomial,iroot,primes_upto,rows,abundant_class,branch,mr_witness,W
from Band40Count import first
from PureTail import F,H,net,satellite_net
from Tail import D,X,prime64

Q=10**23
U=2*10**25

@cache
def cost(p,e):
    try:return net(p,e)[0]
    except AssertionError:return satellite_net(p,e)


def decisions(lower,upper,prefix=0,large=False):
    hi=iroot(W//lower,4)
    bound=polynomial(hi)//lower
    spf=[0]*(bound+1)
    for p in primes_upto(bound):
        for n in range(p,bound+1,p):
            if not spf[n]:spf[n]=p

    @cache
    def atoms(n):
        out=[]
        while n>1:
            p=spf[n]; assert p
            e=0
            while n%p==0:n//=p;e+=1
            out.append((p,e))
        return tuple(out)

    @cache
    def price(n):return prod((cost(p,e) for p,e in atoms(n)),start=Fraction(1))

    # Every prime in this prefix is smaller than the rough compulsory blocks.
    from Cofactor import BAN
    assert 0<=prefix<=10**8
    prefix_primes=[p for p in primes_upto(prefix) if p>2 and gcd(p,BAN)==1] if prefix else []

    def prefix_decision(r,q,n):
        need=dict(atoms(n))
        z=(q+1)//2
        for p in prefix_primes:
            if p==r:continue # that exact input is already paid
            if z%p:continue
            e=0
            while z%p==0:z//=p;e+=1
            need[p]=need.get(p,0)+e
        if large and n in (1,5) and 10**8<z<2**64 and prime64(z) and gcd(z,D*X*BAN)==1:
            assert z not in (r,q) and ((q+1)//2)%z==0
            zz=net(z)[0]
            if F*(q*r**4)**40*zz.numerator**2>H*zz.denominator**2:return 'large'
        assert all(p not in (r,q) and gcd(p,D*X*BAN)==1 for p in need)
        # Unbought owners revert to the raw bank. Skip refunds rather than
        # pricing them at 1 while also claiming their input has been bought.
        c=prod((max(Fraction(1),cost(p,e)) for p,e in need.items()),start=Fraction(1))
        if F*(q*r**4)**40*c.numerator**2>H*c.denominator**2*10**1200:return 'joint'
        return 'unpriced'

    @cache
    def all_closed(n):
        rmin=first(3,hi+1,lambda r:polynomial(r)>=n*lower)
        assert rmin<=hi
        return exceeds(lower,rmin,n)

    def exceeds(q,r,n):
        c=price(n)
        return F*(q*r**4)**40*c.numerator**2>H*c.denominator**2*10**1200

    for r,q,n in rows(lower,upper):
        assert n<lower and gcd(n,D*X*r*q)==1
        if any(mr_witness(q,z) for z in range(2,38)) or abundant_class(r,4,n) or branch(r,n):continue
        if all_closed(n):how='cofactor'
        elif exceeds(q,r,n):how='row'
        elif prefix:how=prefix_decision(r,q,n)
        else:how='unpriced'
        yield r,q,n,how


def main():
    assert __debug__
    p=argparse.ArgumentParser();p.add_argument('--lower',type=int,default=Q)
    p.add_argument('--upper',type=int,default=U)
    p.add_argument('--prefix',type=int,default=0)
    p.add_argument('--large',action='store_true');a=p.parse_args()
    counts=Counter();groups={};large_by=Counter()
    for r,q,n,how in decisions(a.lower,a.upper,a.prefix,a.large):
        if how=='large':large_by[n]+=1
        counts[how]+=1
        groups.setdefault(how,set()).add(n)
    result=dict(rows=counts,cofactors={k:len(v) for k,v in groups.items()})
    if (a.lower,a.upper,a.prefix)==(Q,U,0):
        assert result==dict(rows={'cofactor':66,'row':5,'unpriced':15190},
                            cofactors={'cofactor':52,'row':5,'unpriced':1992})
    if (a.lower,a.upper,a.prefix)==(Q,U,997) and not a.large:
        assert result==dict(rows={'cofactor':66,'row':5,'joint':453,'unpriced':14737},
                            cofactors={'cofactor':52,'row':5,'joint':342,'unpriced':1823})
    if a.large:
        result['deterministic_large_by_cofactor']=large_by
        if (a.lower,a.upper,a.prefix)==(Q,U,997):
            assert result==dict(rows={'cofactor':66,'row':5,'joint':446,'large':172,'unpriced':14572},
                                cofactors={'cofactor':52,'row':5,'joint':342,'large':2,'unpriced':1823},
                                deterministic_large_by_cofactor={1:142,5:30})
    print(json.dumps(result,sort_keys=True))

if __name__=='__main__':main()
