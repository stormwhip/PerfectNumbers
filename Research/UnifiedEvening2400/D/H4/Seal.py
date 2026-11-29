"""Standalone terminal proof. No input survivor lists; exact standard-library arithmetic."""
import sys
from pathlib import Path
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parent));from SlotFive import run
from math import gcd,isqrt
A=(31**269-1)//30//3229;C=(3229**103-1)//3228;X=31**268*3229**102;B=10**2400;K=X*45*A*C
assert gcd(A,C*45*X)==gcd(C,45*X)==1 and A%3==2

def main():
 for x,pairs in run():
  assert gcd(x,A*C)==1
  E=[]; e=4
  while K*x**e<=B:
   assert gcd(A,(x**(e+1)-1)//(x-1))==1
   E.append(e);e+=2
  named={r for r,y in pairs if r}; forced={43:631,1723:990151}
  for r,y in pairs:
   if not r:
    assert y in forced and x==13
    p=forced[y];assert (y*y+y+1)%p==0 and p%3==1 and all(p%d for d in range(2,isqrt(p)+1))
    named.add(p)
  # It need not be known which e supplied 5. Use all even f if 61 high.
  stats=0
  for r in sorted(named):
   assert gcd(A,r)==1
   start,step= (4,10) if x==13 else (4,2)
   if x==13 and r%5!=1:continue
   budget=K if gcd(r,A*C)==1 else 45*X
   f=start; v=r**f
   while budget*(x**4)*v<=B:
    sr=(r*v-1)//(r-1)
    assert gcd(A,sr)==1,(x,r,f)
    stats+=1; f+=step;v*=r**step
  print('sealed',x,'exponents',len(E),'named r',len(named),'sigma-gcd tests',stats)
 print('H=4 => 3^4 divides N')
if __name__=='__main__':main()
