"""No candidate imports. Exhaust all exponent pairs and all odd orders; test least possible r, not its supremum."""
from math import gcd
from functools import cache
P=31;S=3229;B=10**2400;R=10**8+1; A=(31**269-1)//(30*S);C=(S**103-1)//3228;L=31**268*S**102*A*C
@cache
def deg(n):return sum(gcd(i,n)==1 for i in range(1,n+1))
@cache
def minr(q,e):
 lo=1;hi=1<<((q.bit_length()+e-1)//e)
 while hi-lo>1:
  k=(hi+lo)//2
  if k**e>=q:hi=k
  else:lo=k
 return max(R,hi-1)
def test(q):
 assert q>max(A,C,1000) and 2*L*q*q>3*B
 assert R**1000>B  # larger exponents already violate the naked budget
 for Z in (A,C):
  for h in range(2,1000,2):
   if R**h>B:break
   for d in range(3,h+2,2):
    if (h+1)%d:continue
    r=minr(q,deg(d));rc=1
    for c in range(1,h+1):
     rc*=r
     if rc*R>Z:break
     for sq in [True,False]:
      if rc*R**(2 if sq else 1)>Z:continue
      if L*q*10**56*R**(1 if sq else 2)*r**(h-c)<=B:return False
 return True
if __name__=='__main__':
 import sys
 cut=int(sys.argv[1]);R=10**int(sys.argv[2])+1 if len(sys.argv)>2 else R;assert test(10**cut);print('independent required cutoff q < 10^',cut)
