"""Cold P²/R^8 closure via exact 94-digit compulsory owner (no lattice fixture)."""
import argparse,json,sys
from pathlib import Path
from math import prod
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6RSupport import P,R,PART,Scope,prime,init,scope,sigma,hints_for,support,exponents
from H6P2R2 import W,Axis,Multi,T,S

K=6844258632041870680202389259079906911463513305231616122055358603550558660209209923050095944779
KEY=[18,6,P,2,R,8]
F=(3,3,19,W,K,*PART[8])

def run(price=True):
    assert __debug__;init();Axis.prime=Multi.prime=prime;Scope.O.owner_registry=lambda:prime
    r=scope(6)|{P:2,R:8};assert sigma(P,2)%R==0 and sigma(R,8)==prod(F) and all(prime(p) for p in (*r,*F))
    c,tail,v=exponents(r,K,auth=prime);assert (c,tail,v)==(1,8,[2])
    if not price:return dict(scope=KEY,owner=K,initial=v,tail=tail,remaining=v,closed=False)
    h=tuple(Scope.factors(6))+hints_for(2)+tuple(q for q in set(F) if q not in r)
    rows=r|{K:2};s=support(rows,h,auth=prime)
    if s['closed']:a=dict(scope=KEY+[K,2],closed=True,support=s)
    else:
        a=Axis.exact(6,((P,2),(R,8),(K,2)),h,banned=s['bans'])
        if not a['closed']:a=Multi.mixed(6,rows,h,lim=100,receivers=(T,S,K),banned=s['bans'])
    assert a['scope']==KEY+[K,2]
    return dict(scope=KEY,owner=K,initial=v,tail=tail,excluded=[2] if a['closed'] else [],remaining=[] if a['closed'] else [2],closed=a['closed'],child=a,whole_second_cells_closed=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--axis-only',action='store_true');a=p.parse_args()
    z=run(not a.axis_only)
    if not a.axis_only:
        assert z['closed'] and z['excluded']==[2] and not z['remaining']
        assert json.loads(json.dumps(z))==json.loads((HERE/'H6R8Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
