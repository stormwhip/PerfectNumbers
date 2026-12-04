"""Cheap integer Lagrange abundance bound for scaled T/19/5 discount rows.

Unlike the full Pareto table, each run keeps only the minimum score at a
return state. Rounded-up penalties are never used; all bounds are exact.
"""
from fractions import Fraction
from math import gcd, isqrt, prod
from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))


def factor(p,rate):
    """An exact multiplier (1+1/p)^rate; rate is a nonnegative integer."""
    assert p>=2 and 0<=rate<=64
    return Fraction((p+1)**rate,p**rate)


def reserve_release(x,y,rate):
    """Multiply the minimized numerator by (y/(2x))^rate after DP."""
    assert 0<y<=2*x and 0<=rate<=64
    return Fraction(y,2*x)**rate


from H1Zero14 import run as parent
from H1ZeroScaled import census
from H1ZeroMarket import P,T,Q,B,sig_mod,max_power,small_data


def prepare(e,L,bases,rt,guard=None):
    fixed={**P.F,5:e}; X,Y,D=P.state(fixed)
    assert D%3 and Y%3
    qs=tuple(fixed); gaps=tuple(fixed[q]-P.val(Y,q) for q in qs)
    at=tuple(qs.index(q) for q in (T,Q,5))
    assert min(gaps)>=0 and gaps[at[0]]<=17 and gaps[at[1]]<=29
    powr=tuple(tuple(q**(4*i) for i in range(gaps[j]+1)) for q,j in zip((T,Q,L),at))
    den=lambda v:prod(p[v[j]] for p,j in zip(powr,at))
    known=tuple(P.divisors(D,rt))+{10:(12207031,),12:(305175781,)}.get(e,())
    assert len(known)==len(set(known)) and all(P.O.owner_registry()(p) and D%p==0 and p not in fixed for p in known)
    parity={p:(lambda a:a+a%2)(P.val(D,p)) for p in known}
    mand={**fixed,**parity}
    x=prod(p**u for p,u in mand.items()); y=prod(P.R.C.sigma(p,u) for p,u in mand.items())
    rough=P.strip(D,known)
    blocks=P.components([P.strip(c,(2,*fixed,*known)) for p,h in fixed.items() for c in P.cyclo(p,h+1)])
    assert prod(blocks)==rough and gcd(rt[0],rough)==1
    U=B//(x*rough*(P.CAP+1)**sum(isqrt(v)**2!=v for v in blocks))
    if not U or y>2*x:return None
    mods=tuple(q**(a+1) for q,a in zip(qs,gaps))
    cols=[]
    for p in sorted(set(known)|(bases-fixed.keys()-{3})):
        must=p in parity
        h=parity.get(p,2); w=p**h
        lim=U*w if must else (U if D%p else B//X)
        col={}
        while w<=lim:
            if sig_mod(p,h,3):
                z=tuple(sig_mod(p,h,m) for m in mods)
                if all(z):
                    v=tuple(P.val(a,q) for a,q in zip(z,qs))
                    if must or (w*w<den(v) and y*P.R.C.sigma(p,h)<=2*x*w):
                        if v not in col and (guard is None or guard(fixed,p,h,rt)):
                            col[v]=w
            h+=2; w*=p*p
        if must or col:cols.append((p,must,col))
    return X*X*den(gaps),x,y,gaps,den,cols


def nested_min(prepared,rate,limit=1_000_000):
    if prepared is None:return None
    fixed,x,y,gaps,den,cols=prepared
    dp={(0,)*len(gaps):Fraction(1)}; work=0
    for p,must,col in cols:
        f=Fraction(1) if must else factor(p,rate)
        opts=[]
        for v,w in col.items():
            price=w*w*f
            # Rows discarded here couldn't be necessary for a lower bound:
            # omission contributes factor 1 and frees nonnegative capacity.
            if must or price<den(v):opts.append((v,price))
        nxt={} if must else dp.copy()
        for a,k in dp.items():
            for b,w in opts:
                work+=1
                if work>limit:return False
                v=tuple(i+j for i,j in zip(a,b))
                if any(i>j for i,j in zip(v,gaps)):continue
                z=k*w
                if v not in nxt or z<nxt[v]:nxt[v]=z
        dp=nxt
    if not dp:return None
    return fixed*reserve_release(x,y,rate)*min(z/den(v) for v,z in dp.items())


def run(es=(28,26),L=1_048_576,rates=(0,16,32,64),guard=None):
    assert __debug__
    old=parent()['remaining']
    assert es and len(es)<=8 and len(es)==len(set(es)) and set(es)<=set(old)
    outer=P.outer_capacity(); C=max_power(max_power(outer,3)+1,5)
    pool,diag=census(outer,17,29,C,L)
    if pool is None:return dict(scope=[18,1,0],complete=False,diagnostic=diag)
    _,rt=small_data()
    ans=[]
    for e in es:
        prepared=prepare(e,L,pool,rt,guard)
        vals=[(r,nested_min(prepared,r)) for r in rates]
        if vals[0][1] is None:
            ans.append(dict(v5=e,closed=True,reason='mandatory'))
            continue
        exact=[(r,v) for r,v in vals if v is not False and v is not None]
        if not exact:
            ans.append(dict(v5=e,closed=False,reason='bounded DP'))
            continue
        r,best=max(exact,key=lambda p:p[1])
        fmt=lambda f:(len(str(f.numerator//f.denominator))-1)//2
        ans.append(dict(v5=e,closed=best>B*B,rate=r,floor=fmt(best),alternatives=[(r,fmt(v)) for r,v in exact]))
    return dict(scope=[18,1,0],complete=True,parent=old,diagnostic=diag,cutoff=L,rows=ans,
                remaining=sorted(set(old)-{r['v5'] for r in ans if r['closed']}))


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('e',type=int,nargs='*');a.add_argument('--cutoff',type=int,default=1_048_576)
    x=a.parse_args(); print(json.dumps(run(tuple(x.e) or (28,26),x.cutoff),sort_keys=True,separators=(',',':')))
