"""On promoted order-only cells, reconstruct every q and all possible internal-prime emitter residues; no candidate code."""
import json,sys
from pathlib import Path
from math import gcd,isqrt
from functools import cache
H=Path(__file__).resolve().parent;R=10**11+1;P,S=31,3229;X=P**268*S**102;A=(P**269-1)//30//S;C=(S**103-1)//3228;B=10**2400
@cache
def divisors(n):return [j for j in range(3,n+1,2) if n%j==0]
def blocked(q):
 assert q>max(A,C) and 2*X*A*C*q*q>3*B
 if pow(2,q-1,q)!=1:return True
 orders=set();k=2
 while X*q*R**k<=B:
  orders.update(d for d in divisors(k+1) if (q-1)%d==0);k+=2
 for d in orders:
  for a in range(61,2000):
   g=pow(a,(q-1)//d,q);res={pow(g,j,q) for j in range(d)}
   if len(res)==d and pow(g,d,q)==1:break
  else:raise AssertionError(('no generator',d))
  if any(R<=r<=max(A,C) and (A%r==0 or C%r==0) for r in res):return False
 return True
if __name__=='__main__':
 tab=json.loads((H.parent/'Theory/OrderSlit.json').read_bytes());Q=10**598-1;assert Q==int(tab['q_limit']);w=set(map(tuple,tab['order_only']));n=0
 if len(sys.argv)>1:
   d=json.loads((H.parent/'Theory'/sys.argv[1]).read_bytes());Q=10**d['exponent']-1;g=d['regions']['positive'];w=set(map(tuple,g['order']));tab={'already_fermat':g['fermat'],'fermat_pass_tested':g['passed'],'survive':[]};assert set(map(tuple,g['mass']))=={(i,j) for i in range(1,269) for j in range(1,102) if 2*P**i*S**j-1>Q}
 fr=set(map(tuple,tab['already_fermat']));win={(i,j) for i in range(1,269) for j in range(1,102) if 10**550<=2*P**i*S**j-1<=Q and (4*4001+2)*P**i*S**j-1>Q};assert win==fr|w and not fr&w;small=[r for r in range(3,1000,2) if all(r%d for d in range(2,isqrt(r)+1))]
 for i,j in win:
  m=P**i*S**j;k=1;passed=0
  while 2*m*k-1<=Q:
   q=2*m*k-1
   if gcd(k,7*11*19*P*S)==1 and all(q%r for r in small) and pow(2,q-1,q)==1:assert (i,j) in w and blocked(q);passed+=1
   k+=2
  assert bool(passed)==((i,j) in w);n+=passed
 assert n==tab['fermat_pass_tested'] and not tab['survive'];print('verified empty/order-only classes',len(fr),len(w),'Fermat survivors replayed',n)
