"""h10 P2/Q5,6,8,9 exact narrow paid-owner hints and role scope."""
import json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10QNest import low,Z4,Z2,Z3
from H10 import P,Q,E,O,R
from H10Fixed import fixed
from H22 import abundant,I
from Roles import T,S,V,screen
from H54Tight import cost,accepts
from PrimeFilter import primes
import Carrier as C
from H66Residual import free_projection
from H66FreeLink import link
from QuadraticLink import sieve
from collections import Counter

J5=(340477,)
J8=(3,19,52647409)
J9=(646781,7957444951)


def setup(j):
    assert j in (5,6,8,9)
    r,z,s,h=low(2,4);r={**r,Q:j}
    p6=Q**2-Q+1;p9=Q**6+Q**3+1;p10=sum((-Q)**i for i in range(5))
    assert all(O.owner_registry()(q) for q in (*J5,*J8,*J9))
    assert p6%prod(J5)==p9%prod(J8)==p10%prod(J9)==0
    assert R.C.sigma(Q,5)==prod(Z2)*prod(Z3)*p6 and R.C.sigma(Q,8)==prod(Z3)*p9 and R.C.sigma(Q,9)==prod(Z2)*prod(Z4)*p10
    return r,(*h,*(J5 if j==5 else J8 if j==8 else J9 if j==9 else ()))


def check(j,mode):
    r,h=setup(j)
    if j%2:return fixed(r,h,(P,Q))
    X,o,D=E.state(r);a,n=abundant(r,h)
    if a>2:return dict(why='abundance',closed=True)
    iso=tuple(q for q in (T,S,Q,*((P,) if mode=='alltargets' else ())) if R.C.valuation(o,q)<r[q]);ban=tuple(q for q in primes(800) if q>2 and q not in r and q not in n and a*I(q,1 if q%4==1 else 2)>2)
    f,k,rr=V.fermat,V.cost,V.ratio
    def ratio(q,e,t,g,r,o):
        if q in ban or any(R.C.sigma(q,e)%p==0 for p in ban):return None
        return rr(q,e,t,g,r,o)
    V.fermat,V.cost,V.ratio=lambda q:q not in ban and accepts(q),cost,ratio
    try:
        if mode in ('first','alltargets'):return dict(bans=ban,**screen(r,iso,n,layer='first'))
        d=C.output(r,iso,n)
    finally:V.fermat,V.cost,V.ratio=f,k,rr
    env,_,free,_,_=C.project(d);t=dict(interior=len(d['interior']),named=len(d['named_open']),free=len(free),env=list(map(len,env)),bans=ban,targets=iso)
    print(json.dumps(dict(stage='roles',**t)),flush=True)
    ca=[]
    for i,m in enumerate(env):
        if not m:continue
        a=C.carrier(d,i,m,budget=350000,early=False);a['remaining']=len(a['remaining']);ca.append(a);print(json.dumps(dict(stage='carrier',**a)),flush=True)
    st,rem=free_projection(d,free,trial_limit=40000,floor=3);cut=Counter();held=Counter()
    for w in rem:
        if len(w)!=6:held['shape']+=1;continue
        v,e,p,u,s,q=w
        if p!=u:
            if not sieve(d,free,w):cut['cofactor']+=1;continue
            held[f'wide_{e}']+=1;continue
        if p in ban or not accepts(p) or any(R.C.sigma(p,e)%r==0 for r in ban):cut['arithmetic']+=1;continue
        if link(d,free,w,cap=4000)['closed']:cut['linked']+=1;continue
        held['singleton']+=1
    return dict(roles=t,carriers=ca,projection=st,cuts=cut,free_remaining=held,closed=not any((t['interior'],t['named'],held)) and all(a['complete'] and not a['open'] for a in ca))

if __name__=='__main__':
    mode=sys.argv[1]
    for j in map(int,sys.argv[2:]):print(json.dumps(dict(scope=[12,10,P,2,Q,j],**check(j,mode))),flush=True)
