"""Uniform high base L for five-unit charges, discount cheap suppliers once; reserve named surplus exactly even if a cheap named supplier appears."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from FiveAtoms import *
from fractions import Fraction
@cache
def discount(L):
 # price K=L^4 for every first unit, then multiply by K for all later units except explicit cheap increments. Distinct true prime purchases counted once.
 K=L**4;ds={}
 for p in sieve(L):
  if p%5!=1 or bad%p==0:continue
  j=1;last=0
  while True:
   h=5**j-1;inc=p**(h-last)
   if inc>=K or gcd((p**(h+1)-1)//(p-1),3*bad)>1:break
   ds[p]=ds.get(p,Fraction(1))*Fraction(K,inc);last=h;j+=1
 return prod(ds.values(),start=Fraction(1)),ds

def run(d,mode,L):
 disc,D=discount(L);K=L**4;S=(5**(d+1)-1)//4;known=set();q0=2*X-1
 for b in range(3,d+2,2):
  if (d+1)%b==0:known.update(fact5(b-1))
 z=5**d;seen=1
 for p in known:
  if not (A%p and p<Q and (mode or nosource(p))):continue
  e=0;u=S
  while u%p==0:e+=1;u//=p
  assert e and p not in (3,5);seen*=p;lb=B+1
  # Global discount for p has already been subtracted; add available discount back to named input if positive. For ease we only subtract the numerator at final; retain exact fractional extra from named t.
  refund=D.get(p,Fraction(1));disc/=refund
  for h in range(max(2,e+e%2),4000,2):
   if p**h//K**4>=lb:break
   n=(p**(h+1)-1)//(p-1)
   if gcd(n,3*bad)>1:continue
   b=0
   while n%5==0:b+=1;n//=5
   if b<=4:lb=min(lb,Fraction(p**h,K**b))
  z*=lb
 # Smallest external named payer refund already handled; no residual charges on possibly overlapping columns.
 rr=[R**(4*i) for i in range(d+1)];kp=[K**i for i in range(d+1)];best=B*disc/z+1
 for u in range(d+1):
  q=q0*5**u;k=max(0,d-u-(4 if u==0 else 0))
  for i in range(k+1):
   H=max(A*R,rr[i],2*q*rr[i]//3,q*X*max(A,rr[i])//(max(W,q)*7)) if mode else 2*q*max(A*R,rr[i])//3
   v=X*q*kp[k-i]*H;best=min(best,v)
   if rr[i]>=A*R and v>best:break
 return best*z>disc*B
if __name__=='__main__':
 for m,ds in [(1,[6,10,12,16,22,28,30,40,42,46,70,72,82,90,96,138,148,166,172,180,418,420]),(0,[6,10,12,16,18,22,28,30,36,40,42,46,48,52,58,60,66,70,72,76,78,82,88,90,96,100,102,106,108,112,118,120,126,130,132,136,138,142,148,150,172,192])]:
  rem=[d for d in ds if not any(run(d,m,L) for L in [101,301,1001,3001,10001])];print('discount remaining',m,rem,flush=True)
