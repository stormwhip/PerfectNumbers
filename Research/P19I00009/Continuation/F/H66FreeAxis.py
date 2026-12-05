"""Alternative complete-emitter cover: split a compulsory owner on the double square."""
from pathlib import Path
from math import prod
import sys
import json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H66P2Last as H
from H26 import registry
from Close22 import close_leaf,exact_split

Q=3531409562053
FS={2:(2,11,101273,1585009),3:(3,7,13,45680782032831108670831),
    5:(38371,305761,232571,11090991332131,5139030800958085467391),
    6:(613,31214341,651750738941629),
    7:(362777293505131,298212800939509,17927599992695293012731085413530644227188758717),
    9:(3,1702369,641314693,592164522776824104838321676174832604364194603135337243700457),
    11:((Q**11-1)//(Q-1),)}
DOMAIN=[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28]


def setup():
    parent,prev=H.setup();assert 2 in prev['spectrum']
    r,n,_=H.state(parent,2,'PA');scope=[12,66,H.P,2,H.A,2]
    assert r[H.P]==r[H.A]==2 and Q in n
    rg=H.Roles.O.owner_registry();ec=registry((HERE/'H66FreePrimes.json',))
    H.Roles.O.owner_registry=lambda:lambda x:rg(x) or ec(x)
    for d,fs in FS.items():
        assert H.Roles.part(Q,d)==prod(fs) and all(H.Roles.O.owner_registry()(x) for x in fs)
    return r,scope,(*n,*(p for fs in FS.values() for p in fs)),exact_split(r,Q,DOMAIN)


def check():
    r,s,h,z=setup();leaves=[]
    for e in z['spectrum']:
        path=s+[Q,e]; w={**r,Q:e}
        if e==2:
            p=FS[3][-1];sub=exact_split(w,p,list(range(2,15,2)))
            kids=[close_leaf({**w,p:j},path+[p,j],h) for j in sub['spectrum']]
            assert all(v['closed'] for v in kids)
            leaves.append(dict(scope=path,split=sub,children=kids,closed=True))
        else:leaves.append(close_leaf(w,path,h))
    assert all(v['closed'] for v in leaves)
    return dict(scope=s,split=z,leaves=leaves,closed=True)


if __name__=='__main__':print(json.dumps(check()))
