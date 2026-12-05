"""Explore exact remaining anonymous linear carriers at selected R heights."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6RSupport import PART,P,R,Scope,prime,init,scope,sigma,hints_for,exponents,support
from H6P2R2 import T,S
from H18Linear import bank
from H20Exterior import windows
from H6SquareRoles import interior,exterior
from LowPacket import child


def context(e,alt=False):
    assert __debug__;init();Scope.O.owner_registry=lambda:prime
    rows=scope(6)|{P:2,R:e};assert prime(R) and sigma(P,2)%R==0
    assert all(prime(p) and sigma(R,e)%p==0 for p in PART[e]);h=tuple(Scope.factors(6))+hints_for(2)+PART[e]+tuple(Scope.O.primes(3000))
    s=support(rows,h,auth=prime);assert not s['closed']
    a=bank(rows,tuple(q for q in h if q not in rows),(T,S,R) if alt else (T,S,P,R),s['bans'])
    return a,s

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('e',type=int);p.add_argument('--alt',action='store_true');p.add_argument('--exterior',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args()
    if a.check:assert a.e==10 and a.alt and a.exterior
    z,s=context(a.e,a.alt);ir=interior(*z,50000,boxes=True);_,ss=windows(*z)
    v=dict(scope=[18,6,P,2,R,a.e],targets=z[-3],gaps=z[-2],raw_floor=len(str(int(z[2])))-1,blocks=[(d,len(str(Z))) for d,Z,p in z[-1]],bans=s['bans'],interior={k:v for k,v in ir.items() if k not in ('boxes','remaining')},exterior=[(len(x),sum(map(len,x.values()))) for x in ss])
    if a.exterior:
        h=child('../E/H1CarrierTail.py','--check');assert h['scope']==[18,1,0] and h['exact_tail_t_return']==8
        Z=sigma(T,18)//(19*S);assert z[0]>=19**30*T**18*S and z[-1][0][0:2]==(19,Z)
        v['exterior']=exterior(*z,3000000,carrier_tail=(Z,8),split_by_return=True,details=True)
    if a.check:
        e=v['exterior'];assert e['closed'] and ir['closed'] and not ir['tested'] and v['raw_floor']==2675
        assert v['blocks']==[(19,686),(11,181)] and v['gaps']==(17,5,9)
        x,y,k=e['sources'];assert x['closed'] and k['closed'] and not x['paths'] and not k['paths']
        assert y['closed'] and y['tail_filtered']==y['tail_retained']==226 and y['paths']==20412
        zz=y['scans'];assert [(u['coordinates'],u['work']) for u in zz]==[(8,22926),(21,59844),(33,93878),(46,130868),(58,160100),(60,164336)]
        assert not any(u[t] for u in zz for t in ('guarded','hit_guard','oversize','divisors'))
        v=dict(scope=v['scope'],closed_interior=True,closed_exterior=True,coordinates=226,work=sum(u['work'] for u in zz),raw_floor=2675)
    print(json.dumps(v,sort_keys=True))
