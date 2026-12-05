"""Exact named-and-anonymous prepared bank under the final h6 P10/P12 candidates."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6OtherLate import OWN,AX,EXTRA,P,Scope,init,scope,sigma,prime,support,exponents,hints_for,T,S
from H6OtherLinear import scan_tail
from H20Exterior import windows
from H6SquareRoles import interior,exterior
import H18Linear as L


def run(e,k,scan,tail=None,deep=None):
    assert __debug__ and e in OWN;init();Scope.O.owner_registry=lambda:prime
    q=OWN[e];r=scope(6)|{P:e};assert sigma(P,e)%q==0 and prime(q)
    assert exponents(r,q,auth=prime)==(1,*AX[e]) and k in AX[e][1] and k%2==0;r[q]=k
    f=EXTRA[e].get(k,());assert all(prime(p) and sigma(q,k)%p==0 for p in f)
    h=set(hints_for(e)+tuple(Scope.factors(6))+f)|set(Scope.O.primes(3000));x=[18,6,P,e,q,k];ts=(T,S,P,q)
    if deep is not None:
        j=max(f);assert exponents(r,j,auth=prime)[0]==1 and deep in exponents(r,j,auth=prime)[2] and deep%2==0
        g={(10,4,2):(3,19,4744946293,25316574013188217),
           (12,4,2):(3,211,10663,83736354001,47657053063,75140684479917644150223591327799953888537197923634140812538849),
           (10,2,2):(3,30241,73363,4310227,50429437),
           (10,2,4):(2092943459751320534549302683152597041245147822701,),
           (10,2,6):(2633,3254362847,1070764384831,152363709466575923,2165927707046995259650270875377,),
           (10,2,8):(3,37,9829,30241,38053,73363,4310227,50429437,72931480416007353747963861090328879727266499313054210476589793,),
           (10,2,10):(661,2786477,),
           (12,2,2):(3,2551,16759,316736394623729131819),
           (12,2,6):(67039898722569970909323929008475871810402839643857839854045489782288377503810945409777,)}.get((e,k,deep),())
        assert all(prime(p) and sigma(j,deep)%p==0 for p in g);h.update(g);r[j]=deep;x.extend((j,deep));ts=(T,S,q,j)
    s=support(r,h,auth=prime)
    if s['closed']:return dict(scope=x,support=s,closed=True)
    old=L.prime;L.prime=prime
    try:b=L.bank(r,tuple(h-set(r)),ts,s['bans'])
    finally:L.prime=old
    _,w=windows(*b);i=interior(*b,50000,boxes=True)
    z=dict(scope=x,raw_floor=len(str(int(b[2])))-1,closed_interior=i['closed'],interior_remaining=i['remaining_count'],tested=i['tested'],exterior=[(len(p),sum(map(len,p.values()))) for p in w],closed_exterior=not any(w))
    if scan and any(w):
        if tail is None:tail=scan_tail()
        Z=sigma(T,18)//(19*S);assert b[0]>=19**30*T**18*S and b[-1][0][0:2]==(19,Z) and tail==8
        z['scan']=exterior(*b,3000000,details=True,carrier_tail=(Z,tail),split_by_return=True);z['closed_exterior']=z['scan']['closed']
    z['closed']=z['closed_interior'] and z['closed_exterior'];return z

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('e',type=int,choices=OWN);p.add_argument('k',type=int,nargs='+');p.add_argument('--scan',action='store_true');p.add_argument('--deep',type=int);a=p.parse_args()
    results=[];tail=scan_tail() if a.scan and len(a.k)>1 else None
    for k in a.k:
        z=run(a.e,k,a.scan,tail,a.deep);results.append(z);print(json.dumps(z,sort_keys=True),flush=True)
    if len(results)>1:print(json.dumps(dict(results=results),sort_keys=True))
