"""Cold h30 A1/P2 primary named J, entire J6, and J4 nested complement."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H30Joint import A,B,JF,setup,run
from Close32W2 import emit


def verify():
    assert __debug__
    j=max(B.F[2]);r={**setup(),A:1,B.P:2};es=B.E.split(r,j)
    s=[12,30,A,1,B.P,2];assert B.R.C.valuation(B.E.state(r)[2],j)==1 and es==list(range(2,51,2))
    for h in es:
        if h in (4,6,12):continue
        emit(run(1,'TSPJ',p=2,je=h),[*s,j,h])
    i=max(JF[2,6]);r6={**r,j:6};ys=B.E.split(r6,i)
    assert B.R.C.valuation(B.E.state(r6)[2],i)==1 and ys==[2,4,6,8,10]
    for h in ys:
        z=run(1,'TSPJI',p=2,je=6,ie=h)
        assert z['floor']==dict(zip(ys,(2538,2644,2934,3232,3509)))[h]
        emit(z,[*s,j,6,i,h])
    x=max(JF[2,4]);r4={**r,j:4};xs=B.E.split(r4,x)
    assert B.R.C.valuation(B.E.state(r4)[2],x)==1 and xs==list(range(2,25,2))
    for h in xs:
        if h in (4,6,10):continue
        emit(run(1,'TSJI' if h==12 else 'TSPJI',p=2,je=4,ie=h),[*s,j,4,x,h])
    return dict(scope=s,whole_closed=False,owner=j,spectrum=es,owner_remaining=[4,12],nested_owner=x,nested_spectrum=xs,nested_remaining=[4,6,10],prior_required='Cut30A1P4.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
