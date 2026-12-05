"""Exact new mandatory axes for the h42 non-Euler primary heights 6,8,16."""
import json,sys
from math import prod
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import H42EulerResidual as Z
from H42 import seed
H=Z.H
FS={6:(113,1163,975521,233818117998682589,4343579648827154551873,4376491007939676632967409),8:(3,3,7,19,31,271,1747,124021,16448959,58777774029199,323280577225510622043326676757,6937206051092468832371208705414103),16:(5846233,449384104535687863328451727,128554918376194740206098973686627,66080836872459952160644837321851233379947964955849884161619547483347976387305580117112496830253306402551538989122281713592363989018141)}


def setup(e):
    H.setup();old=H.O.owner_registry();ec=H.registry(tuple(HERE/n for n in ('H42OrdSixPrimes.json','H42OrdEightPrimes.json','H42SixteenLastPrimes.json')));H.O.owner_registry=lambda:lambda q:old(q) or ec(q)
    r=seed(42);p=H.F.P;assert e in H.F.E.split(r,p);r[p]=e;s=[12,42,p,e];fs=FS[e];n=H.F.R.C.sigma(p,e)
    assert n==prod(fs) and all(H.O.owner_registry()(q) for q in fs)
    return r,s,(*H.F.HINTS,*fs),fs[-1]


def check(e):
    r,s,h,p=setup(e);ax=Z.exact_split(r,p,H.F.E.split(r,p));cut=ax['spectrum'] if e!=6 else [14,16,17,18];kids=[]
    assert set(cut)<=set(ax['spectrum'])
    for j in cut:
        rr={**r,p:j};ss=s+[p,j]
        if (e,j)==(8,2):
            fs=(3,7,2872693,144889,5505861247772318582533756402888000245544122976918942489);q=fs[-1];old=H.O.owner_registry();ec=H.registry((HERE/'H42OrdSquarePrimes.json',));H.O.owner_registry=lambda:lambda t:old(t) or ec(t)
            assert prod(fs)==H.F.R.C.sigma(p,2) and all(H.O.owner_registry()(t) for t in fs)
            sub=Z.exact_split(rr,q,[1,2,4,5,6]);children=[Z.close_leaf({**rr,q:k},ss+[q,k],(*h,*fs)) for k in sub['spectrum']];assert all(k['closed'] for k in children)
            kids.append(dict(scope=ss,split=sub,closed=True,leaves=children))
        else:kids.append(Z.close_leaf(rr,ss,h))
    assert all(v['closed'] for v in kids);return dict(scope=s,split=ax,closed=cut,leaves=kids)


if __name__=='__main__':print(json.dumps(check(int(sys.argv[1]))))
