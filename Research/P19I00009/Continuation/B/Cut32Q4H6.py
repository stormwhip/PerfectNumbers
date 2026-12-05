"""Exclude Q4/G2/H6 by its complete compulsory P spectrum."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H32After import run,B
from Close32W2 import emit


def verify():
    assert __debug__
    r={**B.setup(),B.Q:4,B.G:2,B.H:6}
    assert B.O.owner_registry()(B.P) and B.R.C.valuation(B.E.state(r)[2],B.P)==1
    ps=B.E.split(r,B.P);assert ps==[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25]
    for p in ps:
        z=run(4,2,6,p)
        if p==2:
            assert z['floor']==2573 and z['pairs']==[161920,0,0,66]
            assert [a['stats'].get('crt',0) for a in z['carriers']]==[12268,0,0,206]
        emit(z,[12,32,B.Q,4,B.P,p,B.G,2,B.H,6])
    return dict(scope=[12,32,B.Q,4,B.G,2,B.H,6],closed=True,whole_closed=False,primary_owner=B.P,primary_closed=ps,
                remaining=[4],alternate_owner=B.G,alternate_remaining=[6],prior_required='Close32Q6.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
