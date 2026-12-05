"""Exact h34 giant square primary axis; two low primary heights remain."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from H34Upper import setup,Q,FAC,BASE,E,R,O,T,S
from Mixed60 import abund
from Roles import known
from Low70 import F
from H72V6 import FACT as P6
from H72V8 import FACT as P8
from H72V2High import reserve
from TightBank import cost
from PrimeFilter import accepts
import Carrier as C

P=BASE[1]
AX=(1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28,29,30,32,33,34)
EX=(3,67,1291,2221,2539)
AB=(1,5,9,13,14,17,21,25,29,32,33)
DIRECT=(8,12,16,18,20,22,24,26,28,30)
CRT={6:(145092,2628),10:(311407,1968)}


def scope():
    r=setup()|{Q:2};assert tuple(E.split(r,P))==AX
    assert all(O.owner_registry()(x) and R.C.sigma(Q,2)%x==0 for x in EX)
    return r


def branch(r,e):
    a=r|{P:e};_,o,d=E.state(a);extra=(*F.get(e,()),*{6:P6,8:P8}.get(e,()))
    assert all(O.owner_registry()(x) and R.C.sigma(P,e)%x==0 for x in extra)
    t=tuple(q for q in (T,S,Q,P) if a[q]>R.C.valuation(o,q));n=known(a,d,(*FAC,*BASE,*EX,*extra))
    return a,t,n


def run():
    assert __debug__;r=scope();a,b=C.V.cost,C.V.fermat;C.V.cost=cost;C.V.fermat=accepts;ends={}
    try:
        for e in sorted((*AB,*DIRECT,*CRT,34)):
            rows,t,n=branch(r,e)
            if e in AB:
                assert abund(rows,E.state(rows)[2],n)>2;z=dict(method='abundance')
            elif e==34:
                q=reserve(rows,n);assert q['closed'] and q['mass_floor']==2429;z=dict(method='mass',floor=2429)
            else:
                raw,w,*_=cost(rows,t,n,details=True);assert raw>R.B*w
                q=C.output(rows,t,n);env,pairs,free,_,cuts=C.project(q)
                assert not(free or q['named_open'] or q['interior'])
                if e in CRT:
                    p,c=CRT[e];assert pairs[0]==p and not any(pairs[1:])
                    blocks=[C.carrier(q,j,x) for j,x in enumerate(env) if x]
                    assert len(blocks)==1 and blocks[0]['complete'] and not blocks[0]['open'] and blocks[0]['stats']['crt']==c
                    z=dict(method='complete_crt',floor=len(str(int(raw)))-1,crt=c)
                else:
                    assert not(any(pairs) or any(env)),(e,pairs,[len(x) for x in env],cuts)
                    z=dict(method='zero_roles',floor=len(str(int(raw)))-1)
            ends[e]=dict(scope=[12,34,Q,2,P,e],closed=True,**z)
    finally:C.V.cost,C.V.fermat=a,b
    remain=sorted(set(AX)-ends.keys());assert remain==[2,4]
    return dict(scope=[12,34,Q,2],owner=P,initial=AX,excluded=sorted(ends),remaining=remain,results=ends,closed=False)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(run(),sort_keys=True),flush=True)
