"""Cold direct three-receiver cuts for h32 Q4/G2/H10, H12 and Q6/G2/H10."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H32Joint import Q,G,H,run
from Close32W2 import emit


def verify():
    assert __debug__
    todo={(4,10):2775,(4,12):2911,(6,10):2819}
    for (q,h),floor in todo.items():
        z=run(q,g=2,hh=h,mode='latest',paid=True)
        assert z['floor']==floor and z['pairs']==[0]*4 and z['qcuts']==0
        emit(z,[12,32,Q,q,G,2,H,h])
    return dict(scope=[12,32],whole_closed=False,owner=Q,remaining=[4,6],alternate_owner=G,alternate_square_owner=H,
                alternate_square_closed={4:[10,12],6:[10]},alternate_square_remaining={4:[6],6:[6]},
                prior_required=['Close32Q2.py --check','Part32Sides.py --check'])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
