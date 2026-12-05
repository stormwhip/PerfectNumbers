"""Cold h30 A12/P2 high J and entire J6 mandatory-owner partition."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H30Joint import A,B,setup,run
from H30Deep import P,J,I6,T,S,case
from Close32W2 import emit


def verify():
    assert __debug__
    s=[12,30,A,12,P,2];r={**setup(),A:12,P:2};es=B.E.split(r,J)
    assert B.R.C.valuation(B.E.state(r)[2],J)==1 and es==list(range(2,35,2))
    for e in (10,*range(16,35,2)):
        z=run(12,'TSJ',p=2,je=e)
        if e==10:assert z['floor']==2589 and z['pairs']==[167961,0,0] and z['qcuts']==6
        emit(z,[*s,J,e])
    r[J]=6;fs=B.E.split(r,I6)
    assert B.R.C.valuation(B.E.state(r)[2],I6)==1 and fs==[2,4,6]
    for e in fs:
        z=case(((A,12),(P,2),(J,6),(I6,e)),(T,S,I6))
        if e==2:assert z['floor']==2570 and z['pairs']==[8588,0,0] and z['qcuts']==2
        emit(z,[*s,J,6,I6,e])
    return dict(scope=s,whole_closed=False,owner=J,spectrum=es,owner_remaining=[2,4,8,12,14],prior_required='Cut30A12P4.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
