"""Upper bounds for Euler exponents where Euler supplies the one unfunded t unit of cell (2,2)."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Route486 import *
from functools import cache
M=4*s*t

def cap(A,d):
 n=1;lo=0;hi=2
 while hi**d<=A:hi*=2
 while lo+1<hi:
  m=(lo+hi)//2
  if m**d<=A:lo=m
  else:hi=m
 return lo

def routes(o):return sorted(r+t*((2*s-1-r)*pow(t,-1,4*s)%(4*s)) for r in roots(o))

def test(o,h,K=1000000):
 # All h compatible: v2(sigma(q^h))=1; its 7 part <=(q²+q+1)(h+1)<3q²(h+1)/2.
 # X D q^(h−c) sigma(q^h)/(2*7^u*s*t) |N, c=vq(D). Also q>=q0, q^c<=D.
 m=routes(o);q0=min(m);exp=2*h-2;assert exp>0
 ub=cap(3*(h+1)*s*t*B//X,exp)
 if ub<q0:return 'global',0
 n=0
 # Split q outside D vs inside. Every prime in the last two outputs is <3e15 or rational certified label.
 # The only large anonymous block is Phi487(7)/(s*t), whose prime divisors are 1 mod 974, never q=487.
 A=sig(7,486)//(s*t);Y=sig(s,2)*sig(t,2)
 assert A%487 and D==A*Y
 outcap=cap(3*(h+1)*s*t*B//(X*D),exp)
 # Nontrivial high fixed q is first tested with its exact inside/outside valuation, so small q|Y must not be lost.
 from math import gcd
 paths=[(q,M,min(ub,max(outcap,Y))) for q in m]
 if Y>outcap:
  # Instead of a broad Y bound, factor the entirely known emitted Y for its sole large prime.
  assert Y==3*367*5779*57649*503520251634863227
  assert all(p%4!=1 or (p+1)%s for p in (3,367,5779,57649,503520251634863227)) and all(all(p0%i for i in range(2,isqrt(p0)+1)) for p0 in (3,367,5779,57649))
  # Largest integer 5035... prime is historical fixed-row certificate; replay 64-bit deterministic MR here.
  p0=503520251634863227;v=p0-1;k=0
  while not v%2:v//=2;k+=1
  assert all(pow(a,v,p0)==1 or any(pow(a,v*2**j,p0)==p0-1 for j in range(k)) for a in [2,325,9375,28178,450775,9780504,1795265022])
  paths=[(q,M,min(ub,outcap)) for q in m]
 for q in m:
  g=gcd(M,974);step=974//g
  if (1-q)%g==0:paths.append((q+M*(((1-q)//g)*pow(M//g,-1,step)%step),M*step,ub))
 if any((end-q)//step+1>K for q,step,end in paths):return 'wide',None
 for q,step,end in paths:
  while q<=end:
   n+=1
   if (q+1)%s**2!=0 and all(q%p for p in (3,5,7,11,13,17,19)) and pow(2,q-1,q)==1:
    y=sig(q,h);c=0;v=D
    while v%q==0:v//=q;c+=1
    if c<=h and y%5 and y%19 and y%(s*s) and y%(t*t):
     for p in (2,7,s,t):
      while y%p==0:y//=p
     if X*D*q**(h-c)*y<=B:return 'open',n
   q+=step
 return 'closed',n

def main():
 assert __debug__;run()
 for o in [2,3,6]:
  # q^h alone bounds h; broad 400 is safe for these q.
  q=min(routes(o));assert q**400>B
  prev=0;cnt=0;snap=[]
  for h in reversed(range(1,401,4)):
   if (h+1)%o:continue
   if h==1:break
   v,n=test(o,h)
   if v in ('wide','open'):prev=h;break
   cnt+=n;snap.append((h,v,n))
  print(o,'remaining <=',prev,'tested',cnt,'last cases',snap[-6:])
if __name__=='__main__':main()
