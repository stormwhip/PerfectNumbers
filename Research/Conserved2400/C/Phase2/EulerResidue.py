"""q + 1 has no absent support. Fold this condition into CRT/cofactor and exact lower progression when affordable."""
from math import gcd,lcm,prod
from functools import cache
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent));from Grid import blocks,strip_fixed,p,s,t
from Explore import strip_block

def crt(a,m,b,n):
 g=gcd(m,n)
 if (b-a)%g:return None
 k=n//g;h=lcm(m,n);return (a+m*(((b-a)//g)*pow(m//g,-1,k)%k))%h,h
@cache
def ext(z,f,pool,m,absent):
 Q=2*m-1;G=4*m;ans=1
 for d,Y in blocks(z,f):
  Y=strip_block(Y,pool)
  if Y<Q or (z in (p,s,t) and m%z==0 and d%2):ans*=Y;continue
  if Q<=d:continue
  r=crt(Q,G,1,d)
  if not r:ans*=Y;continue
  r,L=r;r=r or L
  # Finite complement: if q|Y has q=r mod L then either few q or few cofactors. Reject composites by Fermat only.
  def legal(q):return q>1 and not any((q+1)%v==0 or q%v==0 for v in absent) and pow(2,q-1,q)==1
  if r>Y:ans*=Y;continue
  c=(Y*pow(r,-1,L))%L or L
  if c*r>Y:ans*=Y;continue
  if (Y//r-c)//L<10:
   if not any(Y%a==0 and (Y//a)%L==r%L and legal(Y//a) for a in range(c,Y//r+1,L)):ans*=Y
  elif (Y//c-r)//L<10:
   if not any(Y%q==0 and legal(q) for q in range(r,Y//c+1,L)):ans*=Y
 return ans
@cache
def minq(m,absent):
 # least residue allowed by both q and its linear emission; Fermat only on small short multiples to reduce cost.
 Q=2*m-1;step=4*m
 while any(Q%v==0 or (Q+1)%v==0 for v in absent):Q+=step
 return Q
