"""Cold partial f12/h30 with one explicit compulsory root-owner partition."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H30Joint import A,B,setup,run
from Close32W2 import emit

CLOSED=(5,17,18,20,21,22,24,25,26,28,29,30,32,33,34,36)


def verify():
    assert __debug__
    spectrum=B.E.split(setup(),A)
    assert spectrum==[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28,29,30,32,33,34,36]
    for e in CLOSED:
        z=run(e)
        if e==36:assert z['why']=='reserve' and z['no_role']==[1052148991]
        if e==18:assert z['floor']==2694 and z['pairs']==[11122,0,0] and z['carriers'][0]['stats']['crt']==3650
        emit(z,[12,30,A,e])
    left=sorted(set(spectrum)-set(CLOSED));assert left==[1,2,4,6,8,9,10,12,13,14,16]
    return dict(scope=[12,30],whole_closed=False,owner=A,spectrum=spectrum,exclusions=CLOSED,remaining=left)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
