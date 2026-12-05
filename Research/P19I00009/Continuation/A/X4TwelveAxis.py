"""Authenticate the missing large factors shared by the surviving v331711=12 pairs."""
import json,sys
from pathlib import Path
from math import prod
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import X4JointPrices as K
from Close22 import exact_split
from H26 import E
FS=(443,21841,29173,810757388559363410596679,7754816752911998633338041523633)


def check():
    r,s,h=K.setup();r[K.P]=12;s+=[K.P,12];a=K.O.owner_registry();b=K.registry((HERE/'X4TwelvePrimes.json',));K.O.owner_registry=lambda:lambda p:a(p) or b(p)
    assert prod(FS)==K.R.C.sigma(K.P,12) and all(K.O.owner_registry()(q) for q in FS)
    q=20045727623748198021351213893299931640266750152570486046347441
    ec=K.registry((HERE/'X4TwelveSquarePrime.json',));base=K.O.owner_registry();K.O.owner_registry=lambda:lambda t:base(t) or ec(t)
    p=FS[-1];assert ec(q) and K.R.C.sigma(p,2)==3*q
    rows=[]
    for e in [2,4,12,16,22,24,28,30,32]:
        w={**r,K.Q:e};path=s+[K.Q,e];ax=exact_split(w,p,E.split(w,p));leaves=[]
        closed=e in (22,24,28,30,32)
        if closed:
            for j in ax['spectrum']:
                rr={**w,p:j};ss=path+[p,j]
                if (e,j)==(22,2):
                    sub=exact_split(rr,q,[1,2,4]);kids=[K.close_leaf({**rr,q:t},ss+[q,t],(*h,*FS,q)) for t in sub['spectrum']]
                    assert all(k['closed'] for k in kids);leaves.append(dict(scope=ss,closed=True,split=sub,leaves=kids))
                else:leaves.append(K.close_leaf(rr,ss,(*h,*FS)))
            assert all(k['closed'] for k in leaves)
        rows.append(dict(scope=path,split=ax,closed=closed,leaves=leaves))
    return dict(scope=s,rows=rows)


if __name__=='__main__':print(json.dumps(check()))
