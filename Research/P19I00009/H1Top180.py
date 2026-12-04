"""Joint return-cost screen of all 123 least-extra-prime labels at v3=180."""
from bisect import bisect_left
from fractions import Fraction
from math import gcd,isqrt,prod
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H1Top192 import CAP,F,S,R,state,load,discount,tree,divisors,sieve,strip,components,cyclo,iroot


def run():
    assert __debug__
    z=project(180)
    assert z['prior']==123
    return z


def project(e):
    orig,road,ab,ret=(load(n+'Receipt.json') for n in ('H1F18','H1PositiveRoadblocks','H1LeastPrimeAbundance','H1LeastPrimeReturns'))
    assert all(z['scope']==[18,1] for z in (orig,road,ab,ret)) and F[S]==1 and S%4==1 and e in orig['v3_open']
    assert e>=6 and e%2==0
    bound,=(a for a in road['bounds'] if a[0]==e)
    _,L,n,*_=bound; expected,=tuple(n for h,n,*_ in ret['heights'] if h==e)
    assert L<CAP
    Dps=sieve(CAP); root=tree(Dps); small=Dps[:bisect_left(Dps,L)]; bans=set(orig['conditional_bans']); bprod=prod(bans)
    fixed={**F,3:e}; X,out,D=state(fixed); named=tuple(divisors(D,root)); vals={p:R.C.valuation(D,p) for p in named}
    assert len(vals)==len(named) and set(vals).isdisjoint({*fixed,2,*bans})
    opts=[q for q in small if 2<q and q not in fixed and q not in vals and q not in bans]; assert len(opts)==n
    old=set(dict(ab['excluded']).get(e,())); dead=set(dict(ret['excluded']).get(e,()));assert old.isdisjoint(dead) and old|dead<=set(opts)
    labels=[q for q in opts if q not in old|dead];assert len(labels)==expected
    rough=strip(D,named); assert gcd(rough,root[0])==1 and rough*prod(p**v for p,v in vals.items())==D
    blocks=components([strip(a,(*fixed,2,*named)) for p,h in fixed.items() for a in cyclo(p,h+1)])
    assert prod(blocks)==rough
    rough*=(CAP+1)**sum(isqrt(a)**2!=a for a in blocks)
    debt=tuple(h-R.C.valuation(out,p) for p,h in fixed.items()); assert min(debt)>=0
    i3=tuple(fixed).index(3); guards=tuple(p**(d+1) for p,d in zip(fixed,debt))
    pay={p:v+v%2 for p,v in vals.items()}; mass=X*prod(p**v for p,v in pay.items())
    thresholds=(401,809,1201,1601,1999,3001,4001,6007,8009,12007,16001)
    plans=[]
    for M in thresholds:
        w=Fraction(max(b for b in range(24) if CAP**(24-b)>=M**24),24)
        assert M<CAP and CAP**(w.denominator-w.numerator)>=M**w.denominator
        ds={p:discount(p,M) for p in Dps[:bisect_left(Dps,M)] if p%3==1 and p not in vals and p not in fixed and p not in bans}
        plans.append((M,M**(2*debt[i3])*iroot(rough**w.numerator,w.denominator),ds))
    result=[]
    for q in labels:
        assert D%q
        size=mass*q*q; cols={}; local_bans=bprod*prod(p for p in small[:bisect_left(small,q)] if p>2 and p not in fixed and p not in vals)
        for p,h in {**pay,q:2}.items():
            col={}; x=1
            while size*x<=R.B:
                z=R.C.sigma(p,h)
                if gcd(z,local_bans)==1 and all(z%m for m in guards):
                    v=tuple(R.C.valuation(z,r) for r in fixed)
                    col.setdefault(v,x)
                h+=2; x*=p*p
            cols[p]=col
        dp={tuple(0 for p in fixed):1}
        for p in sorted(cols,reverse=True):
            nxt={}
            for a,x in dp.items():
                for b,y in cols[p].items():
                    t=tuple(i+j for i,j in zip(a,b)); cost=x*y
                    if size*cost<=R.B and all(i<=j for i,j in zip(t,debt)) and cost<nxt.get(t,R.B+1):nxt[t]=cost
            dp=nxt
            if not dp:break
        if not dp:result.append([q,0,0]);continue
        for M,u,ds in plans:
            shared=prod((x for p,x in ds.items() if p>q),start=Fraction(1))*u*size
            if all(shared*x>R.B*M**(2*a[i3]) for a,x in dp.items()):
                result.append([q,M,len(dp)]);break
        else:result.append([q,-1,len(dp)])
    assert [q for q,*_ in result]==labels
    return dict(scope=[18,1,e],prior=len(labels),results=result,remaining=[q for q,M,z in result if M<0])


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:assert z==load('H1Top180Receipt.json')
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
