"""Cold replay of the second h60 owner-height cut set; Mid --accepted is unchanged."""
import argparse
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Mid import ACCEPTED, P, build, verify

BEFORE=(1,2,4,5,6,8,9,10,12,16,18)
CUTS={5:(2542,None),9:(2656,None),16:(2846,5612),18:(2918,4693)}
AFTER=(1,2,4,6,8,10,12)


def check():
    assert __debug__
    _,_,spectrum=build(60,2)
    assert set(ACCEPTED[60]) <= set(spectrum)
    assert sorted(set(spectrum)-set(ACCEPTED[60]))==list(BEFORE)
    closed=[]
    for a,(floor,coords) in CUTS.items():
        z=verify(60,a,mode='first')
        assert z['scope']==[12,60,P,a] and z['closed'] and z['nonlin_floor']==floor
        if coords is None:assert z['why']=='fixed_euler'
        else:assert z['price_coordinates']==coords and z['interior']==z['exterior']==0
        closed.append(a)
        print(json.dumps(z,sort_keys=True),flush=True)
    assert len(set(closed))==len(closed) and set(closed)<=set(BEFORE)
    remain=sorted(set(BEFORE)-set(closed));assert remain==list(AFTER)
    return dict(status='OPEN',scope=[12,60],owner=P,closed_heights=closed,remaining=remain,
                prior_required='Mid.py --accepted',whole_closed=False)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--check',action='store_true',required=True)
    ap.parse_args()
    print(json.dumps(check(),sort_keys=True),flush=True)
