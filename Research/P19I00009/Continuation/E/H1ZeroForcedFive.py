"""Necessary low exponent and sigma debt of forced positive five-return sources."""
from math import gcd, isqrt, prod
from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1ZeroLeave import run as replay_ranks
from H1ZeroMarket import P,T,Q,B,small_data,sig_mod,max_power
from H1ZeroScaled import census
from H1ZeroLagrange import nested_min
from fractions import Fraction

SOURCES={28:(11,35671),26:(11,31,41,61,71,101,131,151,181,271,4241,31051)}
RANKED={28:{11:2400,35671:2413},26:{11:2404,31:2412,41:2402,61:2401,71:2401,101:2401,
                         131:2400,151:2400,181:2400,271:2413,4241:2401,31051:2418}}


def parity_data(e,rt):
    fixed={**P.F,5:e}; X,Y,D=P.state(fixed)
    assert Y%3 and D%3
    fs=SOURCES[e]
    assert len(fs)==len(set(fs)) and all(P.O.owner_registry()(p) and p%5==1 and p not in fixed for p in fs)
    # Every compatible h+1 is a multiple of 5. Thus all these short
    # sigma outputs are divisors of outputs of distinct actual owners.
    raw=Y//2*prod(P.R.C.sigma(p,4) for p in fs)
    if raw%3==0 or any(P.val(raw,p)>v for p,v in fixed.items()):return None
    combined=raw//gcd(raw,X)
    known=tuple(sorted(set(P.divisors(combined,rt))|set(fs)))
    assert all(P.O.owner_registry()(p) and p not in fixed and p!=3 for p in known)
    assert all(p in fs or combined%p==0 for p in known)
    m={p:(lambda u:u+u%2)(P.val(combined,p)) for p in known}
    lo={p:max(h,4) if p in fs else h for p,h in m.items()}
    ar={**fixed,**lo}
    x=prod(p**h for p,h in ar.items()); y=prod(P.R.C.sigma(p,h) for p,h in ar.items())
    if y>2*x:return None
    rough=P.strip(combined,known)
    blocks=P.components([P.strip(b,(2,*fixed,*known)) for p,h in fixed.items() for b in P.cyclo(p,h+1)] +
                        [P.strip(P.R.C.sigma(p,4),(2,*fixed,*known)) for p in fs])
    assert prod(blocks)==rough and gcd(rough,rt[0])==1
    base=x*rough*(P.CAP+1)**sum(isqrt(b)**2!=b for b in blocks)
    if base>B:return None
    return fixed,X,Y,combined,known,lo,x,y,base


def price(e,L,rt,pool):
    data=parity_data(e,rt)
    if data is None:return dict(v5=e,closed=True,reason='forced state')
    fixed,X,Y,D,known,lo,x,y,base=data
    fs=set(SOURCES[e]); U=B//base
    # Keep original deficits: explicit mandatory rows will pay their full
    # exact returns, and the short-output lower guarantees only buy caps.
    qs=tuple(fixed); gaps=tuple(fixed[p]-P.val(Y,p) for p in qs)
    ats=tuple(qs.index(p) for p in (T,Q,5))
    assert min(gaps)>=0 and gaps[ats[0]]<=17 and gaps[ats[1]]<=29
    po=tuple(tuple(p**(4*i) for i in range(gaps[k]+1)) for p,k in zip((T,Q,L),ats))
    den=lambda v:prod(p[v[k]] for p,k in zip(po,ats))
    ms=tuple(p**(g+1) for p,g in zip(qs,gaps))
    cols=[]
    for p in sorted(set(known)|(pool-fixed.keys()-{3})):
        must=p in lo
        h=lo.get(p,2); w=p**h
        lim=U*w if must else (U if D%p else B//X)
        col={}
        while w<=lim:
            if (p not in fs or h%10==4) and sig_mod(p,h,3):
                z=tuple(sig_mod(p,h,q) for q in ms)
                if all(z):
                    v=tuple(P.val(a,q) for a,q in zip(z,qs))
                    if must or (w*w<den(v) and y*P.R.C.sigma(p,h)<=2*x*w):col.setdefault(v,w)
            h+=2;w*=p*p
        if must or col:cols.append((p,must,col))
    prepared=(X*X*den(gaps),x,y,gaps,den,cols)
    val=nested_min(prepared,0,limit=2_000_000)
    if val is False:return dict(v5=e,closed=False,reason='work limit',known=len(known))
    if val is None:return dict(v5=e,closed=True,reason='empty mandatory',known=len(known))
    return dict(v5=e,closed=val>B*B,floor=(len(str(val.numerator//val.denominator))-1)//2,
                known=len(known),mandatory_floor=len(str(base))-1)


def run(es=(28,26),L=1_048_576,replay=False):
    assert __debug__ and es and len(es)==len(set(es)) and set(es)<=SOURCES.keys()
    if replay:
        z=replay_ranks(es,L)
        assert z['complete'] and z['scope']==[18,1,0]
        for leaf in z['rows']:
            e=leaf['e']; before={r['p']:r['absence_floor'] for r in leaf['rank'] if r['absence_closed']}
            assert before==RANKED[e] and set(before)==set(SOURCES[e])
    outer=P.outer_capacity(); C=max_power(max_power(outer,3)+1,5)
    pool,diag=census(outer,17,29,C,L)
    assert pool is not None and diag==dict(complete=True,terms=2272,windows=2069)
    _,rt=small_data()
    return dict(scope=[18,1,0],proved_sources={e:SOURCES[e] for e in es},rows=[price(e,L,rt,pool) for e in es])


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('e',type=int,nargs='*');a.add_argument('--replay-source',action='store_true')
    a.add_argument('--check',action='store_true')
    x=a.parse_args(); assert not x.check or not x.e
    z=run(tuple(x.e) or (28,26),replay=x.replay_source or x.check)
    if x.check:
        assert z['scope']==[18,1,0] and [(r['v5'],r['floor'],r['known'],r['mandatory_floor'],r['closed']) for r in z['rows']]==[
            (28,2406,6,1533,True),(26,2440,26,1727,True)]
        from H1Zero14 import run as parent
        old=parent()['remaining']; cut=sorted(r['v5'] for r in z['rows'] if r['closed'])
        assert set(cut)<=set(old)
        left=sorted(set(old)-set(cut)); assert left==list(range(2,26,2))
        z.update(axis='v5',parent=old,closed=cut,remaining=left)
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
