"""Unit weight at the fixed 331 column, ordered source powers, no anonymous/forest overlap assumed."""
from pathlib import Path
from math import prod,gcd,isqrt
from functools import cache
import sys,json
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from Root31Emit import lift
from Root31Arithmetic import hs,HIST,S,val,prime,B,RT
p=331;D=2;A=5 # weight 5/2 against source exponents, cubic exceptional bases swept to bound
@cache
def bank(maxh,a,b):
 # use separate groups by exact order. One row has only one order, and length valuations in h+1 handled independently. At positive deficit y^((o-1)b)<(p^k)^a. For o=3 and a>2b many representatives! Instead derive stronger order3 via y^2+y+1 >= p^k, so weight >2 can't enumerate freely without height cutoff; restrict <=2.
 assert a<=2*b
 result={}
 for k,(m,rr) in enumerate(lift(maxh),1):
  for y,o in rr:
   if o<=1 or o%2==0 or y in (1,7,11,19,31,p) or not y%2:continue
   if y**((o-1)*b)>=m**a:continue
   if any(y%r==0 and y!=r for r in (3,5,13,17,23,29,37,41,43,47)):continue
   if pow(2,y-1,y)!=1:continue # only keep putative primes; not asserted prime
   if gcd(S(y,o-1),7*11*19)>1:continue # any row supplying via this o would be forbidden
   result.setdefault(y,[]).append((k,m**a,y**((o-1)*b)))
 return result
# For ordinary rows, charging y^e toward p^(a v/b) costs only precomputed U. Fixed root 31^2 already supplies one. Euler may occupy many 331 returns via q+1; treat as actual cost once, do not charge as ordinary.
def run():
 out=[];a,b=2,1;bank0=bank(max(hs),a,b)
 for h in hs:
  X=31**2*p**h;Z=3*S(p,h);D=Z;L=X*Z;G=p**(h-1);u=prod(max([1]+[(n+d-1)//d for k,n,d in v if k<=h-1]) for v in bank0.values());
  # Euler q^a true orbits as free residue? For any Euler component, p-return v obeys sigma<=5/4*q^alpha => q^alpha>=4g/5. In combination with ordinary w=2, baseline worst if all necessary supply via Euler. Also q divides N, if q not fixed A, its true emission may be separately bounded.
  # Euler minimized using q from root of z^330 mod p^k. Constrain q cost (combined power/collateral). For capacity j, if actual e+1 includes an LTE p factor, e>=329, cost handles p-factors. For any actual q, order o divides 330, even/odd allowed; exponent e=1 mod4. At j>0 if j exclusively from LTE then q^e>=p^(2j), handled via free U; else choose primitive depth k<=j; handle extra p^(j-k) by extra 330 per length.
  def lower_for_j(j):
   if j==0:return 1
   # q may be Euler at any prime. p^j | sigma(q^alpha) forces q^alpha >= (4/5)p^j. Without easy CRT enumeration, this weak bound can still be paired with exact output stripping and exterior collateral.
   return (4*p**j+4)//5
  # Numeric test charging X * ordinary * Euler versus standalone exact prefix. Can't multiply D (might overlap ordinary supplier inputs). For q splits, max X D, (4/5)X p^(2(h-1)-j)/U. Worst j=h-1.
  out.append({'h':h,'root_only_floor':len(str(max(L,X*lower_for_j(h-1)//u)))-1,'loss_digits':len(str(u))})
 print(out)
if __name__=='__main__':assert __debug__;run()
