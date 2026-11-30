"""Standard-library arithmetic for an order-specific signed-emitter inequality."""
from functools import cache
from fractions import Fraction as F
from math import gcd
@cache
def poly(d):
 if d==1:return (-1,1)
 p=[-1]+[0]*(d-1)+[1]
 for k in range(1,d):
  if d%k:continue
  q=poly(k);u=[0]*(len(p)-len(q)+1)
  for j in range(len(u)-1,-1,-1):
   u[j]=p[j+len(q)-1]
   for a,b in enumerate(q):p[j+a]-=b*u[j]
  assert not any(p);p=u
 return tuple(p)
@cache
def md(s,d):
 # q−1 multiple d => m*7^s ==1 mod d since odd d. Euler q=1 mod4 => m odd.
 if gcd(d,7)>1:return 0
 Y=7**s;a=pow(Y,-1,d);short=570<=s<=590 and d in (9,15)
 # The expensive primitive multiplier sieve is used only in the endpoint band.
 for k in range(15001 if short else 266):
  m=a+d*k
  if m<=0 or m%2==0 or gcd(m,133)!=1:continue
  if not short:return m
  q=2*m*Y-1
  if any(q%p==0 for p in primes):continue
  if pow(2,q-1,q)==1:return m
 return a+d*(15001 if short else 266)
primes=tuple(p for p in range(3,14000,2) if all(p%k for k in range(3,int(p**0.5)+1,2)))

def any_order(s,h,c,lo,hi,T0,L,C,A,X,W,B):
 Y=7**s;M=7**48;opts=[d for d in range(3,h+2,2) if (h+1)%d==0 and d%7]
 # 3<=h+1<q: Euler q cannot divide the exceptional d-th root factor with q|d.
 for d in opts:
  m=md(s,d);Q=2*m*Y-1;T=B//(X*A*L*Q*(C if c%2==0 else 1));H=hi
  if h>c:H=min(H,iroot(T,h-c))
  if H<lo:continue
  coeff=poly(d);n=len(coeff)-1;ab=list(map(abs,coeff));a=min(c,n);D=n-a
  def coeval(x):return sum(b*x**i for i,b in enumerate(ab))
  # Exact h shift j'=v7(h+1), so r has order 3 mod 7^(48-j') at least.
  M0=M;t=h+1
  while t%7==0:M0//=7;t//=7
  roots=(pow(2,M0//7,M0),pow(4,M0//7,M0));pv=[sum(b*pow(r,i,M0) for i,b in enumerate(coeff))%M0 for r in roots];wmin=min((-r)%M0 or M0 for r in pv)
  upper=coeval(H);zlo=max(lo,iroot((Q*wmin-1)//sum(ab),n)+1)
  if zlo>H or upper<Q*wmin:continue
  # q * w = r^n + sum lower_i r^i. Divide W-1 by r^a. E ==0 mod Y and is nonzero modulo a second A prime.
  powers=[F(1,zlo**(a-i)) if i<a else H**(i-a) for i in range(n+1)];up=W*sum(abs(b)*p for b,p in zip(coeff[:-1],powers))+F(W,Q)*sum(v*p for v,p in zip(ab,powers))+H**D
  if up<Y:continue
  # More precise positive/negative majorants where cancellation sign is known; k residue at 1814 (r=1, q not known).
  pos=W*sum(max(0,b)*p for b,p in zip(coeff[:-1],powers))+F(W,Q)*sum(v*p for v,p in zip(ab,powers));neg=W*sum(max(0,-b)*p for b,p in zip(coeff[:-1],powers))+H**D
  if pos<Y and neg<Y:continue
  e=h-c;g=h+1-c;Z=Y*M;Dh=6*(A//zlo**c);R=(-1-6*A)*pow(Z,-1,1814)%1814
  if (R or 1814)*Z*Q>(W-1)*H**g and ((-R)%1814 or 1814)*Z*Q>Q*H**g+(Q+1)*Dh:continue
  return True
 return False
@cache
def iroot(n,k):
 if k==1:return n
 v=1<<((n.bit_length()+k-1)//k)
 while True:
  u=((k-1)*v+n//v**(k-1))//k
  if u>=v:return v
  v=u
