"""Proof-grade joint squared return pricing with ramified receiver 19.

Uses the historical exact-state and prime registry helpers, but enumerates
large-exponent risk bases with an explicit LTE length multiplier.  The old
backend excludes targets below the affordable length.
"""
from functools import cache
from fractions import Fraction as F
from itertools import product
from math import prod
from pathlib import Path
import sys

H = Path(__file__).resolve().parent
sys.path[:0]=[str(H),str(H.parent/'Dec04Frontier2400/Root1930/LeadCells')]
from InertEuler import BOUND, ANCHOR, SECOND, T, arithmetic, scope, sigma, vp
from InertEuler import length_cap, prime64, load_registry, R1930, PrimeRegistry
from ManyTargets import small_rows, root, lift, possible, fermat, O, R
from H6LocalBans import run as h6_bans


@cache
def high(p,g,cap,degree,euler):
    assert 19<=p and 2<=degree<=12
    lim=length_cap(cap)
    ans=set()
    # For ord=1 LTE gives k=v_p(h+1). An odd base in this
    # class is >=2p+1, so it cannot realize a unilateral discount.
    pk=p; k=1
    while pk<=lim and k<=g:
        assert (2*p+1)**(pk-1)>=p**(degree*k)
        k+=1;pk*=p
    for d in range(2,min(lim,p-1)+1):
        if (p-1)%d or (d%4==0 if euler else d%2==0):continue
        pk=1
        for k in range(g):
            m=d*pk
            if m>lim:break
            # Minimum length divisible by d*p^k. Additional multiples of p
            # are allowed in this relaxation, which only lowers h0.
            residue,step=((1,2) if not euler else (1,2) if d%2==0 else (2,4))
            mult=(degree+m)//m
            mult+= (residue-mult)%step
            h0=m*mult-1
            assert h0>=degree and (h0%4==1 if euler else h0%2==0)
            if h0+1<=lim:
                if k:
                    # For s=j-k>=1: h0*s >= degree*(s+k), so any
                    # discount at depth j forces the least residue modulo p^s.
                    assert h0>=degree*(k+1)
                rmax=root(cap,h0)
                for s in range(1,g-k+1):
                    rr=lift(p,d,s)
                    if min(rr)>rmax:break
                    up=min(rmax,root(p**(degree*(s+k))-1,h0))
                    ans.update(r for r in rr if r<=up and possible(r,()) and fermat(r))
            pk*=p
    return frozenset(ans)


def priced(rows, ts, owners, registry, use_h6_bans=False):
    assert len(set(ts))==len(ts) and 1<=len(ts)<=6 and all(p in rows and p>=19 for p in ts)
    assert len(set(owners))==len(owners) and all(registry(p) for p in set(rows)|set(owners))
    data=arithmetic(rows)
    if data is None:return BOUND+1, 'exact-state contradiction'
    X,blocks,out,D,eu=data; cap=BOUND//X; ext=cap//D; lim=length_cap(cap)
    gaps={p:a-vp(out,p) for p,a in rows.items()}; gs=[gaps[p] for p in ts]
    assert all(g>0 for g in gs)
    has=bool(eu); degree=2*len(ts); Y=prod(p**g for p,g in zip(ts,gs))
    if use_h6_bans:
        assert rows[T]==2 and rows[SECOND[2]]==6 and h6_bans()['whole_h6_forbids']==5
        if 5 in rows or out%5==0 or (7 in rows or out%7==0) and out%27==0:
            return BOUND+1,'local abundance contradiction'

    @cache
    def net(r,e):
        z=sigma(r,e)
        if any(vp(z,p)>g for p,g in gaps.items()):return None
        if use_h6_bans and (r==5 or z%5==0 or (r==7 or (out*z)%7==0) and (out*z)%27==0):return None
        M=prod(p**vp(z,p) for p in ts)
        return F(r**e,M*M)

    # Charge every named owner as ordinary first, then replace exactly one
    # ordinary charge for a possible named Euler, rather than paying it twice.
    os={r:vp(D,r) for r in set(O.primes(3000))|set(owners) if D%r==0}
    assert set(owners)<=os.keys()
    ords={}; named={}
    for r,c in os.items():
        pretrained=r**c
        for e in range(c,lim):
            if r**e>ext*pretrained:break
            if e%2 and (has or r%4!=1 or e%4!=1):continue
            v=net(r,e)
            if v is None:continue
            book=named if e%2 else ords
            book[r]=min(v,book.get(r,v))
    missing=os.keys()-ords.keys()
    if has and missing or len(missing)>1 or any(r not in named for r in missing):
        return BOUND+1,'no admissible owner role'

    losses={}; nonlinear=F(1); exclude=set(rows)|os.keys()
    for is_eu in ([False] if has or missing else [False,True]):
        start,step=(5,4) if is_eu else (2,2)
        low={h:small_rows(ts,gs,h,cap) for h in range(start,degree,step)}
        high_r=set().union(*(high(p,g,cap,degree,is_eu) for p,g in zip(ts,gs)))
        for r in (high_r|set().union(*low.values()))-exclude:
            if is_eu and r%4!=1:continue
            for e in range(start,lim,step):
                if r**e>cap:break
                if e<degree and r not in low[e]:continue
                v=net(r,e)
                if v is None or v>=1:continue
                if is_eu:nonlinear=max(nonlinear,1/v)
                else:losses[r]=max(losses.get(r,1),1/v)
    raw=F(X*Y*Y)*prod(ords.values())/prod(losses.values())
    if missing:
        return raw*named[next(iter(missing))],'mandatory named Euler'
    if has:return raw,'fixed Euler'
    named_refund=max([1,*(ords[r]/v for r,v in named.items())])

    # Unnamed linear Euler. If internal, its complement in one exact
    # source has a forced positive residue mod 4M. If exterior, allow
    # refund for at most the one actual owner which emitted q.
    linear=F(1); top=max([1,*ords.values()]); prefix=tuple(tuple(p**j for j in range(g+1)) for p,g in zip(ts,gs))
    for powers in product(*prefix):
        M=prod(powers); q0=max(3,2*M-1); solo=F(M*M,q0)
        if solo<=linear:continue
        mod=4*M; res=2*M-1
        if any(q0*((z*res)%mod or mod)<=z for z in blocks):linear=max(linear,solo)
        if q0<=ext and 2*X*q0*q0<3*BOUND:
            linear=max(linear,min(solo,F(3*M*Y,2*q0*q0)*top))
    ref=max(named_refund,nonlinear,linear)
    return raw/ref, max((named_refund,'named'),(nonlinear,'nonlinear'),(linear,'linear'))[1]
