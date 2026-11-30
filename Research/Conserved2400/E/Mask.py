"""A forced abundance mask on exact-prefix forests (no independent-prime assumptions)."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));from Probe import *
from math import gcd
from fractions import Fraction
from Leaf import sig
from Cross import graph as donor_graph

def mask(pk):
 s=C.State(pk);fixed=s.rows;known={p for p in set(FACT.get(pk[1][1],[])+ROOT+SMALL) if p not in fixed and not s.D%p};I=Fraction(prod(sig(p,e) for p,e in pk),s.X)
 def abundant(ps):
  # At least exponent 1 on every present prime, even exponent >=2 on all except at most one Euler row.
  plain=I*prod(Fraction(sig(p,2),p*p) for p in ps)
  return plain>2 and (s.fixed_euler or all(plain*Fraction(p*(p+1),sig(p,2))>2 for p in ps if p%4==1))
 return tuple(p for p in SMALL[:25] if p not in set(fixed)|known|set(s.bad) and abundant(known|{p}))

def masked(f,k,pk,verbose=True):
 bad=mask(pk);s=C.State(pk,absent=bad);r,e=donor_graph(s);r=sorted(set(r)|{p for p in FACT[f]+ROOT+SMALL if p not in s.rows and not s.D%p});e=[(p,z) for p,z in e if p not in r];hd=tr['head'];C.validate_forest(s,r,e,hd,check);a=C.Forest(s,r,e,hd).lower()[0];b=exact_absence_bound(pk,r,e,hd,s.bad,B) if a>B else a
 if verbose:print('MASK',f,k,'forbid',bad,'floor',len(str(min(a,b)))-1,'WIN',min(a,b)>B,flush=True)
 return min(a,b)
if __name__=='__main__':
 assert __debug__
 for f in map(int,sys.argv[1:]):
  opts,_=child_domain([(7,34),(T,f)],(19,),Q[f]);
  for k in {4:[22,20,18,16,14,13,12,10,9,6,5,4,2,1],6:[16,12,10,8,6,4,2]}[f]:masked(f,k,opts[str(k)])
