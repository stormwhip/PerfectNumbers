"""Cold h32 alternate G covers and exact nested H/J cuts on Q4 and Q6."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H32Joint import E,R,Q,G,H,J,run,setup
from Close32W2 import emit

GP={4:{4:False,10:False,12:True,14:False,16:True,18:False,20:False,22:False},
    6:{4:False,8:True,10:False,12:False,14:False,16:False,18:False,20:False}}
HP={4:{2:'primary',8:'latest',14:'both',16:'both',18:'both'},
    6:{2:'primary',4:'latest',8:'latest',12:'both',14:'both',16:'both'}}


def verify():
    assert __debug__
    live={}
    for q in (4,6):
        r={**setup(),Q:q};gs=E.split(r,G)
        assert gs==list(range(2,23 if q==4 else 21,2)) and R.C.valuation(E.state(r)[2],G)==1
        for g,paid in GP[q].items():
            z=run(q,g=g,paid=paid)
            if (q,g)==(6,8):assert not any(z['pairs'])
            emit(z,[12,32,Q,q,G,g])
        r[G]=2;hs=E.split(r,H)
        assert hs==list(range(2,19 if q==4 else 17,2)) and R.C.valuation(E.state(r)[2],H)==1
        for h,method in HP[q].items():
            z=run(q,g=2,hh=h,mode=method,paid=True)
            if (q,h)==(6,4):assert z['pairs']==[30769,0,0] and [a['stats'].get('crt',0) for a in z['carriers']]==[3074,0,0]
            emit(z,[12,32,Q,q,G,2,H,h])
        hs_done=set(HP[q])
        if q==4:
            r[H]=4;js=E.split(r,J)
            assert js==[2,4] and R.C.valuation(E.state(r)[2],J)==1
            for j in js:
                z=run(q,g=2,hh=4,jj=j,mode='latest',paid=True)
                if j==2:assert z['pairs']==[0,0,0]
                emit(z,[12,32,Q,q,G,2,H,4,J,j])
            hs_done.add(4)
        live[q]=dict(alternate_spectrum=gs,alternate_closed=sorted(GP[q]),alternate_remaining=sorted(set(gs)-set(GP[q])),
                     alternate_square_spectrum=hs,alternate_square_closed=sorted(hs_done),
                     alternate_square_remaining=sorted(set(hs)-hs_done))
    return dict(scope=[12,32],whole_closed=False,owner=Q,remaining=[2,4,6],alternate_owner=G,alternate_square_owner=H,
                alternate_square_fourth_owner=J,subaxes=live,prior_required='Part32Upper.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
