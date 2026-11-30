"""Quadratic external emitter: exact two-variable norm partition. Never assumes m or cofactor prime.
Default s>=496; --three additionally uses canonical 3-in support mass and j>=48 for s>=162.
"""
from pathlib import Path
from math import gcd,isqrt
from functools import cache
import argparse,sys
X=7**906;A=(7*X-1)//6;B=10**2400;C=10**7;H=Path(__file__).resolve().parent
@cache
def primes(N):
 b=bytearray([1])*(N+1);b[:2]=bytes(2)
 for p in range(2,isqrt(N)+1):
  if b[p]:b[p*p::p]=bytes((N-p*p)//p+1)
 return [i for i,t in enumerate(b) if t]

def nth(n,k):
 if n<=1:return n
 a=1<<((n.bit_length()+k-1)//k)
 while True:
  b=((k-1)*a+n//a**(k-1))//k
  if b>=a:return a
  a=b
@cache
def setup(s,j):
 t=1;mods=[];Z=7**j
 while t<s+j:
  t=min(2*t,s+j);N=7**t;mods.append((N,4*Z%N))
 return Z,mods

def representatives(s,j,w):
 # Compute both roots of (2r+1)^2 = -3-4*7^j*w (mod 7^(s+j)) by inverse square root.
 Z,mods=setup(s,j); y=4 # (-3)*4^2 = 1 mod 7
 for n,c in mods:
  t=3+c*w;u=(y*(3+t*y*y))%n;y=(u+(n if u&1 else 0))>>1
 z=(-y*t)%n;r=z-1;r=(r+(n if r&1 else 0))>>1
 return (r,n-1-r,n)

@cache
def dual():
 sys.path.insert(0,str(H.parent/'Lead'));from Color import loss,positive_loss
 return loss(906)**30*positive_loss(906,8,7)

def scan(s,three=False,fast=False,cutmax=4000000,color=False):
 power=pow
 if fast:
  sys.path.insert(0,str(H.parents[1]/'UnifiedEvening2400/E/Deep3'));from FastMod import pp;power=pp
 assert 345<=s<=710
 Y=7**s;Q=2*Y-1;j0=48 if three else 1;L=10**152 if three else 1
 if color:
  assert not three;d=dual()
  cn=7**(8*906+23*(906-s))*2**8*d.denominator;cd=B**8*3**8*d.numerator
  while cn*Q**16>cd*7**(15*j0):j0+=1
 # roughness and nonsquareness force extra C beyond A, independently of output receipt below
 assert A%5==2 and X*A*Y**4>B and Q**3*X*A*C*L>B
 # r^2 > 2 q*7^j*w/3. Also X A q r² m w | N; if r | m then q>=Y*r and r>Y and X A q r²>B.
 # q >= Q*m. Hence m³ w² 7^j <= 3B/(2XA Q²) and m² w 7^j <= 3B/(2XAC L Q²).
 E=(3*B)//(2*X*A*Q**2);D=(3*B)//(2*X*A*C*L*Q**2)
 top=0;Z=1
 while 7*Z<=D:top+=1;Z*=7
 if top<j0:return (0,0,0,0,0)
 # all j>=j0 share the same low-m scan: q|F(r) and r<q. Any real r is one of two primitive roots.
 z0=7**j0;M=isqrt(D//z0);T=min(M,max(1,nth(E//z0,5)))
 if color:
  # Over the m>T region the norm cutoff is monotone in j but the per-emitter dual cutoff is increasing in j.
  # Pick T by balancing the maximum feasible w over ALL j, never the optimistic minimum over j.
  levels=[(7**j,cd*7**(15*j)) for j in range(j0,top+1)]
  def fits(t):
   z=t+1;q=2*Y*z-1;w=z
   return all(Z*z**3*w*w>E or Z*z*z*w>D or cn*q**16*w**15>cost for Z,cost in levels)
  lo,hi=0,T
  while hi-lo>1:
   mid=(hi+lo)//2
   if fits(mid):hi=mid
   else:lo=mid
  T=hi
 if T>cutmax:raise ValueError(('unaffordable',s,T))
 live=bytearray([1])*(T+1)
 for p in primes(30000):
  if p in (2,7):continue
  a=pow(2*Y,-1,p)
  if a<=T:live[a::p]=bytes((T-a)//p+1)
 n0=n1=n2=0
 for m in range(1,T+1,6): # r has order 3 at q; m == 1 mod 3, odd
  if not live[m] or gcd(m,133)!=1:continue
  q=2*Y*m-1;box=B//(X*A*C*L*q);n0+=1
  for b in range(2,1000):
   u=power(b,(q-1)//3,q)
   if u!=1:break
  else:raise ValueError(('subgroup unavailable',s,m))
  if (u*u+u+1)%q:continue # proper counter-witness under q prime
  n1+=1
  for r in (u,q-u-1):
   if r<3 or r%2==0 or r*r>box or A%r==0:continue
   f=r*r+r+1
   if f%(q*z0):continue
   raise ValueError(('possible low multiplier',s,m,r))
 # Entire remaining M range: if m>T then w <= sqrt(E/[7^j (T+1)^3]). Also w <= D/[7^j (T+1)^2].
 wsum=0;jtested=0
 for j in range(j0,top+1):
  Z=7**j;W=min(isqrt(E//(Z*(T+1)**3)),D//(Z*(T+1)**2));
  if not W:break
  if color:
   W=min(W,nth((cd*Z**15)//(cn*(2*Y*(T+1)-1)**16),15))
   if not W:continue
  assert W<=cutmax,(s,j,W);jtested+=1
  # F(r) has only 1 mod3 prime factors apart from a single 3; no other factors 2 mod 3 may occur.
  mask=bytearray([1])*(W+1);mask[::9]=bytes(W//9+1)
  for p in primes(min(3000,W)):
   if p%3==2 or p in (7,19):mask[::p]=bytes(W//p+1)
  if color:
   mask[::3]=bytes(W//3+1)
  for w in range(1,W+1,2):
   if not mask[w]:continue
   wsum+=1;a,b,n=representatives(s,j,w);box=B//(X*A*C*L*(2*Y*(T+1)-1));assert n*n>box
   for r in (a,b):
    if r<3 or r%2==0 or r*r>box:continue
    n2+=1;f=r*r+r+1
    assert (f+Z*w)%n==0
    if f%(Z*w):continue
    q=f//(Z*w)
    if q%4!=1 or (q+1)%(2*Y) or (q+1)//(2*Y)<=T or A%r==0:continue
    if pow(2,q-1,q)!=1 or pow(2,r-1,r)!=1:continue
    raise ValueError(('possible norm hit',s,j,r,w,q))
 return (n0,n1,jtested,wsum,n2)

if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--color',action='store_true');a.add_argument('lo',type=int);a.add_argument('hi',type=int);a.add_argument('--three',action='store_true');a.add_argument('--openssl',action='store_true');a.add_argument('--cutmax',type=int,default=4000000);u=a.parse_args();assert __debug__ and u.lo<=u.hi
 for s in range(u.hi,u.lo-1,-1):print(s,*scan(s,u.three,u.openssl,u.cutmax,u.color),flush=True)
