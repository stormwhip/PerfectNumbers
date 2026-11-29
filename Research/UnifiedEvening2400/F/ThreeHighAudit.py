"""Independent H=3 replay at (31,268;3229,102): raw graph; no author modules/certificates.
Nodes fit in 64 bits, hence independent deterministic Miller--Rabin. No third-party imports.
"""
import json
from math import gcd,isqrt,prod
from pathlib import Path
G={int(x):v for x,v in json.loads((Path(__file__).resolve().parent.parent/'D'/'Expanded.json').read_bytes()).items()}
F={7,11,19}; H={3,31,3229}; cutoff=30000; B=10**2400; X=31**268*3229**102
assert __debug__
def isprime(n):
    assert 2<=n<2**64
    if n<3:return True
    if not n%2:return False
    d=n-1;s=0
    while not d%2:d//=2;s+=1
    return all(a%n==0 or pow(a,d,n)==1 or any(pow(a,d*(1<<k),n)==n-1 for k in range(s)) for a in (2,325,9375,28178,450775,9780504,1795265022))
allp=set(G)|{p for ys in G.values() for p in ys};assert all(isprime(p) for p in allp)
assert not (set(G)&(F|H));assert all((r*r+r+1)%p==0 for r,ys in G.items() for p in ys)
pr=[p for p in range(3,cutoff+1,2) if all(p%k for k in range(3,isqrt(p)+1,2))]; assert len(pr)==3244
# Repeated synchronous forward sweeps, not the owner's reversed-edge queue.
def doomed(q):
    b=F.copy()
    while True:
        more={p for p in pending if p!=q and p not in b and any(y in b for y in G[p])}
        if not more:return b
        b.update(more)
pending=set(G); generic=doomed(0); pending=generic-F # blockers cannot create new paths

def upper(q,b):
    z=X; ns=[3,31,3229,q or cutoff+1]; ds=[x-1 for x in ns];i=0
    blocked=H|b|{q};bases=[p for p in pr if p not in blocked]
    while True:
        x=bases[i] if i<len(bases) else cutoff+1
        if z*x*x>B:break
        z*=x*x; ns.append(x*x+x+1);ds.append(x*x);i+=1
    return prod(ns),prod(ds),i
u,v,c=upper(0,generic);assert 1000*u<1973*v and c==200
print('generic',c,len(set(pr)-generic-H))
# If q is outside the graph or outside its forbidden-reaching part, deleting it cannot alter paths.
# q<=T nevertheless needs its own abundance factor (not necessarily q>=T+1).
exc=sorted(q for q in set(pr)|set(G) if q%4==1 and q not in F|H)
from collections import Counter
counts=Counter();live=[]
for q in exc:
    b=doomed(q) if q in pending else generic
    if any((q+1)%p==0 for p in b): counts['q+1']+=1;continue
    u,v,_=upper(q,b)
    if u<2*v: counts['abundance']+=1;continue
    live.append(q)
assert live==[17,29,53,61,2212009,3348577];print(len(exc),counts,live)
A,rem=divmod(sum(31**j for j in range(269)),3229);C=sum(3229**j for j in range(103));assert not rem and A%3==2 and gcd(A,3*X*C)==1 and gcd(C,X)==1
# Obtain G(q,alpha) modulo A by the recurrence G(q,k+step)=q^step G(q,k)+G(q,step-1).
def gcd_sweep(q,start,step,base):
    a=start; pw=base*q**a;s=sum(q**j for j in range(a+1))%A; stride=q**step; inc=sum(q**j for j in range(step));cnt=0
    while pw<=B:
        assert gcd(A,s)==1
        s=(stride*s+inc)%A;pw*=stride;a+=step;cnt+=1
    return cnt
assert gcd_sweep(3,4,2,X)==1720
assert all(gcd(q,A*C)==1 for q in live)
cs=[gcd_sweep(q,1,4,X*A*C) for q in live];assert cs==[181,152,129,125,35,34];print('gcd lengths',cs)
print('PASS H=3 conditional f=102 reduction, not an exact key closure.')
