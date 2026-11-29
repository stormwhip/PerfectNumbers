"""A private, non-supplying Phi3 child may be charged once, with no factorization oracle."""
from pathlib import Path
from sys import path
path.insert(0,str(Path(__file__).resolve().parents[3]/'AstraFinalAfternoon2400'/'Three'))
from Root856 import B,X,W,A,E,BAN,primitive,lower_euler,primes,geom,tariff
from itertools import accumulate
from math import isqrt
from functools import cache
if not __debug__:raise RuntimeError('Run without -O')
L=15000; K=L**2; R=100097600002

def factors(n,S):
    out=[];z=n
    for d in S:
        if d*d>z:break
        if z%d==0:
            out.append(d)
            while z%d==0:z//=d
    if z>1:out.append(z)
    assert all(all(t%i for i in range(2,isqrt(t)+1)) and n%t==0 for t in out)
    return out

@cache
def model():
    S=primes(L);valid=[p for p in S if p%3==1 and p not in BAN and all(geom(p,2)%b for b in BAN)]
    options={p:[t for t in factors(geom(p,2)//3,S) if t<R and t%3==1 and any(geom(t,2)%b==0 for b in BAN)] for p in valid}
    owned={};used=set()
    for p in valid:
        picks=set(options[p])-used
        if picks:
            t=max(picks);owned[p]=t;used.add(t)
    assert len(set(owned.values()))==len(owned) and not used.intersection(valid)
    items=[]
    for p in valid:
        j=1;last=0
        while True:
            e=3**j-1
            raw=p**(e-last)
            if raw>=K or any(geom(p,e)%b==0 for b in BAN):break
            if j==1:raw*=owned.get(p,1)**2
            items.append(raw);last=e;j+=1
    costs=[1,*accumulate(sorted(items+[K]*E)[:E],int.__mul__)]
    assert all(t>=b for t,b in zip(costs,tariff()))
    return costs,owned

def run():
    M,own=model();print('witnesses',len(own),'head',list(own.items())[:5])
    # Source r is internal (r|A); unlike an external r, it cannot equal any t<R.
    closed=[];left=[]
    for s in range(680,857):
        y=3**s;k=856-s;q=min(lower_euler(y,1),lower_euler(y,2)); D=max(W,q)*(W//y+4)
        for i in range(k+1):
            rr=R**(2*i);u=X*q*M[k-i]
            if u*max(A*R,rr)<=B and 2*u*q*rr<=3*B and u*q*y*max(A,rr)<=B*D:break
        else:closed.append(s);continue
        left.append(s)
    print('interior closed',closed,'remaining count',len(left),'first',left[:10],flush=True)
    return closed,left

if __name__=='__main__':run()
