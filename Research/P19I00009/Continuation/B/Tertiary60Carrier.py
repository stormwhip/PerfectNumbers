"""Cold checks of six exterior-carrier exclusions under h60 P2/Q4 and Q8."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Tertiary60 import C,RESIDUAL,initial,verify
from Mid import P,Q

CUTS={4:{6:[186,0,0],8:[0,0,0,0]},8:{4:[2050,1624,0,0],8:[448,258,0,0,0],10:[0,0,0,0],12:[0,0,0,0]}}
AFTER={2:[2,4,6,8,10,12,14,16,18],4:[1,2,4,5,9,13],8:[2,6]}


def check():
    assert __debug__
    for b,rows in CUTS.items():
        _,_,q,spec=initial(b);assert q==C[b] and set(RESIDUAL[b])<=set(spec)
        for c,steps in rows.items():
            assert c in RESIDUAL[b]
            z=verify(b,c,'carrier')
            assert z['scope']==[12,60,P,2,Q[2],b,q,c] and z['closed']
            assert z['free']==z['interior']==z['named']==0
            assert all(x['complete'] and x['open']==0 for x in z['carriers'])
            assert [x['stats'].get('crt',0) for x in z['carriers']]==steps
            print(json.dumps(z,sort_keys=True),flush=True)
    assert {b:sorted(set(es)-set(CUTS.get(b,()))) for b,es in RESIDUAL.items()}==AFTER
    return dict(scope=[12,60,P,2],closed=False,by_secondary=AFTER,prior_required='Tertiary60.py --accepted')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(check(),sort_keys=True),flush=True)
