"""Cold f12/h8 first exact partial root-owner closure."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H08Joint import A,B,setup,run
from Close32W2 import emit

DIRECT=(4,14,24,34,38,40,44,48,50,52,54,56,58,60,62)


def verify():
    assert __debug__
    spectrum=B.E.split(setup(),A);assert spectrum==list(range(2,63,2))
    for e in DIRECT:
        z=run(e)
        if e==62:assert z['why']=='reserve' and z['forced_euler']==[10191858769,17970716453,854308671269]
        emit(z,[12,8,A,e])
    left=sorted(set(spectrum)-set(DIRECT));assert left==[2,6,8,10,12,16,18,20,22,26,28,30,32,36,42,46]
    return dict(scope=[12,8],whole_closed=False,owner=A,spectrum=spectrum,exclusions=DIRECT,remaining=left)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
