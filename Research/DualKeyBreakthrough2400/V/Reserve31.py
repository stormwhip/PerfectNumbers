"""Exact comparator on each proposed new exclusion after the B refunds, reserve 1/f. No Euler-grid candidate imports."""
from pathlib import Path
import json,sys
from math import gcd,isqrt
v=Path(__file__).resolve().parent;sys.path.insert(0,str(v));from EulerCheck import x,y,s,A,C,D,B,P,banks

def run(f):
 tab=json.loads((v.parent/f'Theory/ReserveGrid{f}.json').read_bytes())['remaining_by_alpha'];hist=json.loads((v.parent/'B/Rebate.json').read_bytes())['remaining_by_exact_alpha'];gs=banks(39,20)
 for r in (14716545665249,325315045204823183):del gs[0][r]
 cnt=0;L=20*f//gcd(20,f)
 for a in map(int,hist):
  prev=set(map(tuple,hist[str(a)]));goal=set(map(tuple,tab[str(a)]));assert goal<=prev
  for i,j in prev-goal:
   m=31**i*s**j;U=1<<((sum(max([0]+[k for (u,w),k in table.items() if u+i<=268 and w+j<=101]) for bank in gs for table in bank.values())+15)//16)
   limit=B**L*U**(L//20)//(x**L*(y//m)**(39*L//20));da=D**(L//f);aa=A**(L//f)
   def price(n,external):
    q=2*m*n-1;H=10**42 if q>10**8 else 10**18
    return (da*q**(a*L) if external else max(aa*q**(a*L),da*q**(a*(f-1)*(L//f))))*H**L>limit
   n=1
   while not price(n,True):
    q=2*m*n-1;assert gcd(n,7*11*19*31*s)>1 or any(q%r==0 for r in P) or pow(2,q-1,q)!=1 or any((q**(a+1)-1)//(q-1)%r==0 for r in [7,11,19]);n+=2
   lo=n;hi=n
   while not price(hi,False):hi*=2
   while hi-lo>1:
    mid=(hi+lo)//2
    if price(mid,False):hi=mid
    else:lo=mid
   assert all(C%(2*m*k-1) for k in range(n,hi,2));cnt+=1
 print('reserve denominator',f,'extra per-alpha tuples',cnt,'confirmed residual',[len(t) for t in tab.values()])
if __name__=='__main__':assert __debug__;run(int(sys.argv[1]))
