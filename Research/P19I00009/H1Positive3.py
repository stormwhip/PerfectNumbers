"""Screen the full positive-v3 h1 spectrum by certified sigma support."""
from math import gcd,isqrt,prod
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H1CycloRough import CAP,components,cyclo,divisors,tree,sieve,strip,load
from H1F18 import F,O,R,run as parent,state


def run():
    assert __debug__
    z=parent(); assert z==load('H1F18Receipt.json') and z['v3_open'][0]==0
    heights=z['v3_open'][1:]; assert heights==sorted(set(heights)) and all(e>=6 and e%2==0 for e in heights)
    reg=O.owner_registry(); root=tree(sieve(CAP)); bans=prod(z['conditional_bans'])
    cuts=[]; live=[]
    for e in heights:
        fixed={**F,3:e}; X,out,D=state(fixed)
        support=tuple(divisors(D,root)); assert len(support)==len(set(support))
        assert all(p>2 and p not in fixed and reg(p) for p in support) and gcd(strip(D,support),root[0])==1
        val={p:R.C.valuation(D,p) for p in support}
        if gcd(D,bans)>1:cuts.append([e,'absent_owner']);continue
        # Fixed Euler S, all owners from D must have positive even valuations.
        minimum={p:c+c%2 for p,c in val.items()}
        rows={**fixed,**minimum}
        if prod(R.C.sigma(p,a) for p,a in rows.items())>2*prod(p**a for p,a in rows.items()):
            cuts.append([e,'abundance']);continue
        rough=components([strip(a,(*fixed,2,*support)) for p,h in fixed.items() for a in cyclo(p,h+1)])
        assert prod(rough)==strip(D,support)
        debt=sum(isqrt(a)**2!=a for a in rough)
        reserve=prod(p for p,c in val.items() if c%2)*(CAP+1)**debt
        cost=X*D*reserve
        if cost>R.B:cuts.append([e,'parity_mass']);continue
        room=R.B//cost
        debtvec=tuple(h-R.C.valuation(out,p) for p,h in fixed.items()); assert min(debtvec)>=0
        guards=tuple(p**(d+1) for p,d in zip(fixed,debtvec))
        dist={tuple(0 for p in fixed):1}
        for p,v in sorted(minimum.items(),reverse=True):
            col={}; extra=1
            while extra<=room:
                sig=R.C.sigma(p,v)
                if gcd(sig,bans)==1 and all(sig%g for g in guards):
                    col.setdefault(tuple(R.C.valuation(sig,q) for q in fixed),extra)
                extra*=p*p; v+=2
            nxt={}
            for a,m in col.items():
                for b,n in dist.items():
                    w=tuple(i+j for i,j in zip(a,b)); mn=m*n
                    if mn<=room and all(i<=j for i,j in zip(w,debtvec)) and mn<nxt.get(w,room+1):nxt[w]=mn
            dist=nxt
            if not dist:break
        if not dist:cuts.append([e,'joint_capacity']);continue
        live.append([e,len(str(cost*min(dist.values())))-1,len(dist)])
    assert sorted([e for e,*_ in live]+[e for e,*_ in cuts])==heights
    return dict(scope=[18,1],v3_positive_only=True,prior=len(heights),excluded=cuts,survivors=live,remaining=len(live))


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:assert z==load('H1Positive3Receipt.json')
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
