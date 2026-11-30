"""Rational prices k/h <=2 with globally complete tau=2 CRT label superset. CRT bit masks and pre-sieving avoid primality claims."""
from pathlib import Path
import sys,json
from math import prod,gcd,isqrt
from functools import cache
from fractions import Fraction
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from Support import *
@cache
def cubic(q,c):
 z=next(pow(a,(q-1)//3,q) for a in range(2,100) if pow(a,(q-1)//3,q)!=1);roots=[z,z*z%q];m=q;ret=[(1,(0,))]
 for k in range(1,c+1):
  ret.append((m,tuple(roots)));roots=[a+m*((-((a*a+a+1)//m)*pow(2*a+1,-1,q))%q) for a in roots];m*=q
 return ret

def table(c=486,d=53):
 mx=B//(7**486*s**2*t**2);entries=[]
 def keep(b,i,j,h,typ):
  m=p**i*t**j
  if b<3 or b%2==0 or b in (p,s,t,19) or b**h>=m**2 or b**h>mx:return
  # Atoms only genuine prime bases or a square of a possible Euler prime. Trial small divisors plus compositeness witnesses never cause false rejection.
  y=isqrt(b);sq=(y*y==b);z=y if sq else b
  if sq and (z%4!=1 or z in (p,s,t,19)):return
  if any(z>l and z%l==0 for l in (3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97)):return
  if pow(2,z-1,z)!=1:return
  entries.append([b,i,j,h,typ])
 for j,(n,rr) in enumerate(cubic(t,d)):
  inv=1;pi=pow(7,-1,n)
  for i,(m,ss) in enumerate(cubic(p,c)):
   for a in ss:
    for b in rr:keep(a+m*((b-a)*inv%n),i,j,2,'lo')
   inv=(inv*pi)%n
 div=[1]
 for k in (3,41,487,10259):div.extend([a*k for a in div])
 g=next(a for a in range(2,100) if all(pow(a,(t-1)//r,t)!=1 for r in (2,3,41,487,10259)))
 for o in div:
  if o<=3 or o>8000 or 3**(o-3)>=t**(2*d):continue
  h=o-3
  if 200000**h>=t**(2*d):
   b=3
   while b**h<t**(2*d):
    if pow(b,o,t)==1:
     v=V(gcd(pow(b,o,t**d)-1,t**d),t);keep(b,0,v,h,'hi')
    b+=2
  else:
   z=pow(g,(t-1)//o,t);rr=[pow(z,i,t) for i in range(1,o) if gcd(i,o)==1];m=t
   for j in range(1,d+1):
    for b in rr:keep(b,0,j,h,'hi')
    if j<d:rr=[b+m*((-((pow(b,o,m*t)-1)//m)*pow(o*pow(b,o-1,t),-1,t))%t) for b in rr];m*=t
 return entries
@cache
def loss(c,d,num,den,absent=()):
 assert 19*den<=10*num<=20*den and 3**(6*den)>=7**num;L=json.loads((HERE/'TariffTable.json').read_bytes());tab={}
 for b,i,j,h,typ in L:
  if (i>c or j>d):continue
  y=isqrt(b);z=y if y*y==b else b
  if z in absent:continue
  a=(p**i*t**j)**num;v=b**(den*h)
  if a>v:tab[b,typ]=max(tab.get((b,typ),1),Fraction(a,v))
 f=prod(tab.values(),start=Fraction(1));return -(-f.numerator//f.denominator)
if __name__=='__main__':
 sys.set_int_max_str_digits(0);r=table();(HERE/'TariffTable.json').write_text(json.dumps(r));print('entries',len(r),'unique',len(set(row[0] for row in r)));print([(a,b,[(d,len(str(loss(486,d,a,b)))) for d in (2,10,20,36,53)]) for a,b in [(19,10),(39,20),(79,40),(99,50),(2,1)]])
