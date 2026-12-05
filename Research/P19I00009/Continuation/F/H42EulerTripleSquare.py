"""Exact forced spectrum in the lowest h42 fixed-Euler triple square."""
import json,sys
from pathlib import Path
from math import prod
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import H42EulerResidual as Z


def check():
    r,s,h,p=Z.setup(2);u=460052227060369;q=4555020813082171
    for owner,fs in [(p,(3,1499953789,u)),(u,(3,6733,8011,287149,q))]:
        assert 2 in Z.H.F.E.split(r,owner) and prod(fs)==Z.H.F.R.C.sigma(owner,2) and all(Z.H.O.owner_registry()(x) for x in fs)
        r[owner]=2;s += [owner,2];h=(*h,*fs)
    ax=Z.exact_split(r,q,list(range(2,29,2)));cut=ax['spectrum'][1:];kids=[Z.close_leaf({**r,q:e},s+[q,e],h) for e in cut]
    v=113361496432831039980317719;old=Z.H.O.owner_registry();ec=Z.H.registry((HERE/'H42EulerLastReturnPrime.json',));Z.H.O.owner_registry=lambda:lambda t:old(t) or ec(t)
    assert ec(v) and Z.H.F.R.C.sigma(q,2)==3*13**2*19**2*v
    rr={**r,q:2};ss=s+[q,2];sub=Z.exact_split(rr,v,list(range(2,17,2)));low=[Z.close_leaf({**rr,v:e},ss+[v,e],(*h,v)) for e in sub['spectrum']]
    assert all(x['closed'] for x in low);kids.insert(0,dict(scope=ss,split=sub,leaves=low,closed=True))
    assert all(x['closed'] for x in kids);return dict(scope=s,split=ax,leaves=kids,closed=True)


if __name__=='__main__':print(json.dumps(check()))
