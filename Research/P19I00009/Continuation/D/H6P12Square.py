"""Exact compulsory K-axis at the final even P12/q²/j² node."""
import argparse,json,sys
from math import prod
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6OtherLate import OWN,EXTRA,P,Scope,init,scope,sigma,prime,support,exponents,hints_for,T,S,Axis,Multi,EV
from H6OtherLinear import scan_tail
from H20Exterior import windows
from H6SquareRoles import interior,exterior
import H18Linear as L

E=12;Q=OWN[E];J=max(EXTRA[E][2]);K=316736394623729131819
JF=(3,2551,16759,K);A=[2,4,6,8,10,12,14]
F={2:(3,1178803,3385131679,1560937003,5368741673020057),4:(11,811,1945561,489871,168070351),6:(21169,1984459)}
KEY=[18,6,P,E,Q,2,J,2]


def run(heights,mode):
    assert __debug__;init();Scope.O.owner_registry=lambda:prime;Axis.prime=Multi.prime=prime
    r=scope(6)|{P:E,Q:2,J:2};qf=EXTRA[E][2]
    assert sigma(P,E)%Q==0 and sigma(Q,2)==prod(qf) and sigma(J,2)==prod(JF)
    assert all(prime(p) for p in qf+JF+(Q,J)) and exponents(r,K,auth=prime)==(1,29,A)
    hs=heights or list(reversed(A));assert len(hs)==len(set(hs)) and set(hs)<=set(A)
    stock=tuple(Scope.factors(6))+hints_for(E)+qf+JF;out=[];tail=None
    for a in hs:
        f=F.get(a,());assert all(prime(p) and sigma(K,a)%p==0 for p in f)
        key=KEY+[K,a];rs=r|{K:a};h=set(stock+f)|set(Scope.O.primes(3000));s=support(rs,h,auth=prime)
        z=dict(scope=key,closed=s['closed'],support=s)
        if not s['closed'] and mode=='price':
            z=Multi.mixed(6,rs,h,lim=80,receivers=(T,S,K),banned=s['bans'])
        if not s['closed'] and mode in ('linear','scan'):
            old=L.prime;L.prime=prime
            try:b=L.bank(rs,tuple(h-set(rs)),(T,S,Q,K),s['bans'])
            finally:L.prime=old
            _,w=windows(*b);i=interior(*b,50000,boxes=True)
            z=dict(scope=key,raw_floor=len(str(int(b[2])))-1,closed_interior=i['closed'],interior_remaining=i['remaining_count'],tested=i['tested'],exterior=[(len(p),sum(map(len,p.values()))) for p in w],closed_exterior=not any(w))
            if mode=='scan' and any(w):
                if tail is None:tail=scan_tail()
                Z=sigma(T,18)//(19*S);assert b[0]>=19**30*T**18*S and b[-1][0][0:2]==(19,Z) and tail==8
                z['scan']=exterior(*b,3000000,details=True,carrier_tail=(Z,tail),split_by_return=True);z['closed_exterior']=z['scan']['closed']
            z['closed']=z['closed_interior'] and z['closed_exterior']
        assert z['scope']==key;print(json.dumps(z,sort_keys=True),file=sys.stderr,flush=True);out.append(z)
    cut=sorted(z['scope'][-1] for z in out if z['closed']);return dict(scope=KEY,owner=K,strict_naked_tail=29,initial=A,excluded=cut,remaining=sorted(set(A)-set(cut)),closed=set(cut)==set(A),results=out)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('a',type=int,nargs='*');p.add_argument('--mode',choices=('support','price','linear','scan'),default='support');a=p.parse_args();print(json.dumps(run(a.a,a.mode),sort_keys=True))
