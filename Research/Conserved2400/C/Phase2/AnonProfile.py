"""Bound all anonymous square-row cost/supply overlaps without factoring A. In the joint price we split the cost on A into a fixed volume fraction and a certified income share; remove all A factors with recognized large residue by exact gcd, then handle one optional Euler."""
from pathlib import Path
import sys,json
from functools import cache
sys.path.insert(0,str(Path(__file__).resolve().parent));from Tariff import *
A=(7**487-1)//(6*s*t)

def high_coordinate(q,cap,r=487):
 # If l>R dividing A supplied i by exact base order d, then l is one of the exact CRT roots mod 974*q^i; whenever that modulus exceeds A, direct fast division decides. Return the greatest possible i (actual upper bound, not evidence of a prime hit).
 if q==7:orders=(3,)
 else:orders=tuple(d for d in range(3,8001,2) if (q-1)%d==0)
 g=next((n for n in range(2,1000) if all(pow(n,(q-1)//a,q)!=1 for a in ((2,3) if q==7 else (2,3,41,487,10259)))),None);ans={}
 for o in orders:
  y=pow(g,(q-1)//o,q);rr=[pow(y,j,q) for j in range(1,o) if gcd(j,o)==1];mx=0;m=q
  for i in range(1,cap+1):
   # A consists of factors of exact order 487; any divisor prime is 1 mod974. Enumerate bounded representatives only when complete search is short. If repeated base order then max index length extra handled separately.
   per=A//(974*m)+1
   if per<5:
    any_hit=False
    for z in rr:
     v=z+m*((1-z)*pow(m,-1,974)%974)
     if v>1 and any(A%k==0 for k in range(v,A+1,974*m)):any_hit=True;break
    if not any_hit:break
   mx=i
   rr=[z+m*((-((pow(z,o,m*q)-1)//m)*pow(o*pow(z,o-1,q),-1,q))%q) for z in rr];m*=q
  ans[o]=mx
 return ans
if __name__=='__main__':print('A-eligible max base exponents',high_coordinate(7,486),high_coordinate(t,53))
