"""Terminal narrow Euler-five, b=61,w=73 positive-square y=13 bucket. No graph files; all small negative squares ruled out by exact factor support."""
import sys
from pathlib import Path
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parent));from Stripped import A,C,K,X,B,possible,Q,gcd,primes
from CompleteSquares import all_outputs
from math import prod
M=2000000;J=lambda x:Q(x*x+x+1,x*x)
def run():
 # No need to prove every up-to-M high input misses A if we certify the possible generic return by sigma order instead: here use the full modular sweep, and all true children of small squares.
 # To avoid sweeping all integers, enumerate only those primes that could affect this terminal abundance: g itself <=domain or a child of a hypothetically allowed square x.
 F=all_outputs(M);fixed={3,31,3229,13,61,73}; suspect={};
 # Euler5 emits one of two threes; 13 uses second; only negative ordinary square sources left.
 for x,ds in F.items():
  if x%3!=2 or x==5:continue
  R=ds-fixed
  if not R:raise AssertionError(('possible free square',x))
  if len(R)==1 and not (R&{7,11,19}):
   g=next(iter(R));suspect.setdefault(g,[]).append(x)
 # Small g has to pay itself; if g is huge, only need cover lower-cost negative sources, but certifying all 150k small primes is still feasible.
 gs=set(suspect)|set(F);gs-=fixed|{5,7,11,19};assert all(possible(g,0)==1 for g in gs)
 # g is now >M and cannot be the unlisted child of any small negative square. Only large square rows remain.
 upper=Q(13,9)*Q(6,5)*Q(31,30)*Q(3229,3228)*J(13)*Q(61,60)*Q(73,72)*Q(M+1,M);n=0
 while X*(M+1)**(2*(n+1))<=B:n+=1
 upper*=J(M+1)**n
 assert upper<2;print('61/73 terminal: labels',len(gs),'large rows',n,'upper',float(upper));return upper
if __name__=='__main__':run()
