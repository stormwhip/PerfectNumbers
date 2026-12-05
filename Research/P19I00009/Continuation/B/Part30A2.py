"""Cold h30 A2: high and odd states, full Q2, exact residual Q1/Q4/Q6."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H30Joint import A,B,F,Q,QF,setup,run
from Close32W2 import emit


def verify():
    assert __debug__
    s=[12,30,A,2];q=Q[2];r={**setup(),A:2};qs=B.E.split(r,q)
    assert prod(F[2])==B.R.C.sigma(A,2) and B.R.C.valuation(B.E.state(r)[2],q)==1
    assert qs==[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24]
    for j in qs:
        if j in (1,2,4,6):continue
        z=run(2,'TSQ',qe=j)
        if j==10:
            assert z['floor']==2588 and z['pairs']==[505671,25771,134386]
            assert [x['stats'].get('crt',0) for x in z['carriers']]==[30704,378,12930]
        emit(z,[*s,q,j])
    k=max(QF[2,2]);r2={**r,q:2};ks=B.E.split(r2,k)
    assert B.R.C.valuation(B.E.state(r2)[2],k)==1 and ks==[1,2,4,5,6,8,9,10,12,13,14]
    for h in ks:
        z=run(2,'TSAK' if h in (1,2,5) else 'TSK',qe=2,ke=h)
        if h==6:
            assert z['floor']==2576 and z['pairs']==[204154,11316,58824]
            assert [x['stats'].get('crt',0) for x in z['carriers']]==[17978,526,8014]
        emit(z,[*s,q,2,k,h])
    k4=max(QF[2,4]);r4={**r,q:4};ls=B.E.split(r4,k4)
    assert B.R.C.valuation(B.E.state(r4)[2],k4)==1 and ls==[1,2,4,5,6,8,9,10,12,13]
    for h in ls[2:]:emit(run(2,'TSAK' if h==5 else 'TSK',qe=4,ke=h),[*s,q,4,k4,h])
    return dict(scope=s,whole_closed=False,owner=q,spectrum=qs,owner_remaining=[1,4,6],nested_owner=k4,nested_spectrum=ls,nested_remaining=[1,2],prior_required='Close30A6.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
