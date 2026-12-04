"""Exact fifth forced owner under P²/R⁶/A²/Q^k; bracket all scopes independently."""
import argparse,json,sys
from pathlib import Path
from math import prod
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6R6Nested import A,P,R,KEY,FACT,PART,Scope,Axis,Multi,prime,init,scope,sigma,hints_for,support,exponents,price,T,S
from H18Linear import bank
from H6SquareRoles import interior
from LowPacket import child
from H6Primary import EV
EV.update({
    257724205937520684291584181133717237:(2244436948632046924892745507487,),
    2244436948632046924892745507487:(4019529883175003,),
    663625864660560398208723210107415339656814814377378256133510895998373719334721:(5558181658163217037,583320924683028294629),
    583320924683028294629:(8578248892397474921,),
})
HIGH_OUTPUT={2:(3,17242681,257724205937520684291584181133717237),
             4:(267817661,663625864660560398208723210107415339656814814377378256133510895998373719334721)}

Q=FACT[2][-1]
AX={2:(30,[1,2,4,5,6,8,9,10,12,13,14]),4:(11,[1,2,4,5])}

def context(k):
    assert __debug__;init();Axis.prime=Multi.prime=prime;Scope.O.owner_registry=lambda:prime
    a,b=FACT[2],PART[2,k];H=b[-1];rows=scope(6)|{P:2,R:6,A:2,Q:k}
    assert sigma(P,2)%R==0 and sigma(R,6)%A==0 and all(prime(p) for p in (A,*a,*b))
    assert sigma(A,2)==prod(a) and sigma(Q,k)==prod(b)
    tail,v=AX[k];assert exponents(rows,H,auth=prime)==(1,tail,v)
    h=tuple(Scope.factors(6))+hints_for(2)+a+b;return KEY+[A,2,Q,k],H,tail,v,rows,h

def run(k,es):
    key,H,tail,v,r,h=context(k);assert len(es)==len(set(es)) and set(es)<=set(v);out=[]
    for e in es:
        rows=r|{H:e}; x=key+[H,e];s=support(rows,h,auth=prime)
        if s['closed']:a=dict(scope=x,closed=True,support=s)
        elif e%2:a=price(rows,h,x,(T,S,R,A,Q,H))
        else:
            a=Axis.exact(6,((P,2),(R,6),(A,2),(Q,k),(H,e)),h,banned=s['bans'])
            if not a['closed']:a=Multi.mixed(6,rows,h,lim=100,receivers=(T,S,H),banned=s['bans'])
        assert a['scope']==x
        out.append(a);print(json.dumps(a,sort_keys=True),file=sys.stderr,flush=True)
    cut=sorted(x['scope'][-1] for x in out if x['closed']);return dict(scope=key,owner=H,initial=v,strict_naked_tail=tail,excluded=cut,remaining=sorted(set(v)-set(cut)),results=out,closed=set(cut)==set(v))

def a2q4_interior():
    k=4;key,H,tail,v,r,h=context(k);rows=r|{H:2};h=set(h)|set(Scope.O.primes(3000));s=support(rows,h,auth=prime)
    b=bank(rows,tuple(h-set(rows)),(T,S,R,H),s['bans']);i=interior(*b,50000)
    return dict(scope=key+[H,2],closed_interior=i['closed'],tested=i['tested'],remaining=i['remaining_count'],raw_floor=len(str(int(b[2])))-1)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('k',type=int,choices=AX);p.add_argument('e',nargs='*',type=int);p.add_argument('--interior',action='store_true');a=p.parse_args()
    if a.interior:assert a.k==4 and not a.e
    print(json.dumps(a2q4_interior() if a.interior else run(a.k,a.e),sort_keys=True))
