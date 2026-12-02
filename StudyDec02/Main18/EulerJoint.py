"""Worst single Euler loss at alpha>=5, allowing simultaneous nontrivial even/odd orders."""
from pathlib import Path
from fractions import Fraction
from math import gcd,lcm,prod
import sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from Joint import *

def alpha(o):
 if o%4==0:return 5100
 a=o-1
 while a<5 or a%4!=1:a+=o
 return a

def euler_joint(dt,dz,powz=5):
 assert 2<=powz<=5 and 3**5099>V.B and min(T,Z)>5099
 best=Fraction(1);bad=None;budget=T**(2*dt)*Z**(powz*dz);ordr={};count=0
 for q,d,w in [(T,dt,2),(Z,dz,powz)]:
  ords=E.all_orders(facs[q],True)[1];ordr[q]=ords
  for o in ords:
   a=alpha(o)
   if a>=5099 or 5**a>=q**(w*d):continue
   for m,rs in blocks(q,o,d,E.strict_root(q**(w*d),a)):
    h=E.strict_root(m**w,a);assert h<m
    for p in rs:
     if p<=h and p>=5 and p%4==1 and p not in (7,11,19,T,Z) and pow(2,p-1,p)==1:
      loss=Fraction(m**w,p**a)
      if loss>best:best=loss;bad=(q,o,a,p)
 for o in ordr[T]:
  for u in ordr[Z]:
   a=alpha(lcm(o,u))
   if a>=5099 or 5**a>=budget:continue
   cutoff=E.strict_root(budget,a)
   for m,rs in blocks(T,o,dt,cutoff):
    for n,ss in blocks(Z,u,dz,cutoff):
     h=E.strict_root(m**2*n**powz,a);inv=pow(m,-1,n);assert h<m*n
     for x in rs:
      if x>h:continue
      for y in ss:
       if y>h:continue
       p=x+m*((y-x)*inv%n);count+=1
       if p>h or p<5 or p%4!=1 or p in (7,11,19,T,Z) or pow(2,p-1,p)!=1:continue
       loss=Fraction(m**2*n**powz,p**a)
       if loss>best:best=loss;bad=(o,u,a,p)
 return best,bad,count
if __name__=='__main__':
 V.bind(R);sys.set_int_max_str_digits(0);dt,dz,w=map(int,sys.argv[1:]);print(euler_joint(dt,dz,w));print('ordinary',joint(dt,dz,w))
