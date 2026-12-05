"""Cold h30 A8: close the seven-height compulsory octic child."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H30Joint import A,B,F,Q,setup,run
from Close32W2 import emit


def verify():
    assert __debug__
    s=[12,30,A,8];q=Q[8];r={**setup(),A:8};es=B.E.split(r,q)
    assert prod(F[8])==B.R.C.sigma(A,8) and B.R.C.valuation(B.E.state(r)[2],q)==1 and es==list(range(2,15,2))
    for k in es:
        z=run(8,'TSQ',qe=k)
        if k==4:
            assert z['floor']==2584 and z['pairs']==[44528,0,0] and z['qcuts']==4
            assert [v['stats'].get('crt',0) for v in z['carriers']]==[6186,0,0]
        emit(z,[*s,q,k])
    return dict(scope=s,closed=True,whole_closed=False,owner=q,spectrum=es,owner_remaining=[],remaining=[1,2,4,6,12],prior_required='Cut30A10.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
