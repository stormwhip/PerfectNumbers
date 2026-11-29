"""Transferrable capped price surplus from private, possibly 3-supplying children."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ChildTariff import *
from fractions import Fraction

def model2(L2=15000):
    K2=L2**2; S=primes(L2); valid=[p for p in S if p%3==1 and p not in BAN and all(geom(p,2)%b for b in BAN)]
    # Every leaf <R satisfies exclusion from A. Non-supplier forbidden squares
    # require exponent>=4 (not just >=2). Unknown eligible high child spends at
    # most K2 of its base square on its first supply tier; leftover is available.
    owned={};used=set();marg=[];prices={};
    for p in valid:
        cand=[]
        for t in factors(geom(p,2)//3,S):
            if t>=R or t in used or t%3!=1:continue
            no=any(geom(t,2)%b==0 for b in BAN)
            if no:cand.append((t**4,t))
            elif t>L2:cand.append((t*t//K2,t))
        # Assign all fresh useful factors, reserving each t for a single p.
        bonus=1;obs=[]
        for weight,t in sorted(cand,reverse=True):
            if weight>1 and p*p*bonus<K2:
                used.add(t);bonus*=weight;obs.append(t)
        if obs:owned[p]=obs
        j=1;last=0
        while True:
            e=3**j-1;raw=p**(e-last)
            if raw>=K2 or any(geom(p,e)%b==0 for b in BAN):break
            if j==1:
                charged=min(K2,raw*bonus);prices[p]=charged;marg.append(charged)
            else:marg.append(raw)
            last=e;j+=1
    assert sum(map(len,owned.values()))==len(used)
    vals=sorted(marg+[K2]*E)[:E];costs=[1,*accumulate(vals,int.__mul__)]
    # Drop any ONE potentially unavailable ownership bonus, taking cheapest allocation.
    out=costs.copy()
    for p in owned:
        alt=marg.copy();alt.remove(prices[p]);alt.append(p*p)
        v=[1,*accumulate(sorted(alt+[K2]*E)[:E],int.__mul__)]
        out=[min(a,b) for a,b in zip(out,v)]
    return costs,out,owned

def ext(q,s,R0,M):
    return any(2*X*q*q*M[856-s-i]*max(A*R0,R0**(2*i))<=3*B for i in range(857-s))

def check(L2=15000,R0=R):
    import DeepPrefix as d
    M,O,own=model2(L2);d.tariff=lambda:M
    print('L,R,paid',L2,R0,len(own),flush=True)
    charges=[]; outside=[]
    for s in range(680,730):
        q=min(lower_euler(3**s,1),lower_euler(3**s,2))
        if not ext(q,s,R0,O):outside.append(s)
        h=d.bound(s,R0)
        charges.append((s,h))
        if h>10**10 and ext(q,s,R0,O):break
    print('outside closed through',max(outside),'interior H',[(s,h) for s,h in charges if h][:10],flush=True)
    return charges,outside

if __name__=='__main__':
    import sys
    check(*map(int,sys.argv[1:]))
