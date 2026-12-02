"""Independent all-order proof for (11,18):f=30,k=22, Euler exponent >=5.
Rebuild prime-field roots using a separately chosen generator, single- and double-coordinate CRT,
and greatest integer roots, without importing discovery lifts or their memoized blocks.
"""
from pathlib import Path
from math import gcd,prod,lcm
from functools import cache
import sys,json
H=Path(__file__).resolve().parent;R=H.parents[1];sys.path.insert(0,str(R/'Research/CrossKeys2400'));import Verify as V
T=6115909044841454629;Z=3349427;F=[{2:2,3:3,7:1,11:1,19:1,37:1,590077:1,1772893:1},{2:1,31:1,89:1,607:1}];Q=[T,Z];D=[29,21];W=[2,5];B=10**2400
@cache
def divisors(i):return tuple(k for k in range(2,5100) if (Q[i]-1)%k==0)
@cache
def lifted(i,o,cap):
 q=Q[i];g=next(z for z in range(101,999) if all(pow(z,(q-1)//p,q)!=1 for p in F[i]));u=pow(g,(q-1)//o,q);r=1;rs=[]
 for h in range(1,o+1):
  r=r*u%q
  if gcd(h,o)==1 and r<=cap:rs.append(r)
 assert r==1; m=q;out=[]
 for b in range(D[i]):
  if not rs:break
  out.append((m,rs));rr=[]
  for r in rs:
   e=(pow(r,o,m*q)-1)//m;v=r+m*((-e*pow(o*pow(r,o-1,q),-1,q))%q);assert v%m==r and pow(v,o,m*q)==1
   if v<=cap:rr.append(v)
  m*=q;rs=rr
 return out
@cache
def strict_root(n,k):
 lo=0;hi=1<<((n.bit_length()+k-1)//k)
 while hi-lo>1:
  mid=(hi+lo)//2
  if mid**k<n:lo=mid
  else:hi=mid
 assert lo**k<n<=(lo+1)**k;return lo

def check():
 assert __debug__;V.bind(R);rows=[(11,18),(T,30),(Z,22)]; X,D0,_,_,bad=V.state(rows);assert not bad and V.sigma(11,18)==T and V.sigma(T,30)%Z==0;S=prod(V.sigma(q,e) for q,e in rows);assert [30-V.value(S,T),22-V.value(S,Z)]==D
 for i,q in enumerate(Q):assert V.PrimeCheck.prime64(q) and all(V.PrimeCheck.prime64(p) for p in F[i]) and q==prod(p**k for p,k in F[i].items())+1
 assert 3**5099>B and min(Q)>5099
 def can_prime(p,eu):return p>=3 and p%2 and p not in [7,11,19,T,Z] and (not eu or p%4==1) and pow(2,p-1,p)==1
 counts=[]
 for euler in [False,True]:
  seen=0
  for o in [0,*divisors(0)]:
   for u in [0,*divisors(1)]:
    if o==u==0:continue
    L=lcm(o or 1,u or 1)
    if L>5099 or ((L%4==0) if euler else (L%2==0)):continue
    a=L-1
    while euler and (a<5 or a%4!=1):a+=L
    if a>=5099:continue
    target=prod(Q[i]**(D[i]*W[i]) for i,x in enumerate([o,u]) if x)
    if (5 if euler else 3)**a>=target:continue
    hmax=strict_root(target,a);assert a>=max(W[i] for i,x in enumerate([o,u]) if x)
    for m,A in (lifted(0,o,hmax)if o else [(1,[0])]):
     for n,C in (lifted(1,u,hmax)if u else [(1,[0])]):
      h=strict_root(m**2*n**5,a);assert h<m*n
      for x in A:
       for y in C:
        if x>h or y>h:continue
        v=(y+n*((x-y)*pow(n,-1,m)%m)) if m>1 else y;seen+=1
        assert v>h or not can_prime(v,euler),(v,o,u,m,n)
  counts.append(seen)
 w=X*T**58*Z**105;assert w>B;return dict(key=[11,18],f=30,second=22,euler_alpha='>=5',orders_and_lifts='complete',supplies=D,weights=W,loss=[1,1],floor=len(str(w))-1,candidates_tested=counts)
if __name__=='__main__':print(json.dumps(check(),indent=2))
