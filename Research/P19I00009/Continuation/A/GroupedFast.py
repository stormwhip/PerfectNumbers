"""Exact grouped prices using mixed-radix capacity and early certificate bounds."""
from fractions import Fraction
from math import prod


def lower(T,rows,ts,hints,B,max_states=500_000):
    X,S,D=T.state(rows);assert any(e%2 for e in rows.values())
    mandatory={q for q in set(T.O.primes(3000))|set(hints) if D%q==0}
    cand={};old=T.ratio
    def record(q,e,targets,gaps,rs,out):
        v=old(q,e,targets,gaps,rs,out)
        if v is not None and (q in mandatory or v<1):
            z=T.R.C.sigma(q,e);w=tuple(T.R.C.valuation(z,r) for r in targets)
            d=cand.setdefault(q,{});d[w]=min(d.get(w,v),v)
        return v
    T.ratio=record
    try:z=T.cost(rows,ts,hints=hints,details=True)
    finally:T.ratio=old
    if z is None:return None,dict(reason='no ordinary mandatory owner')
    raw,_,own,loss,gs=z;assert set(own)==mandatory and set(cand)==mandatory|set(loss)
    if raw>B:return raw,dict(ordinary_raw=True)
    records=[]
    unit=[];m=1
    for g in gs:
        unit.append(m);m*=g+1
    for q,J in cand.items():
        f={b:v for b,v in J.items() if not any(a!=b and u<=v and all(i<=j for i,j in zip(a,b)) for a,u in J.items())}
        opts=[(sum(u*x for u,x in zip(unit,b)),v,[(u,g+1,g-x) for u,g,x in zip(unit,gs,b) if x]) for b,v in f.items()]
        if q not in mandatory:opts.append((0,Fraction(1),[]))
        lo=min(v for _,v,_ in opts); records.append((q,lo,opts))
    # Mandatory groups first, then the strongest nominal anonymous discounts.
    records.sort(key=lambda s:(s[0] not in mandatory,s[1] if s[0] not in mandatory else len(s[2]),s[0]))
    Y=X*prod(q**(2*g) for q,g in zip(ts,gs)); bound=Y*prod(lo for q,lo,opts in records)
    dp={0:Fraction(1)}; peak=1;checked=0;LB=bound
    for q,lo,options in records:
        nxt={}
        for offset,v,digits in options:
            for a,u in dp.items():
                if any(a//s%base>limit for s,base,limit in digits):continue
                ret=a+offset
                if ret in nxt:
                    w=nxt[ret]
                    # Cross-multiply first to avoid gcd reductions on losses.
                    if u.numerator*v.numerator*w.denominator>=w.numerator*u.denominator*v.denominator:continue
                nxt[ret]=u*v
        if not nxt:return None,dict(reason='incompatible owner returns',peak=peak)
        peak=max(peak,len(nxt));checked+=1
        if peak>max_states:raise ValueError('grouped fast state guard')
        bound/=lo
        LB=bound*min(nxt.values())
        if LB>B:return LB,dict(owners=len(own),anonymous=len(loss),peak=peak,processed=checked,early=checked<len(records))
        dp=nxt
    return LB,dict(owners=len(own),anonymous=len(loss),peak=peak,processed=checked,early=False)
