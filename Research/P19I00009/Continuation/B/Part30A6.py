"""Cold h30 A6: leave only Q2/K2, most sextic work complete."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H30Joint import A,B,F,Q,QF,KF,setup,run
from Close32W2 import emit


def verify():
    assert __debug__
    s=[12,30,A,6];q=Q[6];r={**setup(),A:6};qs=B.E.split(r,q)
    assert prod(F[6])==B.R.C.sigma(A,6) and B.R.C.valuation(B.E.state(r)[2],q)==1 and qs==[1,2,4,5,6,8,9,10,12]
    for j in qs[2:]:
        z=run(6,'TSQ',qe=j)
        if j==4:assert z['floor']==2811 and z['pairs']==[0,0]
        emit(z,[*s,q,j])
    k=max(QF[6,1]);r1={**r,q:1};ks=B.E.split(r1,k)
    assert B.R.C.valuation(B.E.state(r1)[2],k)==1 and ks==list(range(2,23,2))
    for h in ks[1:]:emit(run(6,'TSQK',qe=1,ke=h),[*s,q,1,k,h])
    l=max(KF[6,1,2]);r1[k]=2;ls=B.E.split(r1,l)
    assert B.R.C.valuation(B.E.state(r1)[2],l)==1 and ls==list(range(2,19,2))
    for h in ls:
        z=run(6,'TSQL' if h<=8 else 'TSAQL',qe=1,ke=2,le=h)
        if h==2:assert z['floor']==2421
        emit(z,[*s,q,1,k,2,l,h])
    k2=max(QF[6,2]);r2={**r,q:2};cs=B.E.split(r2,k2)
    assert B.R.C.valuation(B.E.state(r2)[2],k2)==1 and cs==[1,2,4,5,6]
    for h in [1,4,5,6]:
        z=run(6,'TSAQK' if h==1 else 'TSK',qe=2,ke=h)
        emit(z,[*s,q,2,k2,h])
    return dict(scope=s,whole_closed=False,owner=q,spectrum=qs,owner_remaining=[2],nested_owner=k2,nested_spectrum=cs,nested_remaining=[2],remaining_scope=[*s,q,2,k2,2],prior_required='Cut30A8.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
