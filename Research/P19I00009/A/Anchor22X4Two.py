"""Bounded two-height exact mandatory-owner probe for h6 anchor22/x4."""
import json
from fractions import Fraction as F
from math import prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Scope import HERE, PAIRED, V, seed, BASE
sys.path.insert(0,str(PAIRED))
from BanCost import T, admissible_ratio, theorem
C=T.R.C
OWNER=14621
HEIGHTS=(1,2)
BANS={5,7,17,23,29}


def necessary(s):
    _,st=V._seed(s,BASE);a=V._arithmetic(st)
    forced=(3,11,13,31,43,OWNER)
    assert all(BASE(p) and a.d%p==0 for p in forced)
    assert OWNER*11*31==C.sigma(47,4) and C.valuation(a.sigma,3)==1
    def minimum(candidate=None,three=2):
        fs=forced+((candidate,) if candidate else ())
        return min(F(a.sigma,a.x)*prod(F(C.sigma(p,e),p**e) for p in fs
                    for e in (three if p==3 else 1 if p==q else 2,))
                   for q in (None,*(p for p in fs if p%4==1)))
    assert minimum(three=4)>2 and all(minimum(p)>2 for p in BANS)
    return s+'exact 3 2\n'+''.join(f'ban {p}\n' for p in sorted(BANS))


def compute():
    assert __debug__ and theorem()
    s=seed(22,4);b,_=V._seed(s,BASE); s=necessary(s)
    _,st=V._seed(s,BASE);ar=V._arithmetic(st)
    live={}
    for ch in V._split(st,ar,OWNER,b):
        a=V._arithmetic(ch)
        if not a.conflict and a.x*a.d<=b and a.sigma<=2*a.x:
            live[dict(ch.exact)[OWNER]]=ch
    assert set(HEIGHTS)<=set(live)
    before,reg=T.ratio,T.O.owner_registry
    T.O.owner_registry=lambda:BASE
    def ratio(p,e,targets,gaps,rows,out):
        z=C.sigma(p,e)
        if p in BANS or any(z%q==0 for q in BANS):return None
        return admissible_ratio(p,e,targets,gaps,rows,out)
    T.ratio=ratio
    results={}
    try:
        for e in HEIGHTS:
            ch=live[e]; a=V._arithmetic(ch); rows=dict(ch.exact)
            targets=tuple(p for p,h in ch.exact if p>(b//a.x).bit_length()+1 and a.sigma%p**h)
            sig=C.sigma(OWNER,e)
            factors={1:(2,3,2437),2:(13,16445251)}[e]
            assert prod(factors)==sig and all(BASE(p) for p in factors)
            hints=tuple(p for p in factors if p>2 and a.d%p==0)
            z=T.cost(rows,targets,hints=hints)
            results[str(e)]=dict(factors_hint=hints,owner_output=sig,targets=targets,closed=z is not None and min(z[:2])>b,
                                 floors=None if z is None else [len(str(u.numerator//u.denominator))-1 for u in z[:2]])
            print('child',e,results[str(e)],file=sys.stderr,flush=True)
    finally:T.ratio,T.O.owner_registry=before,reg
    return dict(scope=[22,47,4],owner=OWNER,live=sorted(live),tested=results,whole=False)

if __name__=='__main__':print(json.dumps(compute(),sort_keys=True))
