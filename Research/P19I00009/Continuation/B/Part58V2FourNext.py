"""Two further h58 P2 four-receiver exclusions; exact Q complement {2,4,6,8}."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Part58V2Four import four,P,Q,RESIDUAL


def verify():
    assert __debug__
    old=sorted(set(RESIDUAL)-{16,18});assert old==[2,4,6,8,14,20]
    done=[]
    for b,c,ds in ((14,52,[13,59,3,5,15]),(20,0,[13,59,3,7,21])):
        z=four(b);assert z['scope']==[12,58,P,2,Q[2],b] and z['closed']
        assert z['free']==z['named']==z['interior']==0 and z['qcuts']==c
        assert z['pairs']==[0]*5 and [y['d'] for y in z['carriers']]==ds
        assert all(y['complete'] and not y['open'] for y in z['carriers'])
        print(json.dumps(z,sort_keys=True),flush=True);done.append(b)
    rest=sorted(set(old)-set(done));assert rest==[2,4,6,8]
    return dict(scope=[12,58,P,2],closed=False,whole_closed=False,secondary_owner=Q[2],
                secondary_closed=done,secondary_remaining=rest,prior_required='Part58V2Four.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
