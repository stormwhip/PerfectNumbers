"""Typed support and exact terminal covers below the remaining h42 double square."""
import sys,json
from math import prod
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import H42OrdinaryResidual as K

def setup():
    K.H.setup();r=K.seed(42);p=K.H.F.P;s=[12,42];h=K.H.F.HINTS
    for fs in [(3,7,31,1747,124021,58777774029199),(3,19,127,139,439,679219,11514856938241)]:
        assert 2 in K.H.F.E.split(r,p) and K.H.F.R.C.sigma(p,2)==prod(fs) and all(K.H.O.owner_registry()(q) for q in fs);r[p]=2;s += [p,2];h=(*h,*fs);p=fs[-1]
    return r,s,h,p


def check():
    r,s,h,p=setup();ax=K.Z.exact_split(r,p,K.H.F.E.split(r,p));cut=[e for e in ax['spectrum'] if e>=17];kids=[K.Z.close_leaf({**r,p:e},s+[p,e],h) for e in cut]
    fs=(5,41,80911,913460491,1160333921358277881540892096410416741);old=K.H.O.owner_registry();ec=K.H.registry((HERE/'H42DoubleFourPrime.json',));K.H.O.owner_registry=lambda:lambda x:old(x) or ec(x)
    assert K.H.F.R.C.sigma(p,4)==prod(fs) and all(K.H.O.owner_registry()(q) for q in fs);t=fs[-1];w={**r,p:4};ss=s+[p,4];sub=K.Z.exact_split(w,t,K.H.F.E.split(w,t));low=[K.Z.close_leaf({**w,t:e},ss+[t,e],(*h,*fs)) for e in sub['spectrum']];assert all(k['closed'] for k in low)
    cut.insert(0,4);kids.insert(0,dict(scope=ss,closed=True,split=sub,leaves=low));assert all(k['closed'] for k in kids)
    return dict(scope=s,split=ax,closed=cut,leaves=kids,remaining=sorted(set(ax['spectrum'])-set(cut)))

if __name__=='__main__':print(json.dumps(check()))
