"""Typed free and carrier reductions for h10 P4/K4."""
import json,sys
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10Four import ready,P,K,R,O
from H22 import abundant,I
from Roles import E,T,S,V
from H54Tight import cost,accepts
from PrimeFilter import primes
import Carrier as TYP
from H66Residual import free_projection
from H66FreeLink import link
from QuadraticLink import sieve


def data():
    p,s,h=ready();r={**p,K:4};factors=(5,11,41,7331)
    from math import prod
    assert all(O.owner_registry()(q) for q in factors) and R.C.sigma(K,4)%prod(factors)==0
    X,o,d=E.state(r);a,n=abundant(r,(*h,*factors))
    assert a<=2
    t=tuple(q for q in (T,S,P,K) if r[q]>R.C.valuation(o,q))
    ban=tuple(q for q in primes(750) if q>2 and q not in r and q not in n and a*I(q,1 if q%4==1 else 2)>2)
    f,c,rr=V.fermat,V.cost,V.ratio
    def ratio(q,e,tt,gg,w,z):
        if q in ban or any(R.C.sigma(q,e)%p==0 for p in ban):return None
        return rr(q,e,tt,gg,w,z)
    V.fermat,V.cost,V.ratio=lambda q:q not in ban and accepts(q),cost,ratio
    try:return TYP.output(r,t,n),ban
    finally:V.fermat,V.cost,V.ratio=f,c,rr


def check():
    d,ban=data();env,_,free,_,_=TYP.project(d)
    z=dict(interior=len(d['interior']),named=len(d['named_open']),free=len(free),env=list(map(len,env)),bans=ban)
    print(json.dumps(dict(stage='roles',**z)),flush=True)
    ca=[]
    for i,x in enumerate(env):
        if not x:continue
        c=TYP.carrier(d,i,x,budget=350000,early=False);c['remaining']=len(c['remaining']);ca.append(c);print(json.dumps(dict(stage='carrier',**c)),flush=True)
    st,rem=free_projection(d,free,trial_limit=40000,floor=3);s=Counter();keep=Counter()
    for w in rem:
        if len(w)!=6:keep['shape']+=1;continue
        v,e,l,u,m,q=w
        if l==u:
            if l in ban or not accepts(l) or any(R.C.sigma(l,e)%p==0 for p in ban):s['arithmetic']+=1;continue
            z0=link(d,free,w,cap=4000)
            if z0['closed']:s['link']+=1;continue
            keep['singleton']+=1;continue
        if not sieve(d,free,w):s['cofactor']+=1;continue
        keep[f'wide_{e}']+=1
    return dict(scope=[12,10,P,4,K,4],roles=z,carriers=ca,stats=st,singleton_cuts=s,remaining=keep,
                closed=not any((z['interior'],z['named'],keep)) and all(c['complete'] and not c['open'] for c in ca))

if __name__=='__main__':print(json.dumps(check()),flush=True)
