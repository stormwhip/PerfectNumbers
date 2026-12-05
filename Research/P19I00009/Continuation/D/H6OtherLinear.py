"""Prepaid anonymous ranges for selected h6 primary even scopes."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6OtherPrimary import P,OPEN,T,S,Scope,init,scope,sigma,hints_for,prime,support
import H18Linear as L
from H20Exterior import windows
from H6SquareRoles import interior,exterior
from LowPacket import child

EVEN_HINT={10:(849227195920423,),12:(914208616309,)}

def scan_tail():
    a=child('../E/H1CarrierTail.py','--check');assert a['scope']==[18,1,0] and a['exact_tail_t_return']==8
    return a['exact_tail_t_return']


def run(e,scan=False,tail=None):
    assert __debug__ and e in OPEN and e%2==0;init();Scope.O.owner_registry=lambda:prime
    r=scope(6)|{P:e};h=hints_for(e)+EVEN_HINT.get(e,());assert all(prime(q) and sigma(P,e)%q==0 for q in h)
    g=set(h+tuple(Scope.factors(6)))|set(Scope.O.primes(3000));s=support(r,g,auth=prime);x=[18,6,P,e]
    if s['closed']:return dict(scope=x,support=s,closed=True)
    f=L.prime;L.prime=prime
    try:b=L.bank(r,tuple(g-set(r)),(T,S,P),s['bans'])
    finally:L.prime=f
    _,w=windows(*b);v=interior(*b,50000,boxes=True)
    z=dict(scope=x,raw_floor=len(str(int(b[2])))-1,closed_interior=v['closed'],interior_remaining=v['remaining_count'],tested=v['tested'],exterior=[(len(p),sum(map(len,p.values()))) for p in w],closed_exterior=not any(w))
    if scan and any(w):
        if tail is None:tail=scan_tail()
        Z=sigma(T,18)//(19*S);assert b[0]>=19**30*T**18*S and b[-1][0][0:2]==(19,Z) and tail==8
        z['scan']=exterior(*b,3000000,details=True,carrier_tail=(Z,tail),split_by_return=True);z['closed_exterior']=z['scan']['closed']
    z['closed']=z['closed_interior'] and z['closed_exterior'];return z

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('e',type=int,nargs='+');p.add_argument('--scan',action='store_true');a=p.parse_args()
    tail=scan_tail() if a.scan and len(a.e)>1 else None
    z=[json.loads(json.dumps(run(e,a.scan,tail))) for e in a.e]
    for w in z:print(json.dumps(w,sort_keys=True),flush=True)
    if len(z)>1:print(json.dumps(dict(results=z),sort_keys=True))
