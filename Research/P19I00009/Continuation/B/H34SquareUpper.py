"""Cold upper exponents of the authenticated h34 square-axis captive owner."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from H34Square import scope,branch,P,Q,R,O,E,C,cost,accepts
from Low70 import F,K
from Roles import known
from Mixed60 import abund

FLOOR={10:2850,12:2902,14:2831,16:2843,18:2914,20:2987,22:3061,26:3198,28:3257,30:3324,32:3388,34:3454,36:3515}


def run():
    assert __debug__;a,t,n=branch(scope(),2);q=max(F[2]);ax=E.split(a,q)
    assert q==40043070799 and ax==list(range(2,39,2)) and R.C.valuation(E.state(a)[2],q)==1
    s=[12,34,Q,2,P,2];out=[];a0,a1=C.V.cost,C.V.fermat;C.V.cost=cost;C.V.fermat=accepts
    try:
        for e in range(10,39,2):
            b=a|{q:e};_,o,d=E.state(b);ts=tuple(x for x in (*t,q) if b[x]>R.C.valuation(o,x));k=K.get((2,e),())
            m=known(b,d,(*n,*(x for x in k if O.owner_registry()(x) and R.C.sigma(q,e)%x==0)))
            if e==24:
                assert abund(b,d,m)>2;leaf=dict(why='abundance')
            elif e==38:
                assert cost(b,ts,m,details=True) is None;leaf=dict(why='mandatory')
            else:
                raw,w,*_=cost(b,ts,m,details=True);assert raw>R.B*w
                y=C.output(b,ts,m);en,ps,f,_,cuts=C.project(y)
                assert not(f or y['named_open'] or y['interior'] or any(en) or any(ps) or cuts)
                floor=len(str(int(raw/w)))-1;assert floor==FLOOR[e];leaf=dict(why='zero_roles',floor=floor)
            out.append(dict(scope=s+[q,e],closed=True,**leaf))
    finally:C.V.cost,C.V.fermat=a0,a1
    return dict(scope=s,owner=q,axis=ax,cut=list(range(10,39,2)),remaining=[2,4,6,8],leaves=out,closed=False)

if __name__=='__main__':
    a=ArgumentParser(description=__doc__);a.add_argument('--check',required=True,action='store_true');a.parse_args()
    print(json.dumps(run(),sort_keys=True),flush=True)
