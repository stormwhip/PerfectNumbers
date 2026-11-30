"""Independently reproduce the three squarefree-kernel endpoints (not primality or full factorization)."""
from math import gcd,isqrt

def check(b,d,U):
 D=(b**d-1)//(b-1);assert gcd(D,d*b*(b-1))==1 and all(d%i for i in range(2,isqrt(d)+1));M=8*d;rs=[x for x in range(1,M+1) if x%(2*d)==1 and x%8==D%8]
 for t in [11,13,17,19,23,29,31,37,41,43]:
  sq={j*j%t for j in range(t)};ok={y for y in range(t) if any(z*y%t==D%t for z in sq)};rs=[x+k*M for x in rs for k in range(min(t,(U-x)//M+1)) if (x+k*M)%t in ok];M*=t
  if M>U:break
 assert M>U
 for k in rs:
  assert 0<k<=U
  if D%k==0:assert isqrt(D//k)**2!=D//k
 print(b,d,'kernel >',U)
if __name__=='__main__':
 for b,d,U in [(398581,103,150000000000),(398581,109,120000000000),(797161,97,90000000000)]:check(b,d,U)
