"""Exact lower mass with a known Euler prime, so every remaining exponent is even."""
from math import prod,gcd
from functools import cache

def fixed(rows,roots,edges,head,extra=()):
 X=prod(z**a for z,a in rows);S=prod((z**(a+1)-1)//(z-1) for z,a in rows);assert sum(a%2 for z,a in rows)==1 and S%4==2
 def remove(n,Q):
  while (g:=gcd(n,Q))!=1:n//=g
  return n
 D=remove(S//2,X);ban=133*prod(extra);U=X*D*prod(p for p,_ in edges);children={p:[]for p in roots+[q for q,v in edges]}
 for p,z in edges:children[z].append(p)
 def val(n,p):
  a=0
  while n%p==0:n//=p;a+=1
  return a
 @cache
 def atom(z,c):
  a=c+c%2;best=10**2400+1;left=head
  while left and z**a<best:
   s=(z**(a+1)-1)//(z-1)
   if gcd(s,ban)==1:
    left-=1;w=z**a*remove(s,U)
    for p in children[z]:
     if s%p==0:w*=atom(p,val(s,p))
    best=min(best,w)
   a+=2
  return min(best,z**a)
 return X*D//prod(p**val(D,p)for p in roots)*prod(atom(p,val(D,p))for p in roots)
