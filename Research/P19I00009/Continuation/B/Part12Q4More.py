"""Cold h12 A⁴: exact direct J8 and J10 recipient covers."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H12Joint import A,J,run
from Close32W2 import emit


def verify():
    assert __debug__
    for j in (8,10):
        z=run(4,'TSAJ',je=j)
        if j==8:
            assert z['floor']==2602 and z['pairs']==[455064,21438,0,12379] and z['qcuts']==10
            assert [x['stats'].get('crt',0) for x in z['carriers']]==[3952,374,0,110]
        else:assert z['floor']==2708 and z['pairs']==[0,0,0] and z['qcuts']==16
        emit(z,[12,12,A,4,J,j])
    return dict(scope=[12,12,A,4],whole_closed=False,remaining=[4],quartic_owner=J,quartic_remaining=[2,4,6],
                prior_required=['Close12Q6.py --check','Part12Q4.py --check'])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
