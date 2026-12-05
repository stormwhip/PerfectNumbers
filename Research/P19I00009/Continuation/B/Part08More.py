"""Cold f12/h8: three further medium root heights with exact prime peel."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H08Joint import A,B,setup,run
from Part08High import DIRECT
from Close32W2 import emit


def verify():
    assert __debug__
    extra=(32,42,46)
    for e in extra:
        z=run(e);assert z['floor']=={32:2663,42:2930,46:3059}[e]
        if e==32:
            assert z['pairs']==[61313,0,0,0] and z['carriers'][0]['stats']['crt']==8844
        emit(z,[12,8,A,e])
    xs=B.E.split(setup(),A);left=sorted(set(xs)-set(DIRECT)-set(extra))
    assert left==[2,6,8,10,12,16,18,20,22,26,28,30,36]
    return dict(scope=[12,8],whole_closed=False,owner=A,more_exclusions=extra,remaining=left,prior_required='Part08High.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
