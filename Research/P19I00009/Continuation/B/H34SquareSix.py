"""Exact h34 giant-square/P-square/q-six captive closure."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from H34Square import scope,branch,P,Q,R,O,E,C,cost,accepts
from Low70 import F,K
from Roles import known
from Mixed60 import abund


def run():
    assert __debug__;a,t,n=branch(scope(),2);q=max(F[2]);ax=E.split(a,q)
    assert q==40043070799 and ax==list(range(2,39,2)) and R.C.valuation(E.state(a)[2],q)==1
    b=a|{q:6};_,o,d=E.state(b);k=K[2,6]
    assert all(O.owner_registry()(x) and R.C.sigma(q,6)%x==0 for x in k)
    v=max(k);s=[12,34,Q,2,P,2,q,6]
    assert v==243874902800824132301969276300415559788605636651 and R.C.valuation(d,v)==1 and E.split(b,v)==[2,4,6]
    a0,a1=C.V.cost,C.V.fermat;C.V.cost=cost;C.V.fermat=accepts;out=[]
    try:
        for e in (2,4,6):
            z=b|{v:e};_,o,d=E.state(z);ts=tuple(x for x in (*t,q,v) if z[x]>R.C.valuation(o,x));m=known(z,d,(*n,*k))
            if e==4:
                assert abund(z,d,m)>2;leaf=dict(why='abundance')
            else:
                raw,w,*_=cost(z,ts,m,details=True);assert raw>R.B*w
                y=C.output(z,ts,m);en,ps,f,_,cuts=C.project(y)
                assert not(f or y['named_open'] or y['interior'] or any(en) or any(ps));assert cuts==({2:67,6:0}[e])
                floor=len(str(int(raw/w)))-1;assert floor=={2:2755,6:3354}[e];leaf=dict(why='zero_roles',floor=floor,reciprocal_cuts=cuts)
            out.append(dict(scope=s+[v,e],closed=True,**leaf))
    finally:C.V.cost,C.V.fermat=a0,a1
    return dict(scope=s,parent_owner=q,parent_axis=ax,owner=v,axis=[2,4,6],remaining=[],leaves=out,closed=True)

if __name__=='__main__':
    a=ArgumentParser(description=__doc__);a.add_argument('--check',required=True,action='store_true');a.parse_args()
    print(json.dumps(run(),sort_keys=True),flush=True)
