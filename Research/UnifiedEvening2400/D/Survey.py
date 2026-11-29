"""Find real square-output paths in the bounded small-prime graph."""
from math import isqrt
from collections import defaultdict, deque
from fractions import Fraction
import json
from pathlib import Path
from sympy import primerange, factorint
P=Path(__file__).resolve().parent
LIMIT=30000
pr=list(primerange(3,LIMIT+1)); high={3,31,3229}; forb={7,11,19}
ed={x:sorted(int(y) for y in factorint(x*x+x+1) if y<=LIMIT and y not in high) for x in pr if x not in high|forb}
rev=defaultdict(list)
for x,ns in ed.items():
 for y in ns:rev[y].append(x)
def bad(q):
 b=set(forb); queue=deque(forb)
 while queue:
  y=queue.popleft()
  for x in rev[y]:
   if x!=q and x not in b:b.add(x);queue.append(x)
 return b
# If q does not interrupt graph, or q is any of the possible interrupting primes.
# Upper bound I(N) when every ordinary small square with a path to forbidden is removed.
# truncate elementary with rational factors; >LIMIT bases finite via N ceiling.
from functools import lru_cache
@lru_cache(None)
def upper(x): return Fraction(x,x-1)
X=31**268*3229**102
# Bound # rows external to X and >LIMIT using exponent 2 except Euler (count Euler separately).
large=0
while X*(LIMIT+1)**(2*(large+1))<=10**2400:large+=1
def abundance(b,q):
 a=upper(3)*upper(31)*upper(3229)*(upper(q) if q else upper(LIMIT+1))*upper(LIMIT+1)**large
 for x in pr:
  if x not in high|b and x!=q:a*=upper(x)
 return a
if __name__=='__main__':
 b=bad(None); print('base',large, len(b),float(abundance(b,None)),sorted(set(pr)-b-high)[:35]);
 cand=[x for x in pr if x not in high|forb and x%12==1 and not any((x+1)%f==0 for f in forb)]
 # q+1 forces (q+1)/2, recompute sigma closure with q exempt.
 out=[]; stats=defaultdict(int)
 for q in cand:
  b=bad(q)
  if any(f in b for f in factorint((q+1)//2)): stats['euler_forbidden']+=1;continue
  if abundance(b,q)<2:stats['abundance']+=1;continue
  out.append(q)
 print('cand',len(cand),'stats',dict(stats),'survivors',out)
 (P/'Edges.json').write_text(json.dumps({x:y for x,y in ed.items() if y},separators=(',',':'))+'\n')
