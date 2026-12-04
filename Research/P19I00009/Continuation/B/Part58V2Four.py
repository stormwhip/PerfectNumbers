"""Closed h58 P2/Q16 and Q18 by four-receiver prepaid joint return budget."""
from argparse import ArgumentParser
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H58Narrow import check,Carrier,P,Q
from Part58V2 import RESIDUAL
from TightBank import cost
from PrimeFilter import accepts


def four(b):
    old,oldc,oldf=Carrier.output,Carrier.V.cost,Carrier.V.fermat
    Carrier.output=lambda r,t,n:old(r,(*t,Q[2]),n)
    Carrier.V.cost,Carrier.V.fermat=cost,accepts
    try:return check(2,b,'hints')
    finally:Carrier.output,Carrier.V.cost,Carrier.V.fermat=old,oldc,oldf


def verify():
    assert __debug__
    done=[]
    for b,c in ((16,59),(18,0)):
        z=four(b);assert z['scope']==[12,58,P,2,Q[2],b] and z['closed']
        assert z['free']==z['named']==z['interior']==0 and z['qcuts']==c
        assert z['pairs']==[0,0,0] and [y['d'] for y in z['carriers']]==[13,59,b+1]
        assert all(y['complete'] and not y['open'] for y in z['carriers'])
        print(json.dumps(z,sort_keys=True),flush=True);done.append(b)
    rest=sorted(set(RESIDUAL)-set(done));assert rest==[2,4,6,8,14,20]
    return dict(scope=[12,58,P,2],closed=False,whole_closed=False,secondary_owner=Q[2],
                secondary_closed=done,secondary_remaining=rest,prior_required='Part58V2.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
