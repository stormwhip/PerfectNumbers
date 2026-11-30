"""Reserve a part of every small ordinary input; produce extra joint-price exception bills."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Joint import *
from fractions import Fraction as F
from collections import defaultdict
from math import lcm
T=10**8
# 31/3229 lengths: reserve 1/2 the exponent for actual T-small reciprocal-cost proof; remainder uses joint price.
# For h<=5030 all b_LTE contributions paid by (L extra). Thus only h=base budget pieces (ord-1) needed.
# Generate only the deficient y classes up to 1e8; CRT cost ceiling min(T,M^(a/(b*(1-f)))).
def reserve(a,b,tn,td):
    g=defaultdict(dict);w=td-tn
    def add(y,h,i,j,m):
        if y>=3 and y%2 and y not in (7,11,19,31,3229) and y<=T and y**(h*b*w)<m**(a*td) and all(y%k for k in range(2,isqrt(y)+1)):
            v=F(m**(a*td),y**(h*b*w));g[y][i,j]=max(g[y].get((i,j),0),v)
    # union of all cubic roots: for large m where bound includes T restrict loops to present representatives
    for i,(u,aa) in enumerate([(1,[0]),*lifts(p,3,268)]):
        for j,(v,bb) in enumerate(vc):
            if not (i or j):continue
            m=u*v;inv=pow(u,-1,v);top=T if T**(2*b*w)<m**(a*td) else root(m**(a*td)-1,2*b*w)
            for x,y in product(aa,bb):
                r=x+u*((y-x)*inv%v);r+=m*(r%2==0)
                for z in range(r,top+1,2*m):add(z,2,i,j,m)
    allg=[g];g=defaultdict(dict)
    # direct for large order when T^(hw) is huge. Early stop after saturated modulus exceeds floor bound and y>T for each root? use cap by Nielsen? instead enumerate congruence roots modulo t first up to T only for orders whose h allows a loss at k.
    for t,cap,os in [(p,268,(5,15)),(s,101,(269,807))]:
        for o in os:
            h=o-3
            if T**(h*b*w)>=t**(cap*a*td) and root(t**(cap*a*td)-1,h*b*w)<100000:
                ymax=root(t**(cap*a*td)-1,h*b*w)
                for y in range(3,ymax+1,2):
                    if pow(y,o,t)!=1 or any(pow(y,d,t)==1 for d in range(1,o) if o%d==0):continue
                    for k in range(1,cap+1):
                        m=t**k
                        if pow(y,o,m)!=1:break
                        add(y,h,k if t==p else 0,k if t==s else 0,m)
                continue
            for k,(m,rr) in enumerate(lifts(t,o,cap),1):
                top=T if T**(h*b*w)<m**(a*td) else root(m**(a*td)-1,h*b*w)
                for r in rr:
                    if r>top:continue
                    r+=m*(r%2==0)
                    for y in range(r,top+1,2*m):add(y,h,k if t==p else 0,k if t==s else 0,m)
        allg.append(g);g=defaultdict(dict)
    return allg
if __name__=='__main__':
    a,b,tn,td=map(int,sys.argv[1:]);gs=reserve(a,b,tn,td);print([len(g) for g in gs],len(str(prod(max(u.values()) for g in gs for u in g.values()).numerator)),flush=True)
