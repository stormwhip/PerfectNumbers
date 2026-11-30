"""Joint two-dimensional price with fractional weights; finite CRT loss banks per target capacity."""
from pathlib import Path
from functools import cache
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Joint import *
from collections import defaultdict
from itertools import accumulate
import json
@cache
def lift(t,o,k):return list(lifts(t,o,k))
small=tuple(a for a in range(3,400,2) if all(a%d for d in range(2,isqrt(a)+1)))
@cache
def maybe(y):return all(y==z or y%z for z in small) and (y>2 and pow(2,y-1,y)==1)

def pricebank(a,b):
    assert b<a<=2*b
    groups=[];loss={}
    def put(y,h,u,v,M):
        if y<3 or not y%2 or y in (7,11,19,31,3229):return
        if (y.bit_length()-1)*h*b>=M.bit_length()*a:return
        if y**(h*b)>=M**a or not maybe(y):return
        z=y**h
        if X*(D//gcd(z,D))*z>B:return
        # include multiple depths at same base as distinct bounds (safer but weaker); per cell group maxima below
        loss[(y,u,v)]=F(M**a,z**b)
    for u,(m,aa) in enumerate([(1,[0]),*lift(p,3,268)]):
        for v,(n,bb) in enumerate(vc):
            M=m*n;inv=pow(m,-1,n)
            for x,y in product(aa,bb):put(x+m*((y-x)*inv%n),2,u,v,M)
    groups.append(loss);loss={}
    for t,coord,need,os in [(p,0,268,(5,15)),(s,1,101,(269,807))]:
        for o in os:
            h=o-3;top=root(t**(a*need)-1,b*h)
            if top<1000000:
                for y in range(3,top+1,2):
                    if pow(y,o,t)!=1 or any(pow(y,d,t)==1 for d in range(1,o) if o%d==0):continue
                    m=1
                    for k in range(1,need+1):
                        m*=t
                        if pow(y,o,m)!=1:break
                        put(y,h,k if not coord else 0,k if coord else 0,m)
            else:
                for k,(m,aa) in enumerate(lift(t,o,need),1):
                    for y in aa:put(y,h,k if not coord else 0,k if coord else 0,m)
        groups.append(loss);loss={}
    return groups

def cut(a,b,gg):
    # round each local factor up in chunks of 1/128 log2 unit; no floating point.
    banks=[]
    for g in gg:
        bank=defaultdict(dict)
        for (y,u,v),frac in g.items():
            # ceil(log2(loss)) only once per base; shifts safe.
            f=frac**16;k=f.numerator.bit_length()-f.denominator.bit_length()
            k+=int(f.numerator>(f.denominator<<k));bank[y][u,v]=k
        banks.append(bank)
    def total(u,v):
        return sum(max((k for (i,j),k in pos.items() if i<=u and j<=v),default=0) for bank in banks for pos in bank.values())
    M=p**268*s**101;cells=set()
    need=0
    for i in range(1,269):
        for j in range(1,102):
            m=p**i*s**j;q=2*m-1
            if m>10**100:cells.add((i,j));continue # old high dual result Lq^10>2Bm plus verified interior absence (old 26190)
            u,v=268-i,101-j
            k=total(u,v)
            if ((X*q**5)**b*(M//m)**a)**16 > (B**(16*b)<<k):cells.add((i,j))
    return cells
if __name__=='__main__':
    assert __debug__;a,b=map(int,sys.argv[1:]);gs=pricebank(a,b);c=cut(a,b,gs);print('price',a,b,'records',[len(g) for g in gs],'high-dual closed (inc historical >1e100)',len(c),'worst open m',max((p**i*s**j,i,j) for i in range(1,269) for j in range(1,102) if (i,j) not in c)[1:],flush=True)
