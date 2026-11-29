"""Two extra ordinary high rows: all-position enumeration with certified single-path blocker envelopes."""
import sys
from pathlib import Path
from math import gcd,isqrt,prod
from functools import cache
from collections import defaultdict,deque,Counter
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from OneHigh import *
SCALE=10**8
@cache
def price(x):return (SCALE+x-2)//(x-1)

def wheel():
    # derive certified graph, then independently drop ignored or incompatible edges
    install();fixed={3,398581,797161};rev=defaultdict(set)
    for z,ys in graph.items():
        if z in fixed|ban:continue
        for y in ys:
            if y not in fixed:rev[y].add(z)
    for z in set(graph)|sm:
        if z in fixed|ban:continue
        for u in ban:
            if (z*z+z+1)%u==0:rev[u].add(z)
    return rev, fixed

@cache
def maybe(z,r,h):
    # Negative ordinary square r can receive only from one of the two high rows (or D when large).
    if not z:return 2  # generic row — give unlimited up to demand
    if z==r:return 0
    if r<3 or r%3!=2:raise AssertionError
    p,X,D=get(h);N=B//X
    if D%z:N//=D
    power=z**4;e=4
    if power>N:return 0
    if z%r==1:
        return max(k for k in (0,1,2) if (z.bit_length()-1)*(r**k-1)<=N.bit_length() and z**(r**k-1)<=N)
    # odd order must divide odd part of r-1; actual length <= e_max+1.
    a=r-1
    while a%2==0:a//=2
    if pow(z,a,r)!=1:return 0
    n=a;o=a
    for t in range(2,isqrt(a)+1):
        if n%t:continue
        while n%t==0:n//=t
        while o%t==0 and pow(z,o//t,r)==1:o//=t
    if n>1:
        while o%n==0 and pow(z,o//n,r)==1:o//=n
    # min allowable exponent = odd multiple of o minus 1, at least four.
    e=o-1 if o>3 else 8
    # avoid expensive powers well beyond cap
    if (z.bit_length()-1)*e>N.bit_length() or z**e>N:return 0
    if pow(z,o,r*r)==1:return 2
    ee=o*r-1
    return 1+int((z.bit_length()-1)*ee<=N.bit_length() and z**ee<=N)

def basegraph(z,rev):
    # Parent tree gives one certified path to a forbidden point. All graph candidates not hitting this path stay absent.
    par={v:0 for v in ban|{797161}};todo=deque(sorted(par))
    while todo:
        x=todo.popleft()
        for y in sorted(rev[x]):
            if y!=z and y not in par:par[y]=x;todo.append(y)
    return par

def run(h=102):
    p,X,D=get(h);rev,fixed=wheel();ch=Chains.main();S=build_table(1200,(3,p),set(ch['nodes401']))['S'];L=sorted((set(graph)|sm|S)-fixed-ban);small=sorted(sm-fixed-ban)
    assert all(D%r for r in small) and all(D%r for r in S)
    # total unassigned (internal and external) large square rows <= 202 by X*(T+1)^(2n); no interior double charging.
    n=0;N=X
    while N*(T+1)**2<=B:n+=1;N*=(T+1)**2
    tail=n*price(T+1)+price(p)+price(797161)
    lim=2*SCALE//7  # log(4/3)>2/7, ignore slack
    results=[];named=0
    for z in sorted(S):
        par=basegraph(z,rev);base=[r for r in small if r not in par and r!=z];extras=defaultdict(list)
        for r in small:
            if r not in par:continue
            x=r
            while x in par and x not in ban and x!=797161:
                extras[x].append(r);x=par[x]
        basepos=sorted(r for r in base if r%3==1)[:13];baseneg=[r for r in base if r%3==2]
        # If w not on any blocked path, its only effect is its own log and possible negative inflow.
        # Most candidates have small upper via budget alone: retain exact 12 positive slots.
        basic=tail+price(z)+sum(price(r) for r in basepos);negsum=sum(price(r) for r in baseneg)
        for w in [0]+L:
            if w==z or (w in S and w<z):continue
            add=extras.get(w,[]);wc=price(w or T+1)
            if basic+negsum+wc+sum(price(r) for r in add)<lim:continue
            if w and w%3==2 and D%w and maybe(z,w,h)<2:continue # only z can give w^4, 2 already necessary
            if z%3==2 and (not w or D%z) and maybe(w,z,h)<2:continue
            pos=sorted(r for r in basepos+[r for r in add if r%3==1] if r!=w)[:12]
            neg=[r for r in baseneg+[r for r in add if r%3==2] if r!=w and maybe(w,r,h)+maybe(z,r,h)>=2]
            score=tail+price(z)+wc+sum(price(r) for r in pos+neg)
            if score>=lim:results.append((z,w,score));named+=bool(w)
    assert not results
    print('two-high',h,'retained',len(results),'named',named,'first',results[:80],flush=True);return results
if __name__=='__main__':
    for h in (102,108):run(h)
