"""C terminal: one extra ordinary high and free Euler; signed-square support."""
import sys
from pathlib import Path
from math import gcd,isqrt
from collections import defaultdict,deque
from functools import cache
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from TwoHigh import *
from Internal import get
p,X,D=get(96);fixed={3,p};T=30000
@cache
def give(z,r,eu,cap=2):
    if z==0:return cap
    if z==r:return 0
    M=B//X
    if D%z:M//=D
    if z%r==1:
        return max(k for k in range(cap+1) if (z.bit_length()-1)*(r**k-1)<=M.bit_length() and z**(r**k-1)<=M)
    if r>10**8:
        # For huge negative target labels, return a pure upper bound without factoring r-1.
        # A modular-order scan need not be attempted here.
        return cap
    n=r-1; o=n
    for f in range(2,isqrt(n)+1):
        if n%f:continue
        while n%f==0:n//=f
        while o%f==0 and pow(z,o//f,r)==1:o//=f
    if n>1:
        while o%n==0 and pow(z,o//n,r)==1:o//=n
    if (eu and o%4==0) or (not eu and o%2==0):return 0
    j=1
    while j<cap and pow(z,o,r**(j+1))==1:j+=1
    best=0
    for a in range(cap+1):
        d=o*r**max(0,a-j)
        if eu and d%2:d*=2
        if not eu and d<5:d*=3
        if (z.bit_length()-1)*(d-1)<=M.bit_length() and z**(d-1)<=M:best=a
    return best

def run():
    install();ch=Chains.main();s1=build_table(1700,fixed,set(ch['nodes401']))['S'];s5=build_table(4400,fixed,set(ch['universe']),set(ch['reduced_q5'])|{5227})['S']
    rev=defaultdict(set)
    for z,ys in graph.items():
        if z in fixed|ban:continue
        for y in ys:
            if y not in fixed:rev[y].add(z)
    for z in set(graph)|sm:
        if z in fixed|ban:continue
        for u in ban:
            if (z*z+z+1)%u==0:rev[u].add(z)
    small=sorted(sm-fixed-ban);euls=sorted(w for w in (sm|set(graph))-fixed-ban if w%4==1); S=s1|s5;n=0;R=X
    while R*(T+1)**2<=B:R*=(T+1)**2;n+=1
    tail=n*price(T+1)+price(p);lim=2*SCALE//7;out=[]
    for z in sorted(S):
        par={y:0 for y in ban};Q=deque(par)
        while Q:
            for y in rev[Q.popleft()]:
                if y!=z and y not in par:par[y]=1;Q.append(y)
        # Make a single reference ban path for each square, needed when Euler blocks one row.
        par={y:0 for y in ban};Q=deque(par)
        while Q:
            x=Q.popleft()
            for y in sorted(rev[x]):
                if y!=z and y not in par:par[y]=x;Q.append(y)
        base=[r for r in small if r not in par and r!=z];ps=sorted(r for r in base if r%3==1)[:13];ns=[r for r in base if r%3==2];extra=defaultdict(list)
        for r in small:
            x=r
            while x in par and x not in ban:extra[x].append(r);x=par[x]
        basic=tail+price(z)+sum(price(r) for r in ps+ns)
        for q in ([0]+euls if z in s1 else [5]):
            if q==z or (q==5 and z not in s5):continue
            if q and any((q+1)%u==0 for u in ban):continue
            if z%3==2 and D%z and give(q,z,True,4)<4:continue
            if q and q%3==2 and D%q and give(z,q,False,1)<1:continue
            vq=price(q or T+1);add=extra.get(q,[])
            if basic+vq+sum(price(r) for r in add)<lim:continue
            k=12-int(q%3==2)
            pos=sorted(r for r in ps+add if r%3==1 and r!=q)[:k]
            neg=[r for r in ns+add if r%3==2 and r!=q and give(q,r,True)+give(z,r,False)>=2]
            U=tail+price(z)+vq+sum(price(r) for r in pos+neg)
            if U>=lim:out.append((z,q,U))
    assert not out
    print('C single high',len(out),'generic',sum(q==0 for z,q,u in out),'first',out[:100],flush=True);return out
if __name__=='__main__':run()
