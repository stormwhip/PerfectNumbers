"""Independent four-receiver linear geometry at P²/R⁴/Q²."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6R4Axis import P,R,Q,F,PART,Scope,init,scope,prime,hints_for,sigma,T,S
from H18Linear import bank
from H20Exterior import windows
from H6SquareRoles import interior,exterior
from LowPacket import child
from LowF18 import support

KEY=[18,6,P,2,R,4,Q,2]
def context(extra=(),ts=(T,S,R,Q)):
    assert __debug__;init();Scope.O.owner_registry=lambda:prime
    rows=scope(6)|{P:2,R:4,Q:2}
    assert all(prime(q) for q in (*rows,*F,*PART[2],*extra)) and all(sigma(Q,2)%q==0 for q in (*PART[2],*extra))
    h=set(Scope.factors(6))|set(hints_for(2))|set(F)|set(PART[2])|set(extra)|set(Scope.O.primes(3000))
    s=support(rows,h,auth=prime);assert not s['closed']
    a=bank(rows,tuple(sorted(h-set(rows))),ts,s['bans'])
    return a,s

def run(role):
    a,s=context((659451218443,));assert s['bans']==[3] and a[-2]==(17,5,3,1) and len(str(int(a[2])))-1==2733
    r=interior(*a,50000,boxes=True);assert r['closed'] and not r['remaining_count'] and not r['tested']
    u,ss=windows(*a);assert not ss[0] and not ss[2] and len(ss[1])==142 and sum(map(len,ss[1].values()))==1378
    v=dict(scope=KEY,gaps=a[-2],raw_floor=2733,blocks=[(d,len(str(z))) for d,z,p in a[-1]],closed_interior=True)
    if role=='geometry':return v|dict(exterior=[(len(x),sum(map(len,x.values()))) for x in ss],support=s)
    h=child('../E/H1CarrierTail.py','--check');assert h['scope']==[18,1,0] and h['exact_tail_t_return']==8
    Z=sigma(T,18)//(19*S);assert a[0]>=19**30*T**18*S and a[-1][0][0:2]==(19,Z)
    z=exterior(*a,3000000,carrier_tail=(Z,8),split_by_return=True,details=True)
    assert z['closed'] and all(x['closed'] for x in z['sources'])
    x=z['sources'][1];assert x['tail_filtered']==70 and x['tail_retained']==72
    assert [(r['coordinates'],r['work']) for r in x['scans']]==[(8,4004),(24,15100),(40,33220)]
    assert not any(r[k] for r in x['scans'] for k in ('guarded','hit_guard','divisors','oversize'))
    return v|dict(closed_exterior=True,exterior_coordinates=72,exterior_work=52324)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('role',choices=('geometry','exterior'));a=p.parse_args();print(json.dumps(run(a.role),sort_keys=True))
