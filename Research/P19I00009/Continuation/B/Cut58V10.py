"""Complete h58 primary height 10 via its exact compulsory base exponent split."""
from argparse import ArgumentParser
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H58Narrow import initial,check,P,Q

CARRIER={2:[1994,1210,0],4:[2102,1318,6,0],6:[982,454,0,0],8:[0,0,0,0],10:[0,0,0,0],12:[0,0,0,0]}
EXACT=[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28,29,30]


def verify():
    assert __debug__
    _,_,q,es=initial(10);assert q==Q[10] and es==EXACT
    for b in es:
        z=check(10,b,'carrier' if b in CARRIER else 'primary')
        assert z['closed'] and z['scope']==[12,58,P,10,q,b]
        if b in CARRIER:
            assert z['interior']==z['free']==z['named']==0
            assert all(x['complete'] and x['open']==0 for x in z['carriers'])
            assert [x['stats'].get('crt',0) for x in z['carriers']]==CARRIER[b]
        print(json.dumps(z,sort_keys=True),flush=True)
    return dict(scope=[12,58,P,10],closed=True,secondary_owner=q,secondary_exhausted=es,
                primary_remaining=[2],whole_closed=False,prior_required='Cut58V4.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
