"""Positive-five detached divisor-sum cap: even exterior/inner true v5 constraints; conditional prime square shortages from sigma(5^d) without trusting its anonymous cofactor."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from FiveScan import *
@cache
def price_extra(d,mode):
 S=(5**(d+1)-1)//4
 if gcd(S,3*bad)>1:return B+1
 # Forced proven prime children distinct from A and the Euler, discard a possible common external emitter unless independently source-free. Their minimum exponent entails a supplementary cost IF they supplied no pre-paid 5. If they supply b>0: reserve 41^(4b), then take the weakest cost over all b=0..4.
 z=5**d
 for p in fact5(d):
  if not (A%p and p<Q and (mode or nosource(p))):continue
  e=0;u=S
  while u%p==0:e+=1;u//=p
  lb=B+1
  for h in range(max(2,e+e%2),4000,2):
   if p**h//41**16>=lb:break
   n=(p**(h+1)-1)//(p-1)
   if gcd(n,3*bad)>1:continue
   b=0
   while n%5==0:b+=1;n//=5
   if b>4:continue
   lb=min(lb,p**h//41**(4*b))
  z*=lb
 return z
if __name__=='__main__':
 for mode,D in [(1,550),(0,364)]:
  opened=[];closed=[];ban=[]
  for d in range(2,D,2):
   if gcd((5**(d+1)-1)//4,3*bad)>1:ban.append(d);continue
   v=price_extra(d,mode)*fivebase(d,mode)
   if v>B:closed.append(d)
   else:opened.append(d)
  print(mode,'banned',len(ban),'closed',closed,'open',opened,flush=True)
