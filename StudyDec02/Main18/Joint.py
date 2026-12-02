"""Two-target all-ordinary supply price, including mixed orders. No network."""
from pathlib import Path
from functools import cache
from fractions import Fraction
from math import gcd,lcm,prod
import sys,time
H=Path(__file__).resolve().parent;R=H.parents[1];sys.path.insert(0,str(R/'Research/CrossKeys2400'));import EulerTail as E;import Verify as V
T=6115909044841454629;Z=3349427;facs={T:{2:2,3:3,7:1,11:1,19:1,37:1,590077:1,1772893:1},Z:{2:1,31:1,89:1,607:1}}
@cache
def blocks(q,o,d,cut):
 fac=facs[q];u=next(g for g in range(2,100) if all(pow(g,(q-1)//v,q)!=1 for v in fac));r0=pow(u,(q-1)//o,q);rs=[pow(r0,j,q) for j in range(o) if gcd(o,j)==1];result=[];m=q
 for i in range(1,d+1):
  rs=[r for r in rs if r<=cut];
  if not rs:break
  result.append((m,rs));nr=[]
  for r in rs:
   b=pow(r,o,m*q)-1;assert b%m==0
   t=r+m*(-(b//m)*pow(o*pow(r,o-1,q),-1,q)%q);assert 0<t<m*q and pow(t,o,m*q)==1;nr.append(t)
  m*=q;rs=nr
 return result

def axis_price(q,d,power,orders):
 loss={};top=q**(power*d)
 for o in orders:
  a=o-1
  if 3**a>=top:continue
  assert a>=power
  for m,rs in blocks(q,o,d,E.strict_root(top,a)):
   h=E.strict_root(m**power,a);assert h<m
   for z in rs:
    if z<=h and z>=3 and z%2 and z not in (7,11,19,T,Z) and pow(2,z-1,z)==1:loss[z]=max(loss.get(z,Fraction(1)),Fraction(m**power,z**a))
 return loss

def joint(dt,dz,powz=2):
 prime=V.PrimeCheck.prime64; assert prime(T) and prime(Z) and 3**5099>V.B and T>5099 and Z>5099
 losses={};ords={}
 for q,d in [(T,dt),(Z,dz)]:
  fac=facs[q];assert prod(s**a for s,a in fac.items())+1==q and all(prime(s) for s in fac);ords[q]=E.all_orders(fac,False)[1];single=axis_price(q,d,powz if q==Z else 2,ords[q]);
  for p,w in single.items():losses[p]=max(losses.get(p,Fraction(1)),w)
 high=T**(2*dt)*Z**(powz*dz);checks=0
 for o in ords[T]:
  for u in ords[Z]:
   a=lcm(o,u)-1
   if a>5098 or 3**a>=high:continue
   cutoff=E.strict_root(high,a)
   for m,rs in blocks(T,o,dt,cutoff):
    for n,ss in blocks(Z,u,dz,cutoff):
     mod=m*n;h=E.strict_root(m**2*n**powz,a);assert h<mod
     if h<3:continue
     mi=pow(m,-1,n)
     for x in rs:
      if x>h:continue
      for y in ss:
       if y>h:continue
       z=x+m*((y-x)*mi%n);checks+=1
       if z>h or z<3 or z%2==0 or z in (7,11,19,T,Z) or pow(2,z-1,z)!=1:continue
       losses[z]=max(losses.get(z,Fraction(1)),Fraction(m**2*n**powz,z**a))
 return prod(losses.values(),start=Fraction(1)),checks
if __name__=='__main__':
 V.bind(R);print(joint(*map(int,sys.argv[1:])),flush=True)
