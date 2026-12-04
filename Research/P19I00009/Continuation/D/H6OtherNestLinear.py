"""Anonymous prepaid exact P4/P8 captive primary-alternate branches."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6OtherNested import P,OWN,AX,Scope,init,scope,sigma,prime,support,exponents,hints_for,T,S,RP
from H6OtherDeep import OUT,context as deep_context,WELL
from H6Fourth import A as AW
from H6R4Axis import F as R4,PART as R4P
from H6R8Axis import F as R8
from H6SquareRoles import interior,exterior
from H20Exterior import windows
from H6OtherLinear import scan_tail
import H18Linear as L


def run(e,k,scan,deep=False,tail=None,rpower=2):
    assert __debug__ and e in (4,8);init();Scope.O.owner_registry=lambda:prime
    if rpower==4:
        assert e==8 and not deep
        q=OWN[e];f,j,t,axis=WELL[rpower];r=scope(6)|{P:e,q:rpower}
        assert sigma(P,e)%q==0 and sigma(q,rpower)%j==0 and exponents(r,j,auth=prime)==(1,t,axis) and k in axis
        r[j]=k;g=R4P[k];assert all(prime(a) and sigma(j,k)%a==0 for a in g) and all(prime(a) and sigma(q,rpower)%a==0 for a in f)
        h=set(hints_for(e)+tuple(Scope.factors(6))+f+g);x=[18,6,P,e,q,rpower,j,k];ts=(T,S,q,j)
    elif deep:
        q,j,_,axis,r,h=deep_context(e);assert k in axis and k%2==0;r[j]=k
        f=({2:(3,79,571,771031,AW),6:(97651,14288023)}.get(k,()) if e==8 else ())
        assert all(prime(a) and sigma(j,k)%a==0 for a in f)
        h=set(h+f);x=[18,6,P,e,q,2,j,k];ts=(T,S,q,j)
    else:
        q=OWN[e];r=scope(6)|{P:e};assert exponents(r,q,auth=prime)==(1,*AX[e]) and k in AX[e][1];r[q]=k
        f=OUT[e] if k==2 else {4:(5,38281,96931),6:(29,)}.get(k,()) if e==4 else {4:R4,8:R8}.get(k,RP.get(k,()))
        assert sigma(P,e)%q==0 and all(prime(a) and sigma(q,k)%a==0 for a in f)
        h=set(hints_for(e)+f+tuple(Scope.factors(6)));x=[18,6,P,e,q,k];ts=(T,S,P,q)
    h.update(Scope.O.primes(3000));s=support(r,h,auth=prime)
    if s['closed']:return dict(scope=x,closed=True,support=s)
    p=L.prime;L.prime=prime
    try:b=L.bank(r,tuple(h-set(r)),ts,s['bans'])
    finally:L.prime=p
    _,w=windows(*b);u=interior(*b,50000,boxes=True)
    z=dict(scope=x,raw_floor=len(str(int(b[2])))-1,closed_interior=u['closed'],interior_remaining=u['remaining_count'],tested=u['tested'],exterior=[(len(p),sum(map(len,p.values()))) for p in w],closed_exterior=not any(w))
    if scan and any(w):
        if tail is None:tail=scan_tail()
        Z=sigma(T,18)//(19*S);assert b[0]>=19**30*T**18*S and b[-1][0][0:2]==(19,Z) and tail==8
        z['scan']=exterior(*b,3000000,details=True,carrier_tail=(Z,tail),split_by_return=True);z['closed_exterior']=z['scan']['closed']
    z['closed']=z['closed_exterior'] and z['closed_interior'];return z

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('e',type=int);p.add_argument('k',type=int,nargs='+');p.add_argument('--scan',action='store_true');p.add_argument('--deep',action='store_true');p.add_argument('--rpower',type=int,choices=(2,4),default=2);a=p.parse_args()
    t=scan_tail() if a.scan and len(a.k)>1 else None
    results=[]
    for k in a.k:
        z=run(a.e,k,a.scan,a.deep,t,a.rpower);results.append(z);print(json.dumps(z,sort_keys=True),flush=True)
    if len(results)>1:print(json.dumps(dict(results=results),sort_keys=True))
