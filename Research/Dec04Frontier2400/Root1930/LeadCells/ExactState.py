"""Reusable terminal and exact-state split for the named (19,30) key. No assumed factorization."""
from pathlib import Path
from functools import cache
from fractions import Fraction
from math import prod,gcd
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));import OwnerReserve as O
R=O.R; B=R.B

def state(rows):
    assert __debug__ and rows.get(19)==30 and len(rows)>=3
    eu=[(r,e) for r,e in rows.items() if e%2];assert all(O.owner_registry()(r) and e>0 for r,e in rows.items())
    if len(eu)>1 or any(r%4!=1 or e%4!=1 for r,e in eu):return None
    X=prod(r**e for r,e in rows.items());out=prod(R.C.sigma(r,e) for r,e in rows.items()); odd=out//(1+len(eu));assert odd%2
    if any(R.C.valuation(odd,r)>e for r,e in rows.items()) or out>2*X:return None
    D=odd//gcd(odd,X);assert gcd(X,D)==1
    if X*D>B:return None
    return X,out,D

def terminal(rows,targets,hints):
    st=state(rows)
    if st is None:return True
    X,out,D=st;cap=B//X;ext=cap//D;p,t=targets
    assert p!=t and p in rows and t in rows and min(p,t)>cap.bit_length()+1
    g=rows[p]-R.C.valuation(out,p);k=rows[t]-R.C.valuation(out,t);Y=p**g*t**k;has=any(e%2 for e in rows.values())
    owners=[(r,R.C.valuation(D,r)) for r in sorted(set(O.primes(3000))|set(hints)) if D%r==0];assert all(O.owner_registry()(r) for r,_ in owners)
    costs={};eu={};minmass=1
    for r,c in owners:
        best=[None,None];power=r**(c-1)
        for e in range(c,cap.bit_length()+1):
            power*=r
            if power//r**c>ext:break
            slot=e%2
            if slot and (has or r%4!=1 or e%4!=1):continue
            z=(r*power-1)//(r-1)
            if any(R.C.valuation(z,q)+R.C.valuation(out,q)>a for q,a in rows.items()):continue
            price=Fraction(power,(p**R.C.valuation(z,p)*t**R.C.valuation(z,t))**2)
            if best[slot] is None or price<best[slot]:best[slot]=price
        costs[r]=best[0];eu[r]=best[1];minmass*=r**(c%2)
    if has and X*D*minmass>B:return True
    raw=X*Y**2
    eucases=[(r,val*prod(q for s,q in costs.items() if s!=r)) for r,val in eu.items() if val is not None and all(q is not None for s,q in costs.items() if s!=r)] if not has else []
    nullable=any(v is None for v in costs.values())
    if nullable and not eucases:return True
    # Preflight expected best-case price (before discounts): no strict cut possible.
    if any(raw*c<=B for _,c in eucases):return False
    if not nullable:
        main=raw*prod(costs.values());
        if main<=B:return False
        if not has:
            lc=min(O.linear_cap(rows,p,t,g,k,ext,cap),O.emitter_refund(rows,p,t,g,k,ext,owners,costs))
            if main<=B*lc:return False
    loss,nl,_,_=O.losses(p,t,g,k,cap,tuple(set(rows)|set(costs)),has)
    if any(raw*c<=B*loss for _,c in eucases):return False
    if nullable:return True
    return main>B*loss*(1 if has else max(nl,lc))

def split(rows,r):
    st=state(rows); assert st is not None and O.owner_registry()(r) and r not in rows
    X,out,D=st;c=R.C.valuation(D,r);assert c>0
    # Enumerate ALL exact raw heights up to the inclusive affordable boundary.
    ans=[]; h=c
    while X*(D//r**c)*r**h<=B:
        child={**rows,r:h}
        if state(child) is not None:ans.append(h)
        h+=1
    return ans
