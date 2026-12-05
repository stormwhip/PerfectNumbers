"""Further h60 P2/Q2 and Q4 exact tertiary cuts; Q8 is unchanged."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Tertiary60 import verify,initial,C
from Tertiary60Carrier import AFTER as BEFORE
from Mid import P,Q

ODD={1:2503,5:2574,9:2654,13:2728}
EVEN={12:[1282,998,66],14:[24,0,0,0,0],16:[0,0,0],18:[0,0,0]}
AFTER={2:[2,4,6,8,10],4:[2,4]}


def check():
    assert __debug__
    for b,rows in ((2,EVEN),(4,ODD)):
        _,_,q,spec=initial(b);assert q==C[b] and set(BEFORE[b])<=set(spec)
        for c,want in rows.items():
            assert c in BEFORE[b]
            z=verify(b,c,'carrier' if b==2 else 'pair')
            assert z['closed'] and z['scope']==[12,60,P,2,Q[2],b,q,c]
            if b==2:
                assert z['free']==z['named']==z['interior']==0
                assert all(x['complete'] and x['open']==0 for x in z['carriers'])
                assert [x['stats'].get('crt',0) for x in z['carriers']]==want
            else:assert z['why']=='fixed_euler' and z['floor']==want
            print(json.dumps(z,sort_keys=True),flush=True)
        assert sorted(set(BEFORE[b])-set(rows))==AFTER[b]
    return dict(scope=[12,60,P,2],closed=False,by_secondary=AFTER,
                prior_required=['Tertiary60Carrier.py --check','H60Lattice.py --check'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(check(),sort_keys=True),flush=True)
