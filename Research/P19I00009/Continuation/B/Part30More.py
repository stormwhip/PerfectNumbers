"""Cold partial f12/h30: four additional authenticated root-owner heights."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H30Joint import A,B,setup,run
from Part30High import CLOSED
from Close32W2 import emit


def verify():
    assert __debug__
    cases=(9,13,14,16)
    floors=(2550,2875,2705,2633)
    for e,f in zip(cases,floors):
        z=run(e);assert z['floor']==f
        if e==16:
            assert z['pairs']==[560646,0,34016] and z['qcuts']==12
            assert [a['stats'].get('crt',0) for a in z['carriers']]==[35662,0,7442]
        emit(z,[12,30,A,e])
    ss=B.E.split(setup(),A);left=sorted(set(ss)-set(CLOSED)-set(cases))
    assert left==[1,2,4,6,8,10,12]
    return dict(scope=[12,30],whole_closed=False,owner=A,more_exclusions=cases,remaining=left,prior_required='Part30High.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
