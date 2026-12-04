"""Exact Q4/R4 closure using the tertiary rather than the secondary receiver."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H58Tertiary import A,run,P,Q,cost,accepts
from Part58LowNext import AFTER


def verify():
    assert __debug__ and AFTER[4]==[2,4]
    C=A.Carrier;output,pr,ft=C.output,C.V.cost,C.V.fermat
    C.output=lambda r,t,n:output(r,(*t,A.C[4]),n)
    C.V.cost,C.V.fermat=cost,accepts
    try:z=run(4,4,'carrier')
    finally:C.output,C.V.cost,C.V.fermat=output,pr,ft
    assert z['closed'] and z['scope']==[12,58,P,2,Q[2],4,A.C[4],4]
    assert z['free']==z['named']==z['interior']==0 and z['pairs']==[505640,130262,0] and z['qcuts']==11
    assert [c['stats'].get('crt',0) for c in z['carriers']]==[14190,7574,0] and all(c['complete'] and not c['open'] for c in z['carriers'])
    print(json.dumps(z,sort_keys=True),flush=True)
    return dict(scope=z['scope'],closed=True,secondary_closed=False,tertiary_remaining=[2],prior_required='Part58LowNext.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
