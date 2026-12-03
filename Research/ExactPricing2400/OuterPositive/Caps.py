"""Exact class caps for exterior Euler fifth-power origin with positive return."""
from collections import Counter
from functools import cache
from itertools import product
from math import gcd
from pathlib import Path
import sys

H=Path(__file__).resolve().parent
R=H.parents[1]
sys.path.insert(0,str(R/'Dec04Frontier2400'))
import NearOrigin31 as n
P,S=n.P,n.S
T=10**8
ROUGH=10**11+1
PREMIUM=10**42
REFUNDS=n.REFUNDS
BASE=n.X**40*n.D**5*n.Y**78*PREMIUM**40


def need(ok,msg):
    if not ok:raise ValueError(msg)


def valuation(x,p):
    j=0
    while x%p==0:
        x//=p;j+=1
    return j


def ceildiv(a,b):return -(-a//b)


def iroot(N,h):
    lo,hi=0,1<<ceildiv(N.bit_length(),h)
    while hi-lo>1:
        m=(hi+lo)//2
        if m**h<=N:lo=m
        else:hi=m
    need(lo**h<=N<hi**h,'root')
    return lo


@cache
def loss(i,j):
    return (n.getk(n.bank(),268-i,101-j)+15)//16


def order_roots(t):
    return tuple(r for r in range(2,t-1) if pow(r,6,t)==1)


@cache
def lifts(t,h):
    if h==1:return order_roots(t)
    z=t**(h-1);m=z*t
    ans=tuple(r+z*(-((pow(r,6,m)-1)//z)*pow(6*pow(r,5,t),-1,t)%t)
              for r in lifts(t,h-1))
    need(len(ans)==4 and all(0<r<m and pow(r,6,m)==1 for r in ans),'Hensel lift')
    return ans


def crt(a,m,b,d):
    need(gcd(m,d)==1,'CRT requires disjoint factors')
    return a+m*((b-a)*pow(m,-1,d)%d) if d>1 else a


def rate_caps():
    # Nielsen Lemma 3.3 for both targets. For any actual order 3/6,
    # k=v_t(sigma) with no length shift, and t^k <= t^2*q.
    need((n.X*10**5000)>n.B,'Euler Nielsen cutoff')
    K=loss(0,0)
    general=iroot((n.B**40<< (2*K))*(P*S)**156//BASE,44)
    return general


def height_cap(t,q):
    k=0
    while t**(k+1)<=t*t*q:k+=1
    return k


def affordable(i,j):
    m=P**i*S**j
    return iroot((n.B**40<<(2*loss(i,j)))*m**78//BASE,200)


def admissible_classes():
    need(__debug__,'assertions required by historical bank')
    need(n.prime(P) and n.prime(S) and 7 not in (P,S) and max(P,S)<10**4,'invalid Nielsen targets')
    need(all(q%4!=1 or gcd(q+1,P*S)!=1 or gcd(n.sig(q),n.BANS)!=1 or gcd(n.sig(q),P*S)==1
             for q in REFUNDS),'a rebate vertex could be the Euler row')
    need([r for r in range(1,7) if n.sig(r)%7]==[1], 'modulo 7')
    need(len(order_roots(P))==len(order_roots(S))==4,'order coverage')
    general=rate_caps()
    classes={}
    for i,j in product(range(1+min(268,height_cap(P,general))),range(1+min(101,height_cap(S,general)))):
        if not (i or j):continue
        hi=min(general,affordable(i,j)); m=P**i*S**j
        lo=max(T+1,P**max(i-2,0),S**max(j-2,0))
        if lo>hi:continue
        l=[crt(a,P**i,b,S**j) for a,b in product(lifts(P,i) if i else (0,),lifts(S,j) if j else (0,))]
        step=28*m
        # q=1 mod28: imposed by q=1 mod4 and banning Φ3/Φ6 at 7.
        progressions=[]
        for a in l:
            b=crt(a,m,1,28)
            start=b+ceildiv(lo-b,step)*step
            if start<=hi:
                progressions.append((start,step,hi))
        if progressions:
            classes[i,j]=progressions
    return general,classes


def main():
    general,classes=admissible_classes()
    z={k:sum((c-a)//b+1 for a,b,c in rows) for k,rows in classes.items()}
    print('uniform upper bit length',general.bit_length(),'class windows',len(z),'progression reps',sum(z.values()))
    for k,v in sorted(z.items()):print(k,v,'cap',max(c for a,b,c in classes[k]))


if __name__=='__main__':
    main()
