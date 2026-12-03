"""Reject a possible least new prime by certified minimum abundancy."""
from collections import Counter
from math import prod
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H1FractionalCarrier import CAP,F,S,R,state,load,tree,divisors,sieve


def run():
    assert __debug__
    road=load('H1PositiveRoadblocksReceipt.json'); frac=load('H1FractionalCarrierReceipt.json'); par=load('H1ReturnCarrierReceipt.json')
    live=set(frac['survivors']); old={r[0] for r in road['bounds']}|set(road['unbounded'])|set(road['closed'])
    assert old==set(par['survivors'])==live|{r[0] for r in frac['excluded']}
    assert all(z['scope']==[18,1] for z in (road,frac,par)) and F[S]==1 and S%4==1
    root=tree(sieve(CAP)); ps=sieve(max(r[1] for r in road['bounds'])); bans=set(load('H1F18Receipt.json')['conditional_bans']); gone=[]; counts=Counter()
    for e,L,n,*_ in road['bounds']:
        if e not in live:continue
        fixed={**F,3:e}; X,out,D=state(fixed)
        named=tuple(divisors(D,root)); assert len(named)==len(set(named)) and set(named).isdisjoint({*fixed,2,*bans})
        ex={q:c+c%2 for q in named for c in [R.C.valuation(D,q)]}
        a=out*prod(R.C.sigma(q,h) for q,h in ex.items()); b=X*prod(q**h for q,h in ex.items())
        opts=[q for q in ps if 2<q<L and q not in fixed and q not in ex and q not in bans]
        assert len(opts)==n
        dead=[q for q in opts if a*(q*q+q+1)>2*b*q*q]
        if dead:gone.append([e,dead])
        counts['prior']+=n; counts['excluded']+=len(dead)
    return dict(scope=[18,1],positive_only=True,prior=counts['prior'],excluded=gone,excluded_count=counts['excluded'],
                remaining=counts['prior']-counts['excluded'],height_count=len(live&{r[0] for r in road['bounds']}))


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:assert z==load('H1LeastPrimeAbundanceReceipt.json')
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
