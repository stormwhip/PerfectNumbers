"""Cold verify h60 sole primary V2 except exact secondary {2,4,6,8,16}."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Mid import P,Q,build,verify as leaf
from Close60V4 import AFTER_4
from Scope import E,O,R

SECOND=Q[2]
CARRIER=(10,12,14,18,20,22)
FIRST=tuple(range(24,39,2))
REMAIN=(2,4,6,8,16)


def check():
    assert __debug__ and AFTER_4==(2,)
    r,_,primary=build(60,2);D=E.state(r)[2]
    assert 2 in primary and O.owner_registry()(SECOND) and R.C.valuation(D,SECOND)==1
    spec=E.split(r,SECOND); assert spec==list(range(2,39,2))
    assert sorted((*CARRIER,*FIRST,*REMAIN))==spec
    for b in (*CARRIER,*FIRST):
        z=leaf(60,2,b,mode='carrier' if b in CARRIER else 'first')
        assert z['scope']==[12,60,P,2,SECOND,b] and z['closed']
        if b in CARRIER:
            assert z['free']==z['named']==z['interior']==0
            assert all(p['complete'] and not p['open'] for p in z['carriers'])
        print(json.dumps(z,sort_keys=True),flush=True)
    return dict(scope=[12,60,P,2],secondary_owner=SECOND,secondary_spectrum=spec,
                closed_heights=sorted((*CARRIER,*FIRST)),remaining=list(REMAIN),
                prior_required='Close60V4.py --check',whole_closed=False,status='OPEN')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(check(),sort_keys=True),flush=True)
