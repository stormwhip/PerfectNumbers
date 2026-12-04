"""Exact cheap small-prime valuations under a fixed h42 Euler component."""
import json,sys
from pathlib import Path
from fractions import Fraction
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H42Nested import P,Q4,SRC,BASE,EXTRA,SIG,FACT,run,seed,E,R
from Roles import known

V=R.C.valuation
HINTS=(*FACT,*EXTRA,51551,Q4,*(p for fs in (*BASE.values(),*SIG.values()) for p in fs))


def promote(rows):
    fixed={};assert sum(e%2 for e in rows.values())==1
    for _ in range(16):
        X,out,D=E.state(rows)
        ns=known(rows,D,HINTS)
        heights={p:V(D,p)+V(D,p)%2 for p in ns}
        sig=lambda p,h:Fraction(R.C.sigma(p,h),p**h)
        lower=Fraction(out,X)*prod(sig(p,h) for p,h in heights.items())
        if lower>2:return dict(closed=True,fixed=fixed,abundance_gap=lower.numerator-2*lower.denominator)
        new={p:h for p,h in heights.items() if lower*sig(p,h+2)>2*sig(p,h)}
        if not new:return dict(closed=False,fixed=fixed,rows=rows,known=ns)
        # Each forced equality is proved from a necessary lower bound before
        # any simultaneous promotion, hence combining them is sound.
        for p,h in new.items():
            assert p not in rows and p not in fixed
            if h not in E.split(rows,p):return dict(closed=True,fixed=fixed,reason='forced_height_conflict')
            rows={**rows,p:h};fixed[p]=h
    raise AssertionError('promotion limit')


def check():
    sp=run();out={}
    for e in (1,5,9):
        rows={**seed(42),P:e}
        a=promote(rows);o=dict(root=a)
        if e in SRC and not a['closed']:
            q=SRC[e];o['secondary']={h:promote({**rows,q:h}) for h in sp[e]['spectrum']}
        out[e]=o
    return out

if __name__=='__main__':
    data=check()
    for e,a in data.items():
        sec=a.get('secondary',{});print(json.dumps(dict(L=e,root=a['root'],secondary_closed=[h for h,z in sec.items() if z['closed']],
             forced={h:z['fixed'] for h,z in sec.items() if not z['closed'] and z['fixed']})),flush=True)
