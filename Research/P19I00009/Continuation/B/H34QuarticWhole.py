"""Cold exact h34 giant-square/P^4 captive cover."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from H34Square import scope,branch,P,Q,R,O,E,C,cost,accepts
from Low70 import F,K
from Roles import known
from Mixed60 import abund

EXPECTED=[1,2,4,5,6,8,9,10,12,13,14]


def run():
    assert __debug__;a,t,n=branch(scope(),4);_,o,d=E.state(a);q=max(F[4]);s=[12,34,Q,2,P,4];ls=[]
    assert q==2381199103376877204150795161 and prod(F[4])==R.C.sigma(P,4)
    assert O.owner_registry()(q) and R.C.valuation(d,q)==1 and E.split(a,q)==EXPECTED
    old,of=C.V.cost,C.V.fermat;C.V.cost=cost;C.V.fermat=accepts
    try:
        for e in EXPECTED:
            b=a|{q:e};_,o,d=E.state(b);ts=tuple(x for x in (*t,q) if b[x]>R.C.valuation(o,x));k=K.get((4,e),())
            f=tuple(x for x in k if O.owner_registry()(x) and R.C.sigma(q,e)%x==0);m=known(b,d,(*n,*f));z=dict(scope=s+[q,e],closed=True)
            if e in (4,5,9,14):
                assert abund(b,d,m)>2;z['why']='abundance'
            else:
                raw,w,*_=cost(b,ts,m,details=True)
                assert raw>R.B*w;z['floor']=len(str(int(raw/w)))-1
                if e%2:
                    assert w==1;z['why']='fixed_euler'
                else:
                    v=C.output(b,ts,m);en,ps,f,_,cuts=C.project(v)
                    assert not(f or v['interior'] or v['named_open'])
                    if e==2:
                        assert ps==[1134,0,0,0,0] and len(en[0])==183 and not any(en[1:]);j=C.carrier(v,0,en[0]);assert j['complete'] and not j['open'] and j['stats']['crt']==164;z.update(why='carrier',crt=164)
                    else:
                        assert not (any(ps) or any(en));z['why']='zero_roles'
            ls.append(z)
    finally:C.V.cost,C.V.fermat=old,of
    return dict(scope=s,owner=q,axis=EXPECTED,remaining=[],leaves=ls,closed=True)


if __name__=='__main__':
    a=ArgumentParser(description=__doc__);a.add_argument('--check',action='store_true',required=True);a.parse_args()
    print(json.dumps(run(),sort_keys=True),flush=True)
