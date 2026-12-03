"""Independent 1/7 exterior low-coordinate scanner after internal positions excluded."""
from pathlib import Path
import sys
from math import gcd
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from RefundGrid import X,Y,D,P,S,H as H8
from Domains import r31
from Reserve7 import root

def run(K,f=7):
 base={(i,j) for i,rs in r31()['positive_q537_j_runs'].items() for l,h in rs for j in range(l,h+1)};base|={(i,0) for i in range(269)}|{(0,j) for j in range(102)};L=150001;plain=X**40*Y**78*10**(40*K);rhs=H8//(1<<120);factor=root(D**40,f);n=plain*factor;ceiling=1
 while plain*(factor+1)*(2*L)**40>rhs*ceiling**38:ceiling*=2
 closed=set();small=(3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97)
 for i,j in sorted(base):
  m=P**i*S**j
  if m>=ceiling:continue
  budget=rhs*m**78;top=(root(budget//n,40)+1)//(2*m)
  def over(q):
   v=plain*q**40
   if v*factor>budget:return True
   if v*(factor+1)<=budget:return False
   return v**f*D**40>budget**f
  if top>=L and not over(2*m*L-1):continue
  first=(10**8+2+2*m-1)//(2*m);first+=int(first%2==0)
  for k in range(max(1,first),min(top,L)+1,2):
   q=2*m*k-1
   if gcd(k,P*S*7*11*19)==1 and all(q%p for p in small) and pow(2,q-1,q)==1 and not over(q):break
  else:closed.add((i,j))
 return closed
if __name__=='__main__':
 z=run(*map(int,sys.argv[1:]));print('PASS',len(z),sum(i*j>0 for i,j in z),flush=True)
