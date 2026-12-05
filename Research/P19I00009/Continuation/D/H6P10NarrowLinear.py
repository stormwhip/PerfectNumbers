"""P10 scoped role cover using one same ordinary carrier tail per group."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6LateLinear import run,scan_tail
from H6OtherLate import P,OWN,EXTRA,Scope,init,scope,sigma,prime,support,exponents,hints_for,T,S
from H20Exterior import windows
from H6SquareRoles import interior,exterior
import H18Linear as L


def q4(tail):
    assert __debug__;init();Scope.O.owner_registry=lambda:prime
    q=OWN[10];f=EXTRA[10][4];j=max(f);r=scope(6)|{P:10,q:4};assert sigma(P,10)%q==0 and all(prime(p) and sigma(q,4)%p==0 for p in f)
    assert exponents(r,j,auth=prime)==(1,14,[2,4,6]);r[j]=2
    g=(3,19,4744946293);assert all(prime(p) and sigma(j,2)%p==0 for p in g)
    h=set(hints_for(10)+tuple(Scope.factors(6))+f+g)|set(Scope.O.primes(3000));s=support(r,h,auth=prime);assert not s['closed']
    old=L.prime;L.prime=prime
    try:b=L.bank(r,tuple(h-set(r)),(T,S,q,j),s['bans'])
    finally:L.prime=old
    _,w=windows(*b);a=interior(*b,50000,boxes=True);Z=sigma(T,18)//(19*S)
    assert b[0]>=19**30*T**18*S and b[-1][0][0:2]==(19,Z) and tail==8
    z=exterior(*b,3000000,details=True,carrier_tail=(Z,tail),split_by_return=True)
    return dict(scope=[18,6,P,10,q,4,j,2],closed=a['closed'] and z['closed'],closed_interior=a['closed'],closed_exterior=z['closed'],interior_remaining=a['remaining_count'],tested=a['tested'],raw_floor=len(str(int(b[2])))-1,exterior=[(len(p),sum(map(len,p.values()))) for p in w],scan=z)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('group',choices=('q4','j'));a=p.parse_args();t=scan_tail()
    if a.group=='q4':z=q4(t)
    else:z=dict(results=[run(10,2,v!=8,t,v) for v in (6,8,10)])
    print(json.dumps(z,sort_keys=True))
