"""Exact h58 Q2 tertiary heights 6 and 8, using completely factored sigma outputs."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H58Fourth import check_new,verify as leaf,P,Q,A

EXPECTED={6:[1,2,4,5,6],8:[1,2,4,5]}


def verify():
    assert __debug__
    ids={}
    for r,es in EXPECTED.items():
        p,allowed=check_new(r);assert allowed==es
        for e in es:
            z=leaf(2,e,'pair' if e%2 else 'carrier',r)
            assert z['closed'] and z['scope']==[12,58,P,2,Q[2],2,A.C[2],r,p,e]
            if 'carriers' in z:
                assert z['free']==z['named']==z['interior']==0 and all(x['complete'] and not x['open'] for x in z['carriers'])
            print(json.dumps(z,sort_keys=True),flush=True)
        ids[r]=dict(owner=p,exact=es)
    return dict(scope=[12,58,P,2,Q[2],2],closed=False,tertiary_closed=[6,8],tertiary_remaining=[2,4,12],
                fourth_splits=ids,prior_required='Cut58R10.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
