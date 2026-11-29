"""Whole f=105 at 13^4 via a forced ordinary source and its child. Independent direct sums."""
from pathlib import Path
from fractions import Fraction
from math import prod,isqrt
import sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parents[1]/'F'));import BatchAudit as Q
B=Q.B;p,e,t,f=13,4,30941,105;X=p**e*t**f;A=Q.gsum(p,e);S=A*Q.gsum(t,f);a=Q.val(A,t);b=Q.val(S,p);d=f-a;D=S//(2*t**a*p**b);z=14389183;u=31321;w=4;ban=(19,7,11,31)
assert __debug__ and Q.prime(t) and t%4==f%4==1 and Q.val(S,t)==a==1 and Q.val(S,2)==1 and D%z==0
assert all(Q.gsum(z,2)%r==0 for r in (7,13)) and Q.gsum(z,4)%u==0 and D%u!=0 and (u-1)%4==0
L=Q.losses(t,d,w,set(ban)|{p,t});print('possible generic losses',L)
for h4 in [True,False]:
 known=[3,107,191,z]+([u] if h4 else []);F=prod((max(1,Fraction(t**(w*min(v,d)),r**h)) for r,h,v in L if r not in known and isqrt(r)**2!=r),start=Fraction(1));m=1
 for r in known:
  assert r!=t and r!=p and all(r%k for k in range(2,isqrt(r)+1));c=Q.val(D,r);assert c>0 or r==u and h4;lo=max(2,c+c%2);h=lo;v=r**h;mi=None
  while v*(D//r**c)*X<=B:
   if (r!=z or ((h==4)==h4)):
    G=(r*v-1)//(r-1);j=Q.val(G,t)
    if j<=d and all(G%k for k in ban):
     coin=Fraction(v,t**(w*j)); mi=coin if mi is None else min(mi,coin)
   v*=r*r;h+=2
  assert mi is not None;m*=mi
 n=max(X*D,Fraction(X*t**(w*d),F)*m,Fraction(X*D*t**((w-1)*d),p**(e-b)*F)*m);print('(13,4) at t^105; v_z=4?',h4,'floor',len(str(n.numerator//n.denominator))-1);assert n>B
