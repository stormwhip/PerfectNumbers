"""Exact slot majorants when 3 does not divide N. Python stdlib."""
if not __debug__:raise RuntimeError('must not disable assertions')
from math import isqrt,prod
from fractions import Fraction as F
from collections import defaultdict
T=15000; B=10**2400; X=31**268*3229**102

def primes(n):
 s=bytearray([1])*(n+1);s[:2]=b'\0\0'
 for p in range(2,isqrt(n)+1):
  if s[p]:s[p*p::p]=bytes(len(s[p*p::p]))
 return [i for i in range(2,n+1) if s[i]]
P=primes(T+1);free={31,3229};ban={7,11,19}; pot=defaultdict(lambda:F(1));base=F(31,30)*F(3229,3228)
# All square bases negative mod3. The largest eligible forced child collects its parents.
for x in P:
 if x<=3 or x in free|ban or x>T:continue
 if x%3==1:
  pot[x]*=F(x,x-1);continue
 n=x*x+x+1; ds=[]
 for p in P:
  if p*p>n:break
  if n%p==0:
   ds.append(p)
   while n%p==0:n//=p
 if n>1:ds.append(n)
 if set(ds)&ban:pot[-x]*=F(x,x-1);continue
 rem=set(ds)-free
 if rem:pot[max(rem)]*=F(x*x+x+1,x*x);pot[-x]*=F(x,x-1)
 else:base*=F(x*x+x+1,x*x);pot[-x]*=F(x**3,(x-1)*(x*x+x+1))
for y in list(pot):
 if y>T:pot[y]*=F(y,y-1)
large=0
while X*(T+1)**(2*(large+1))<=B:large+=1
base*=F((T+1)**2+(T+1)+1,(T+1)**2)**large
# Use T+1 for entirely unseen non-square components, counted here not in large square count.
values=sorted([(v,y) for y,v in pot.items()]+[(F(T+1,T),0)]*9,reverse=True)
if __name__=='__main__':
 print('large',large,'base',float(base),'slots',[(x,round(float(v),8)) for v,x in values[:15]])
 assert base*prod(v for v,x in values[:9])<F(1988,1000)
 print('nine slots I<1988/1000');print('three slots bound',float(base*prod(v for v,x in values[:3])));print('four slots bound',float(base*prod(v for v,x in values[:4])))
