"""Cold verifier: all eleven compatible secondary heights under h58/P4."""
from argparse import ArgumentParser
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H58Narrow import P,Q,initial,check,Carrier
from TightBank import cost
from PrimeFilter import accepts

CUT=(1,2,4,5,6,8,9,10,12,13,14)


def low():
    old,oldc,oldf=Carrier.output,Carrier.V.cost,Carrier.V.fermat
    Carrier.output=lambda r,t,n:old(r,(*t,Q[4]),n)
    Carrier.V.cost,Carrier.V.fermat=cost,accepts
    try:return check(4,2,'hints')
    finally:Carrier.output,Carrier.V.cost,Carrier.V.fermat=old,oldc,oldf


def verify():
    assert __debug__
    _,_,q,es=initial(4);assert q==Q[4] and tuple(es)==CUT
    for b in CUT:
        mode='hints' if b==4 else 'carrier' if b in (6,8) else 'primary'
        z=low() if b==2 else check(4,b,mode)
        assert z['closed'] and z['scope']==[12,58,P,4,q,b]
        if b==2 or mode in ('carrier','hints'):
            assert z['interior']==z['free']==z['named']==0
            assert all(x['complete'] and x['open']==0 for x in z['carriers'])
            assert [x['stats'].get('crt',0) for x in z['carriers']]=={2:[2250,1326],4:[0,0],6:[1354,1068,207],8:[0,0,0,0]}[b]
        print(json.dumps(z,sort_keys=True),flush=True)
    return dict(scope=[12,58,P,4],closed=True,secondary_owner=q,secondary_exhausted=es,
                primary_remaining=[2,10],whole_closed=False,prior_required='Cut58V1.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
