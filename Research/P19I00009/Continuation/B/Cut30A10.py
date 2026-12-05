"""Exact h30 A10: fully close its two affordable compulsory Q heights."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H30Joint import A,B,F,Q,setup,run
from Close32W2 import emit


def verify():
    assert __debug__
    s=[12,30,A,10];q=Q[10];r={**setup(),A:10};es=B.E.split(r,q)
    assert prod(F[10])==B.R.C.sigma(A,10) and B.R.C.valuation(B.E.state(r)[2],q)==1 and es==[1,2]
    for k in es:
        z=run(10,'TSAQ' if k==1 else 'TSQ',qe=k)
        if k==1:assert z['why']=='fixed_euler' and z['floor']==2546
        if k==2:assert z['floor']==2620 and z['pairs']==[1650,0,0] and z['qcuts']==5
        emit(z,[*s,q,k])
    return dict(scope=s,closed=True,whole_closed=False,owner=q,spectrum=es,owner_remaining=[],remaining=[1,2,4,6,8,12],prior_required='Part30More.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
