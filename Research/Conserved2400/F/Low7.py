"""Exterior, no-3, true quadratic/7-positive emitter: low-s part of the norm slit.
Enumerates all affordable lifts r, then uses q>=Q and q=-1 mod 7^s to bound the cofactor.
"""
from pathlib import Path
import sys,math
sys.path.insert(0,str(Path(__file__).resolve().parent));from Norm7 import *
from math import gcd

def scan(s):
 D=dual();Y=7**s;Q=2*Y-1;B8=B**8; common=7**(8*906+23*(906-s));
 # colour cut with true row z^16 (Phi3/7^j)^7, Euler q^1; q>=Q.
 U=B8*D.numerator; V=common*D.denominator
 K=nth(U//(V*Q),30)+1
 cnum=V*Q**16*2**8;cden=U*3**8
 j=1
 while cnum>cden*7**(15*j):j+=1
 jmin=j; z=7**jmin; roots=[pow(i,7**(jmin-1),z) for i in (2,4)]
 # Genuine r^2 is disjoint from X,q, all A and mandatory ordinary completion on it.
 box=B//(X*A*C*Q);H=isqrt(box);tot=0; hit=0; best=0;small=0
 while j<=906-s:
  # r>=7^(j-2) by Nielsen for q(target)=7, unless r>=10^1000; here  r^2<=box and order3 eliminates exceptional order6.
  if j>=3 and 7**(j-2)>H:break
  # cofactor w<=constant*7^j/q^(16/15) from the exact colour recut. This is STRICT bound.
  W=nth((cden*z**15)//cnum,15)
  if W:
   M=min(H,z*K-1)
   for a in roots:
    t0=(5+(0 if False else 0)-a)%6 # r=5 mod6 (odd, 2 mod3), z=1 mod6
    r=a+z*t0;step=6*z
    if r>M:continue
    # u=F(r)/z exact here, along step u quadratic. Low residues w=-u mod Y.
    u=(r*r+r+1)//z; w0=-u%Y
    delta=(-6*(2*r+1+6*z))%Y;delta2=(-72*z)%Y
    n=(M-r)//step+1;tot+=n;best=max(best,n);assert W<Y,('many cofactor lifts',s,j)
    for _ in range(n):
     if 0<w0<=W and w0%2 and gcd(w0,399)==1:
      # affordability by actual row and divisibility; cutoff-rejected r need not be tested prime
      small+=1;f=r*r+r+1
      if f%(z*w0)==0:
       q=f//(z*w0);m=(q+1)//(2*Y)
       if q%4==1 and (q+1)%(2*Y)==0 and gcd(m,399)==1 and V*q*r**30<=U*z**30 and A%r and pow(2,q-1,q)==1 and pow(2,r-1,r)==1:raise ValueError(('candidate',s,j,r,q,w0))
     w0+=delta
     if w0>=Y:w0-=Y
     delta+=delta2
     if delta>=Y:delta-=Y
     r+=step
  roots=[pow(a,7,z*7) for a in roots];j+=1;z*=7
 return (s,jmin,j-1,K,tot,best,small)
if __name__=='__main__':
 assert __debug__
 for s in range(int(sys.argv[1]),int(sys.argv[2])+1):print(*scan(s),flush=True)
