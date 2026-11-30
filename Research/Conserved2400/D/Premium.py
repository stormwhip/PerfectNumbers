"""Charge a positive premium over the complete joint ordinary-row price. No factor database."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import Abundance as Z
from Emitter import *
from Joint import lifts
from fractions import Fraction as F
from functools import cache
from collections import defaultdict
from itertools import product
from bisect import bisect_left
T=Z.T
@cache
def valuation(n,t):
    b=0
    while n%t==0:b+=1;n//=t
    return b
@cache
def roots0(t,o,dep):
    if o==1:return (1,) # class mod t exactly
    return tuple(list(lifts(t,o,dep))[-1][1])

def groups(t,n):
    yield 1,1,(0,)
    lift=valuation(n,t)
    if lift:yield t**lift,t,(1,)
    for o in ([3,5,15] if t==31 else [3]):
        if n%o:continue
        for k in range(1,30):
            # Nielsen height lemma for p=31 or 3229 (replayed below by checking all classes at the cut).
            m=t**k;r=roots0(t,o,k)
            if m>T and min(r)>T:break # higher lifts of all roots stay above T
            yield t**lift*m,m,r
        else:raise AssertionError

def bank():
    # Above h>=128, use directly checked caps on base valuations; no external height theorem.
    caps=[]
    for t,orders in [(p,(3,5,15)),(s,(3,269,807))]:
        found=[]
        for o in orders:
            for k in range(1,30):
                if t**k>T and min(roots0(t,o,k))>T:break
            else:raise AssertionError
            found.append(k-1)
        caps.append(t**max(found))
    assert 3**125 >= (prod(caps)*6000)**2 and 3**5999>B
    exc=defaultdict(dict)
    for h in range(2,250,2):
        n=h+1
        for (a,u,aa),(b,v,bb) in product(groups(p,n),groups(s,n)):
            if a*b==1:continue
            top=min(T,root((a*b)**4-1,h))
            M=u*v; inv=pow(u,-1,v)
            for x,y in product(aa,bb):
                z=x+u*((y-x)*inv%v)
                if not z%2:z+=M
                for r in range(z,top+1,2*M):
                    if r<3 or not Z.sieve[r] or r in Z.forbid|Z.fixed:continue
                    n0=(r**(h+1)-1)//(r-1);g=p**valuation(n0,p)*s**valuation(n0,s)
                    if r**h<g**4:exc[r][h]=max(F(1),F(r**h,g*g))
    return exc
from math import prod
@cache
def cost(r,h):
    val=r**h;z=(val*r-1)//(r-1);g=p**valuation(z,p)*s**valuation(z,s)
    return max(F(1),F(val,g*g))

def prove(K,exc):
    cap=10**K;nodes=0;pi=sorted(exc)
    ## exact extra abundance factors of exceptional bases above lower cutoff, give them all free
    tails=[F(1)]*(len(pi)+1)
    for i in reversed(range(len(pi))):tails[i]=tails[i+1]*F(pi[i],pi[i]-1)
    def dfs(known,need,bill,ab,minimum):
        nonlocal nodes
        nodes+=1
        if ab>=2:return
        pending=sorted(set(need)-known.keys()-Z.fixed)
        if any(t<minimum for t in pending) or set(need)&Z.forbid:return
        if any(k>known[t] for t,k in need.items() if t in known) or need.get(p,0)>268 or need.get(s,0)>101:return
        if pending:rs=[max(pending)];forced=True
        else:
            if ab*Z.tail>=2:raise ArithmeticError(('open',known,minimum,nodes))
            rs=(*Z.ps,100003);forced=False
        for r in rs:
            if not forced:
                if (r<minimum or r in Z.forbid|Z.fixed or r in known) and r!=100003:continue
                k=0;t=bill*r
                while t<=cap:k+=1;t*=r
                if ab*Z.tail*F(r,r-1)**k*tails[bisect_left(pi,r)]<2:break
                assert r!=100003,'free scan exhausted'
            h=max(2,2*((need.get(r,0)+1)//2));stop=max(exc.get(r,{}),default=0)
            while h<=stop or bill*r**(h//2)<=cap:
                add=cost(r,h)
                if bill*add<=cap:
                    out,f=Z.children(r,h);ds=need.copy();ks={**known,r:h}
                    for t,k in out.items():ds[t]=ds.get(t,0)+k
                    dfs(ks,ds,bill*add,ab*f,minimum if forced else r+1)
                h+=2
    dfs({}, {},F(1),Z.I,3);print('premium >10^',K,'nodes',nodes,'exception primes',len(exc),flush=True)
if __name__=='__main__':
    assert __debug__;g=bank();print('bank',len(g),sum(len(v) for v in g.values()),flush=True);prove(int(sys.argv[1]),g)
