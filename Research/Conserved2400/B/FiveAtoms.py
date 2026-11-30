"""For each positive v5=d in s=856 identify all certified children from primitive divisor factors and interval coupons for q, A, emitter. Separate each known (d+1) divisor, no implicit factorization or unchecked PrP."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from FiveDivisor import *

def ebonus(d,mode):
 S=(5**(d+1)-1)//4
 if gcd(S,3*bad)>1:return B+1
 known=set();
 for b in range(3,d+2,2):
  if (d+1)%b==0:known.update(fact5(b-1))
 z=5**d;seen=1
 for p in sorted(known):
  if not (A%p and p<Q and (mode or nosource(p))):continue
  assert S%p==0;e=0;u=S
  while u%p==0:e+=1;u//=p
  seen*=p;lb=B+1
  for h in range(max(2,e+e%2),4000,2):
   if p**h//41**16>=lb:break
   n=(p**(h+1)-1)//(p-1)
   if gcd(n,3*bad)>1:continue
   b=0
   while n%5==0:b+=1;n//=5
   if b>4:continue
   lb=min(lb,p**h//41**(4*b))
  z*=lb
 # The root emission includes all of S, including unidentified factors. Strip A, all named and 5. Under S<q and mode internal, the residual is external ordinary and may be charged at positive fraction (1-log41/log T).
 u=S
 while (g:=gcd(u,seen*A))>1:u//=g
 if mode and 1<u<Q:
  cutoff=10000;P=prod(sieve(cutoff));assert 41**12<cutoff**5
  for p in sieve(cutoff):
   if u%p:continue
   gain=max(1,p//(41 if p%5==1 else 1))
   while u%p==0:u//=p;z*=gain
  if u>1:
   # coefficient 7/12 safe for p>10000. integer root.
   X0=u**7;lo0=1;hi0=1<<((X0.bit_length()+11)//12)
   while lo0+1<hi0:
    mid=(lo0+hi0)//2
    if mid**12<=X0:lo0=mid
    else:hi0=mid
   z*=lo0
 return z
if __name__=='__main__':
 for m,D in [(1,550),(0,364)]:
  openlist=[d for d in range(2,D,2) if gcd((5**(d+1)-1)//4,3*bad)==1 and ebonus(d,m)*fivebase(d,m)<=B];print('remaining',m,len(openlist),openlist,flush=True)
