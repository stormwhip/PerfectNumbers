"""Supersede sqrt(Z) by Z with a small explicitly checked Euler discount. No unknown prime divisor needed."""
from pathlib import Path
import sys,json
from math import gcd,prod,isqrt
from functools import cache
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from Root31Emit import lift,p
from Root31Arithmetic import hs,HIST,S,val,prime
@cache
def rho(h):
 # Determine how small an actual z|Z can be relative to 331^k via complete progression of divisors up to a fixed ratio times 331^k. For k with z>M, only finitely many candidates z<=a*M are tested per root. No probabilistic cancellation.
 a=100;d=json.loads(HIST.read_bytes());roots=d.get(str(h),{'roots':[3]})['roots'];A=3*S(p,h);Z=A//prod(q**val(A,q) for q in roots);n=0
 for m,rr in lift(max(hs)-1)[:h-1]:
  for y,o in rr:
   if o==1:continue
   # Distinct root Z prime z has z=1 mod 2(h+1) too, and odd.
   l=2*(h+1);u=y+m*((1-y)*pow(m,-1,l)%l)
   for z in range(u,min(a*m,Z)+1,m*l):
    if z>1 and Z%z==0:raise ValueError((z,m));n+=1
 return Z
# Any z in the anonymous block is >10^8 and z=1 mod 2(h+1). For every emitter, to prove external output >=z^c /Dloc, must not absorb more than the surplus e-c, if c=e this forces p-adic cap at defect cost. Instead use total component mass and emitted mass as TWO separate divisors via squared parity debt.
def run():
 for h in hs:
  Z=rho(h); print(h,len(str(Z)),flush=True)
if __name__=='__main__':assert __debug__;run()
