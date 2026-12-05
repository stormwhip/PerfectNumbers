"""Exact ManyTargets variant: reserve compulsory demand not owned by each anonymous row."""
from fractions import Fraction
from math import prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Scope import E,O,R
from Roles import peeled
import ManyTargets as V


def cost(rows,targets,hints=(),*,details=False):
    assert details and __debug__
    X,out,D=E.state(rows);cap=R.B//X;ext=cap//D
    gaps=[rows[p]-R.C.valuation(out,p) for p in targets]
    assert len(set(targets))==len(targets) and min(targets)>cap.bit_length()+1 and min(gaps)>=0
    has=any(e%2 for e in rows.values());degree=2*len(targets)
    owners={r:R.C.valuation(D,r) for r in set(O.primes(3000))|set(hints) if D%r==0}
    assert all(O.owner_registry()(r) for r in owners)
    blocks=peeled(rows,D,owners)
    if blocks is None:return V.cost(rows,targets,hints,details=True)
    largest=max((z for _,_,z in blocks),default=1)
    assert D%largest==0
    anon=cap//(D//largest)
    regular={};special={}
    for r,c in owners.items():
        for e in range(c,cap.bit_length()+1):
            if r**(e-c)>ext:break
            if e%2 and (has or r%4!=1 or e%4!=1):continue
            x=V.ratio(r,e,targets,gaps,rows,out)
            if x is None:continue
            bank=special if e%2 else regular
            bank[r]=min(bank.get(r,x),x)
        if r not in regular:return None
    excluded=set(rows)|set(owners);loss={};nl=Fraction(1)
    for eu in ((False,) if has else (False,True)):
        lo,step=(5,4) if eu else (2,2)
        small={e:V.small_rows(targets,gaps,e,anon) for e in range(lo,degree,step)}
        high=set().union(*(V.high(p,g,anon,degree,eu) for p,g in zip(targets,gaps)))
        for r in (high|set().union(*small.values()))-excluded:
            if eu and r%4!=1:continue
            c=R.C.valuation(D,r)
            room=min(anon,cap//(D//r**c))
            for e in range(lo,room.bit_length()+1,step):
                if r**e>room:break
                if e<degree and r not in small[e]:continue
                if e>=degree and r not in high:continue
                v=V.ratio(r,e,targets,gaps,rows,out)
                if v is None or v>=1:continue
                if eu:nl=max(nl,1/v)
                else:loss[r]=max(loss.get(r,1),1/v)
    Y=prod(p**g for p,g in zip(targets,gaps))
    raw=Fraction(X*Y**2)*prod(regular.values())/prod(loss.values())
    worst=max([nl,*[regular[r]/s for r,s in special.items()]])
    return raw,worst,regular,loss,gaps
