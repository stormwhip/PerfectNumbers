"""External scope role terminal: for each unresolved scope derive multiplier cap, then use conditional order plus gcd with scope for roots (or no-order)."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from RobustEnd import *
from math import isqrt
@cache
def factors(o):return tuple(p for p in sieve(o) if o%p==0)

def scan(c,scope,floor,fast=True,lim=10**7):
 # floor bound for fixed q0, all actual q scale by q². N>=10^floor*(q/q0)^2. Exact power floor suffices.
 if floor>2400:return ('direct',0)
 cap=(isqrt(10**(2400-floor)*(2*c.m0*X-1)**2)+1)//(2*X)
 if cap>lim:return ('large',cap)
 # For each m can test gcd(scope, r^o-1 mod q)? scope unknown primes r. But r<Q and thus from exact roots; r|scope checked explicitly.
 live=bytearray([1])*(cap+1)
 for p in [2,3,7,11,13,19,31,*cells[c.cell]['absent_extra']]:live[::p]=bytes(len(live[::p]))
 for p in sieve(50000)[2:]:
  a=pow(2*X,-1,p);live[a::p]=bytes(len(live[a::p]))
 power=pow
 if fast:
  sys.path.insert(0,str(HERE.parents[1]/'UnifiedEvening2400/E/Deep3'));from FastMod import pp;power=pp
 q0=2*c.m0*X-1;maxbox=10**(2401-floor)*q0 # since N >= scope_relaxed_ext_bound(q0) * q/q0 * r^h/(2q0/3)
 assert 5**2000>maxbox
 count=0
 for m in range(c.m0,cap+1,2):
  if not live[m]:continue
  q=2*m*X-1
  if power(2,q-1,q)!=1:continue
  box=maxbox*q0//q;assert q**4>box
  for o in range(5,2000,2):
   if 5**(o-1)>box:break
   if o%3==0 or (q-1)%o:continue
   for b in range(2,501):
    u=power(b,(q-1)//o,q)
    if pow(u,o,q)==1 and all(pow(u,o//p,q)!=1 for p in factors(o)):break
   else:raise ValueError('no generator')
   r=1
   for j in range(1,o):
    r=r*u%q
    if gcd(o,j)==1 and r>=5 and scope%r==0 and r**(o-1)<=box:raise ValueError(('candidate',m,o,r))
   count+=1
 return ('closed',cap,count)
