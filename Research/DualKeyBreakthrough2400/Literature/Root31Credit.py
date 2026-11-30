"""A per-row fallback if one putative square-divisor CRT progression is too wide: use proven bound y>=331^k and square-support height."""
from pathlib import Path
import sys,json
from math import gcd,prod,isqrt
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from Root31Emit import lift
from Root31Arithmetic import B,hs,HIST,S,val,RT
from Root31Coupled import ap,iroot
# non-negative price test for all labelled returns with exact depth greater than threshold. Unresolved cases included at worst nonzero loss, not discarded.
def width(Z,ell,kmax):
 # Very sharp direct test only at first few multiples of (331^k)^1.04, but high k with modulus >=sqrt(Z) cannot have any r²|Z.
 mlist=lift(max(hs)-1);loss=0;tests=0;crits=[]
 for k,(m,rr) in enumerate(mlist[:kmax],1):
  if m>isqrt(Z):break # singleton case proven cheaper and all r satisfying r>=m are then not repeated
  for y,o in rr:
   if o!=3:continue
   M=2*ell*m;lo=1+2*ell*((y-1)*pow(2*ell,-1,m)%m);lo+=M*max(0,(RT+1-lo+M-1)//M)
   if lo>isqrt(Z):continue
   # For each repeated triple-depth supplier with actual e>=2, bound loss for ideal weight lambda=3/4 by factor <= m/sqrt(r). Squared denominator actual loss ratio at most m²/r. Further losses for o>=5 vanish under m<=r, with sufficient separation for LTE bits.
   # May be many distinct r at same primitive depth and residues. Instead use shared column capacity k1+...<=h-1. Find per-unit flow loss exponent with an explicit complete cut below minimal tested height.
   start=lo;n=0
   while n<100 and start<=isqrt(Z):
    assert Z%(start*start);start+=M;n+=1
   # For real r^2|Z in this class r>=start; if all excluded, none.
   tests+=n
   if start<=isqrt(Z):crits.append((k,m,start))
 return tests,crits

def go():
 rows=[];d=json.loads(HIST.read_bytes())
 for h in hs:
  ls=d.get(str(h),{'roots':[3]})['roots'];A=3*S(331,h);Z=A//prod(p**val(A,p) for p in ls);tests,crt=width(Z,h+1,h-1)
  # Bound product of all losses via knapsack on EXACT shared 331 capacity, counting classes repeatedly safe. Use conservative integer ratio with floor r lower bound.
  vals={}
  for k,m,r in crt:vals[k]=max(vals.get(k,1),(m*m+r-1)//r)
  dp=[1]*h
  for k,ratio in vals.items():
   for j in range(k,h):dp[j]=max(dp[j],dp[j-k]*ratio)
  U=max(dp);num=(31**2*331**h*A)**4*Z**3;den=(2*31**2)**4*U**2;floor=(len(str(num//den))-1)//4
  print(h,tests,len(crt),len(str(U))-1,floor,flush=True);rows.append({'h':h,'checked':tests,'classes':len(crt),'loss_floor':len(str(U))-1,'floor':floor})
 return rows
if __name__=='__main__':assert __debug__;go()
