"""Combine the least-extra-prime label with the exact 3-adic return budget."""
from fractions import Fraction
from math import gcd,isqrt,prod
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H1FractionalCarrier import CAP,F,S,R,state,load,discount,prepaid_ratio,tree,divisors,sieve,strip,components,cyclo


def iroot(x,k):
    y=1<<((x.bit_length()+k-1)//k)
    while True:
        z=((k-1)*y+x//y**(k-1))//k
        if z>=y:
            assert y**k<=x<(y+1)**k
            return y
        y=z


def run():
    assert __debug__
    road=load('H1PositiveRoadblocksReceipt.json'); frac=load('H1FractionalCarrierReceipt.json'); par=load('H1LeastPrimeAbundanceReceipt.json')
    assert all(z['scope']==[18,1] for z in (road,frac,par)) and F[S]==1 and S%4==1
    root=tree(sieve(CAP)); ps=sieve(max(r[1] for r in road['bounds'])); orig=load('H1F18Receipt.json'); bans=set(orig['conditional_bans'])
    thresholds=(101,199,401,809,1201,1601,1999,4001,8009,16001)
    assert max(thresholds)<=max(r[1] for r in road['bounds'])<=CAP
    plans={L:(max(t for t in range(12) if CAP**(12-t)>=L**12),tuple(q for q in ps if q<L and q%3==1 and q not in set(F)|bans)) for L in thresholds}
    old={e:set(qs) for e,qs in par['excluded']}; live=set(frac['survivors']); checked=0; closed=[]; residual=[]; global_cuts=[]
    for e,L,n,*_ in road['bounds']:
        if e not in live:continue
        assert e>=6 and e%2==0 and e in orig['v3_open']
        fixed={**F,3:e}; X,out,D=state(fixed); gap=e-R.C.valuation(out,3); assert gap>=0
        named=tuple(divisors(D,root)); assert len(named)==len(set(named)) and set(named).isdisjoint({*fixed,2,*bans})
        ex={q:R.C.valuation(D,q) for q in named}; known=prod(q**(c+c%2) for q,c in ex.items())
        rough=strip(D,named); assert gcd(rough,root[0])==1 and rough*prod(q**c for q,c in ex.items())==D
        blocks=components([strip(a,(*fixed,2,*named)) for q,h in fixed.items() for a in cyclo(q,h+1)])
        assert prod(blocks)==rough
        rough*= (CAP+1)**sum(isqrt(a)**2!=a for a in blocks)
        opts=[q for q in ps if 2<q<L and q not in fixed and q not in ex and q not in bans]
        skipped=old.get(e,set()); assert len(opts)==n and skipped<=set(opts)
        labels=[q for q in opts if q not in skipped]; checked+=len(labels)
        # Under a least-extra label q, every other unpriced emitter below
        # the return threshold is at least q. Suffix products give their
        # total discounts. The particular q itself must be ordinary present.
        removed=set(); witnesses=[]
        for M,(b,eligible) in plans.items():
            w=Fraction(b,12); b,k=w.numerator,w.denominator
            assert CAP**(k-b)>=M**k
            ds={p:discount(p,M) for p in eligible if p not in ex}
            base=prod((prepaid_ratio(p,M,c) for p,c in ex.items() if p%3==1),start=Fraction(1))
            A=X*known*M**(2*gap)*iroot(rough**b,k); B=R.B
            suffix=Fraction(1); it=iter(reversed(ds)); p=next(it,None)
            for q in reversed(labels):
                while p is not None and p>q:
                    suffix*=ds[p]; p=next(it,None)
                if q in removed:continue
                correction=q*q*(prepaid_ratio(q,M,2) if q%3==1 else 1)
                d=base*suffix*correction
                if A*d.numerator>B*d.denominator:removed.add(q)
            witnesses.append([M,len(removed)])
        if removed:closed.append([e,sorted(removed)])
        if len(removed)==len(labels):global_cuts.append(e)
        residual.append([e,len(labels)-len(removed),witnesses])
    assert checked==par['remaining'] and sum(r[1] for r in residual)+sum(len(v) for _,v in closed)==checked
    return dict(scope=[18,1],positive_only=True,prior=checked,excluded=closed,closed_heights=global_cuts,
                remaining=sum(r[1] for r in residual),heights=residual)


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:assert z==load('H1LeastPrimeReturnsReceipt.json')
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
