"""All ordinary sources, joint cubic CRT with no Euler-square atom; W=2 price only."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Emitter import *
from fractions import Fraction as F
from itertools import product
from math import prod,lcm
# Choose the strongest price for which testing losses uses only first residues, and filter all Fermat nonprimes.
def lifts(t,o,n):
    r=[y for y in range(1,t) if pow(y,o,t)==1 and all(pow(y,o//d,t)!=1 for d in range(2,o+1) if o%d==0 and all(d%e for e in range(2,isqrt(d)+1)))];m=t
    for _ in range(n):
        yield m,r
        M=m*t
        r=[y+m*(-((pow(y,o,M)-1)//m)*pow(o*pow(y,o-1,t),-1,t)%t) for y in r];m=M

def price():
    orders=((3,5,15),(3,269,807)); needs=(268,101);loss={};Rsmall=(3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97)
    def add(y,h,M):
        if y<=2 or y%2==0 or y in (7,11,19,p,s) or (y>3 and (y.bit_length()-1)*h >= 2*M.bit_length()):return
        z=y**h
        if z>=M*M or X*(D//gcd(z,D))*z>B:return
        if any(y!=t and y%t==0 for t in Rsmall):return
        # Fermat only for genuinely deficient positions; retain pseudoprimes as relaxation
        if pow(2,y-1,y)!=1:return
        loss[y]=max(loss.get(y,F(1)),F(M*M,z))
    for a,b in product(orders[0],orders[1]):assert (2 if 3 in (a,b) else 0)+sum(o-3 for o in (a,b) if o!=3)<=lcm(a,b)-1
    def cub(t,k):return [(1,[0]),*lifts(t,3,k)]
    for u,aa in cub(p,268):
        for v,bb in vc:
            m=u*v;inv=pow(u,-1,v)
            for a,b in product(aa,bb):add(a+u*((b-a)*inv%v),2,m)
    acc=prod(loss.values());counts=[len(loss)];loss.clear()
    for t,os,k in zip((p,s),orders,needs):
        for o in os[1:]:
            # y^(o-3) < t^(2k). Find every possible y by bare size or Hensel when it is cheaper.
            h=o-3;ymax=root(t**(2*k)-1,h)
            if ymax<1000000:
                for y in range(3,ymax+1,2):
                    z=pow(y,o,t**k);b=0
                    if pow(y,o,t)!=1 or any(pow(y,i,t)==1 for i in range(1,o) if o%i==0):continue
                    while b<k and (z-1)%t**(b+1)==0:b+=1
                    add(y,h,t**b)
            else:
                for m,aa in lifts(t,o,k):
                    for a in aa:add(a,h,m)
        counts.append(len(loss));acc*=prod(loss.values());loss.clear()
    return -(-acc.numerator//acc.denominator),counts
vc=[(1,[0]),*lifts(s,3,101)]
if __name__=='__main__':assert __debug__;u,c=price();print('U=',u,'counts=',c)
