"""Cold h30 A2 lower: Q4 K2 fully closed; Q1 only K2/K4/K6 remains."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H30Joint import A,B,Q,QF,KF,setup,run
from Close32W2 import emit


def verify():
    assert __debug__
    q=Q[2];s=[12,30,A,2,q];r={**setup(),A:2};k=max(QF[2,4]);l=max(KF[2,4,2]);r4={**r,q:4,k:2}
    assert B.R.C.valuation(B.E.state(r4)[2],l)==1 and B.E.split(r4,l)==[2,4,6]
    for h in (2,4,6):emit(run(2,'TSQL',qe=4,ke=2,le=h),[*s,4,k,2,l,h])
    b=max(QF[2,1]);r1={**r,q:1};es=B.E.split(r1,b)
    assert B.R.C.valuation(B.E.state(r1)[2],b)==1 and es==list(range(2,35,2))
    for h in es[3:]:
        z=run(2,'TSQK',qe=1,ke=h)
        if h in (8,10):assert z['floor']=={8:2548,10:2480}[h]
        emit(z,[*s,1,b,h])
    return dict(scope=s[:-1],whole_closed=False,owner=q,owner_remaining=[1,4,6],q1_owner=b,q1_remaining=es[:3],q4_owner=k,q4_remaining=[1],prior_required='Part30A2.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
