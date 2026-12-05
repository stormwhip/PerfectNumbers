"""Cold complete h32 Q2 after the accepted V complement and V2 subtree."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H32Joint import Q,V,R6,run
from Close32W2 import emit


def verify():
    assert __debug__
    z=run(2,v=6,mode='latest',paid=True)
    assert z['pairs']==[0,0] and z['qcuts']==8 and z['floor']==2789
    emit(z,[12,32,Q,2,V,6])
    return dict(scope=[12,32,Q,2],closed=True,whole_closed=False,last_tertiary=[V,6],verified_large_divisor=R6,
                tertiary_remaining=[],remaining=[4,6],prior_required=['Part32Upper.py --check','Part32V.py --check','Close32V2.py --check'])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
