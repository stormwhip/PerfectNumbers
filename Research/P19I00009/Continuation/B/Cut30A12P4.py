"""Cold h30 A12/P4 exact J partition, including the forced Euler cap."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H30Joint import A,B,setup,run
from H30Impossible import a12_p4_j13
from Close32W2 import emit


def verify():
    assert __debug__
    s=[12,30,A,12,B.P,4];r={**setup(),A:12,B.P:4};j=max(B.F[4]);es=B.E.split(r,j)
    assert B.R.C.valuation(B.E.state(r)[2],j)==1 and es==[1,2,4,5,6,8,9,10,12,13]
    for h in es:
        if h!=13:
            z=run(12,'TSAJ',p=4,je=h)
            if h==2:assert z['floor']==2685 and z['pairs']==[194,0,0] and z['qcuts']==28
        else:
            impossible=a12_p4_j13()
            assert impossible['owner']==12277 and impossible['valuation']==1 and impossible['conflicts']==[]
            z=dict(scope=[*s,j,h],why='fixed_euler_owner_impossible',closed=True,**impossible)
        emit(z,[*s,j,h])
    return dict(scope=s,whole_closed=False,owner=j,spectrum=es,owner_remaining=[],closed=True,primary_remaining=[2],prior_required='Cut30A12P1.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
