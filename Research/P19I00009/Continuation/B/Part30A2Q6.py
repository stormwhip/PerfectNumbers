"""Cold h30 A2/Q6 exact primary complement, leaving P4/P6 only."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H30Joint import A,B,Q,setup,run
from Close32W2 import emit


def verify():
    assert __debug__
    q=Q[2];p=B.P;s=[12,30,A,2];r={**setup(),A:2,q:6};es=B.E.split(r,p)
    assert B.R.C.valuation(B.E.state(r)[2],p)==1 and es==[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28,29,30,32,33,34]
    for e in es:
        if e in (4,6):continue
        z=run(2,'TSP',p=e,qe=6)
        if e==10:assert z['floor']==2528 and z['pairs']==[98424,0,0] and z['qcuts']==9
        if e==16:assert z['floor']==2598 and z['pairs']==[430836,0,0,0] and z['qcuts']==13
        emit(z,[*s,p,e,q,6])
    return dict(scope=[*s,q,6],whole_closed=False,owner=p,spectrum=es,owner_remaining=[4,6],prior_required='Cut30A2Q4K1.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
