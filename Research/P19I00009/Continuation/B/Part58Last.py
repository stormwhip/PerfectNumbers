"""Cold h58 last two axes: only W2/U2 remains after 18 explicit cuts."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H58Fourth import verify as fourth,check_new,P,Q,A
from H58Fifth import FACT2,fifth

W_DONE=[4,6,8,10,12,14,16]
U_ALL=[1,2,4,5,6,8,9,10,12,13,14,16]


def verify():
    assert __debug__
    w,es=check_new(2);assert es==[2,*W_DONE] and w==45680782032831108670831
    sc=[12,58,P,2,Q[2],2,A.C[2],2,w]
    for e in W_DONE:
        z=fourth(2,e,'own' if e==6 else 'carrier',2)
        assert z['closed'] and z['scope']==[*sc,e]
        if e==6:
            assert z['free']==z['named']==z['interior']==0 and z['pairs']==[0,0,0] and z['qcuts']==20
            assert all(x['complete'] and not x['open'] for x in z['carriers'])
        print(json.dumps(z,sort_keys=True),flush=True)
    u=FACT2[-1];done=[e for e in U_ALL if e!=2]
    for e in done:
        z=fifth(e,rheight=2);assert z['closed'] and z['scope']==[*sc,2,u,e]
        print(json.dumps(z,sort_keys=True),flush=True)
    return dict(scope=[*sc,2,u],closed=False,covered_fourth=W_DONE,remaining_fourth=[2],covered_fifth=done,remaining_fifth=[2],
                prior_required=['Cut58Q4.py --check','Cut58R4.py --check'])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
