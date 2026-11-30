"""Norm slit in the actual complement b=A/r^c. c=1,2; both polarizations share f(b)."""
from math import gcd

def hit_b(A,lo,hi,z,P,a,c,W,nsmall,three=False):
 # r == a (mod z), r == 1 (mod 3628), r == 2 (mod3). A==1 mod3 and 3628 checked before CRT.
 if lo>hi:return False
 low=(A+hi**c-1)//hi**c;high=A//lo**c
 if low>high:return False
 b=A*pow(pow(a,c,z),-1,z)%z
 step=3628 if three else 10884
 # unique CRT class mod lcm(3628,3)=10884 for b, since r==1 mod4 by reciprocity.
 assert A%3628==1 and gcd(z,step)==1
 residue=1 if three else 1+3628*((pow(2,-c,3)-1)%3) # 3628=1 mod3; A=1 mod3
 b+=z*((residue-b)*pow(z,-1,step)%step)
 b+=step*z*((low-b+step*z-1)//(step*z))
 if b>high:return False
 f=36*b*b-6*b+1;assert f%z==0
 g=36*b*b if c==1 else 12*b*(6*b-1)
 v=pow(g,-1,P);offs=(-f//z*v)%P;delta=(-(72*b-6)*step*v)%P
 n=(high-b)//(z*step)+1
 return nsmall(n,P,delta,offs,W)>0
