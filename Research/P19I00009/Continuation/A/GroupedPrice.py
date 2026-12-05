"""Bound exact simultaneous return discounts with a grouped rational DP."""
from fractions import Fraction
from math import prod


def lower(T,rows,targets,hints,max_states=300_000):
    # Called under the caller's certified row enumeration and admissibility gates.
    X,S,D=T.state(rows);assert any(e%2 for e in rows.values())
    assert all(q not in rows for q in hints)
    mandatory={q for q in set(T.O.primes(3000))|set(hints) if D%q==0}
    cand={};old=T.ratio
    def record(q,e,ts,gs,rs,out):
        v=old(q,e,ts,gs,rs,out)
        if v is not None and (q in mandatory or v<1):
            z=T.R.C.sigma(q,e);w=tuple(T.R.C.valuation(z,r) for r in ts)
            d=cand.setdefault(q,{});d[w]=min(d.get(w,v),v)
        return v
    T.ratio=record
    try:z=T.cost(rows,targets,hints=hints,details=True)
    finally:T.ratio=old
    if z is None:return None,dict(reason='no ordinary mandatory owner')
    _,_,own,loss,gs=z;assert set(own)==mandatory and set(cand)==mandatory|set(loss)
    zero=tuple(0 for _ in gs);dp={zero:Fraction(1)};count=0
    for q,opts in sorted(cand.items(),key=lambda t:(t[0] not in mandatory,len(t[1]),t[0])):
        nondom={b:v for b,v in opts.items() if not any(a!=b and u<=v and all(i<=j for i,j in zip(a,b)) for a,u in opts.items())}
        nxt={} if q in mandatory else dp.copy()
        for b,v in nondom.items():
            for a,u in dp.items():
                w=tuple(i+j for i,j in zip(a,b))
                if any(i>j for i,j in zip(w,gs)):continue
                x=u*v
                if x<nxt.get(w,x+1):nxt[w]=x
        count=max(count,len(nxt))
        if count>max_states:raise ValueError('grouped price DP state guard')
        dp=nxt
        if not dp:return None,dict(reason='incompatible owner returns',peak=count)
    # Any omitted factor with ratio >=1 can only make the real product larger.
    v=X*prod(q**(2*g) for q,g in zip(targets,gs))*min(dp.values())
    return v,dict(owners=len(mandatory),anonymous=len(loss),states=len(dp),peak=count)
