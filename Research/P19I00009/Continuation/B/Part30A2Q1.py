"""Cold h30 A2/Q1 exact low Euler complement using three nested owners."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H30Joint import A,B,Q,QF,KF,setup,run
from Close32W2 import emit


def verify():
    assert __debug__
    q=Q[2];k=max(QF[2,1]);s=[12,30,A,2,q,1];r={**setup(),A:2,q:1};out={}
    assert B.R.C.valuation(B.E.state(r)[2],k)==1 and B.E.split(r,k)==list(range(2,35,2))
    for h,es in ((2,list(range(2,17,2))),(4,[2,4,6,8,10]),(6,[2,4,6])):
        l=max(KF[2,1,h]);t={**r,k:h};assert B.R.C.valuation(B.E.state(t)[2],l)==1 and B.E.split(t,l)==es
        out[h]=l
        for e in es:
            if h==2 and e in (2,4):continue
            emit(run(2,'TSQKL',qe=1,ke=h,le=e),[*s,k,h,l,e])
    return dict(scope=s,whole_closed=False,owner=k,owner_remaining=[2],nested_owners=out,nested_remaining=[2,4],prior_required='Part30A2Low.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
