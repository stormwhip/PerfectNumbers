"""Scoped h10 P8/Q2 low tertiary typed and fixed role checks."""
import json,sys
from pathlib import Path
from math import prod
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10QDeep import ready,P,Q,E,O,R,fixed
from H22 import abundant,I
from Roles import T,S,V,screen
from H54Tight import cost,accepts
from PrimeFilter import primes
import Carrier as C
from H66Residual import free_projection
from H66FreeLink import link
from QuadraticLink import sieve


def check(e,mode):
    r,z,s,h=ready(8,2);assert e in (1,2,5,6)
    w={**r,z:e};X,o,D=E.state(w);h2=(642223,);assert all(O.owner_registry()(p) for p in h2) and R.C.sigma(z,6)%prod(h2)==0;h=(*h,*h2)
    if e%2:return fixed(w,h,(P,Q,z))
    a,n=abundant(w,h);ts=tuple(p for p in ((T,S,P,z) if mode!='alltargets' else (T,S,P,Q,z)) if R.C.valuation(o,p)<w[p]);
    if a>2:return dict(why='abundance',closed=True)
    ban=tuple(q for q in primes(800) if q>2 and q not in w and q not in n and a*I(q,1 if q%4==1 else 2)>2)
    f,k,rr=V.fermat,V.cost,V.ratio
    def ratio(q,e,t,g,w,o):
        if q in ban or any(R.C.sigma(q,e)%p==0 for p in ban):return None
        return rr(q,e,t,g,w,o)
    V.fermat,V.cost,V.ratio=lambda q:q not in ban and accepts(q),cost,ratio
    try:
        if mode in ('first','alltargets'):return dict(bans=ban,**screen(w,ts,n,layer='first'))
        d=C.output(w,ts,n)
    finally:V.fermat,V.cost,V.ratio=f,k,rr
    env,_,free,_,_=C.project(d);t=dict(interior=len(d['interior']),named=len(d['named_open']),free=len(free),env=list(map(len,env)),bans=ban)
    print(json.dumps(dict(stage='roles',**t)),flush=True)
    ca=[]
    for i,m in enumerate(env):
        if not m:continue
        a=C.carrier(d,i,m,budget=350000,early=False);a['remaining']=len(a['remaining']);ca.append(a);print(json.dumps(dict(stage='carrier',**a)),flush=True)
    st,rem=free_projection(d,free,trial_limit=45000,floor=3);cut=Counter();held=Counter()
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
    e=int(sys.argv[1]);print(json.dumps(dict(scope=[12,10,P,8,Q,2,e],**check(e,sys.argv[2]))),flush=True)
