"""Exact h34 giant-square/P-square/q-octic captive closure."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from H34Square import scope,branch,P,Q,R,O,E,C,cost,accepts
from Low70 import F
from Roles import known
from Mixed60 import abund
from Scope import registry

OCT=(3,7,21621577,3531409562053,3,18253,3587092867253703308779,20987761536210787157316952758752753941)
SQ=(3,43,15486283,4177318477,198279518447897581,266207261627410622548092806268750524197)


def run():
    assert __debug__;r=scope();old=O.owner_registry();g=registry(tuple(HERE/x for x in ('H48PhiNinePrimes.json','H48Q8SquarePrime.json')))
    O.owner_registry=lambda:lambda p:old(p) or g(p)
    a,t,n=branch(r,2);q=max(F[2]);b=a|{q:8};_,o,d=E.state(b);v=OCT[-1];ax=E.split(b,v)
    assert q==40043070799 and 8 in E.split(a,q) and R.C.valuation(d,v)==1 and ax==[1,2,4,5,6,8,9]
    assert prod(OCT)==R.C.sigma(q,8) and prod(SQ)==R.C.sigma(v,2) and all(O.owner_registry()(p) for p in (*OCT,*SQ))
    s=[12,34,Q,2,P,2,q,8];out=[];a0,a1=C.V.cost,C.V.fermat;C.V.cost=cost;C.V.fermat=accepts
    try:
        for e in ax:
            z=b|{v:e};_,o,d=E.state(z);ts=tuple(y for y in (*t,q,v) if z[y]>R.C.valuation(o,y));m=known(z,d,(*n,*OCT,*(SQ if e==2 else ())))
            if e in (2,4,5,8,9):
                assert abund(z,d,m)>2;leaf=dict(why='abundance')
            else:
                raw,w,*_=cost(z,ts,m,details=True);assert raw>R.B*w
                floor=len(str(int(raw/w)))-1;assert floor=={1:2734,6:3314}[e]
                if e==1:
                    assert w==1;leaf=dict(why='fixed_euler',floor=floor)
                else:
                    y=C.output(z,ts,m);en,ps,f,_,c=C.project(y);assert not(f or y['interior'] or y['named_open'] or any(en) or any(ps) or c)
                    leaf=dict(why='zero_roles',floor=floor)
            out.append(dict(scope=s+[v,e],closed=True,**leaf))
    finally:C.V.cost,C.V.fermat=a0,a1
    return dict(scope=s,owner=v,axis=ax,remaining=[],leaves=out,closed=True)

if __name__=='__main__':
    a=ArgumentParser(description=__doc__);a.add_argument('--check',required=True,action='store_true');a.parse_args()
    print(json.dumps(run(),sort_keys=True),flush=True)
