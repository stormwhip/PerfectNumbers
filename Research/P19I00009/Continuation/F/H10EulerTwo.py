"""Close h10/P1/C2 by two successive exact square splits and their two exceptions."""
import json,sys
from math import prod
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H10 as H
from Close22 import exact_split,close_leaf
A=757490175088009819;B=204419359755995779039;D=3431315659619887534969830280124927848682307536085417196968446398721


def check():
    _,_,r,parent,_,_=H.setup();assert 2 in parent['spectrum'];r[H.C]=2;s=[12,10,H.P,1,H.C,2]
    old=H.O.owner_registry();ec=H.registry(tuple(HERE/n for n in ('H10EulerLastPrime.json','H10EulerFourPrime.json')));H.O.owner_registry=lambda:lambda p:old(p) or ec(p)
    fs=[(3,24963079,A),(3,2251,7699,53988457,B),(181,486781,5775841,D)];h=(*H.F,*H.G1,*(q for v in fs for q in v),23,1013,60259)
    assert all(H.O.owner_registry()(p) for p in h)
    assert all(prod(v)==H.R.C.sigma(p,e) for v,(p,e) in zip(fs,[(H.C,2),(A,2),(B,4)]))
    def go(w,path,p):
        ax=exact_split(w,p,H.E.split(w,p));leaves=[]
        for e in ax['spectrum']:
            rr={**w,p:e};ss=path+[p,e];q={(A,2):B,(B,4):D,(B,10):H.F[1]}.get((p,e))
            leaves.append(go(rr,ss,q) if q else close_leaf(rr,ss,h))
        assert all(v['closed'] for v in leaves);return dict(scope=path,closed=True,axis=ax,children=leaves)
    return go(r,s,A)


if __name__=='__main__':print(json.dumps(check()))
