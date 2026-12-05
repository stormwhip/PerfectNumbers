"""Cold h30 A2/Q4 final K1 exact fixed Euler nested branches."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H30Joint import A,B,Q,QF,KF,setup,run
from Close32W2 import emit


def verify():
    assert __debug__
    q=Q[2];k=max(QF[2,4]);l=max(KF[2,4,1]);s=[12,30,A,2,q,4,k,1];r={**setup(),A:2,q:4,k:1};hs=B.E.split(r,l)
    assert B.R.C.valuation(B.E.state(r)[2],l)==1 and hs==list(range(2,21,2))
    for e in hs:
        z=run(2,'TSQKL',qe=4,ke=1,le=e)
        assert z['floor']==dict(zip(hs,(2478,2506,2639,2791,2932,3072,3214,3339,3470,3613)))[e]
        emit(z,[*s,l,e])
    return dict(scope=s,whole_closed=False,owner=l,spectrum=hs,owner_remaining=[],closed=True,q_remaining=[1,6],prior_required='Part30A2Low.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
