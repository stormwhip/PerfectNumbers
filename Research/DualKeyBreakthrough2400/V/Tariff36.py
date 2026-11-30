"""Replace Hensel acceptance and polynomial arithmetic on the 3:6 high-Euler reserve certificate; interval traversal from author's kernel."""
from pathlib import Path
import sys
from math import gcd,prod,comb
from functools import cache
v=Path(__file__).resolve().parent;sys.path.insert(0,str(v.parent/'B/36'));import Tariff as T
prior=T.root_levels
@cache
def levels(p,o,cap):
 data=prior(p,o,cap);last=None;phi=sum(gcd(k,o)==1 for k in range(o));ds=[k for k in range(1,o) if o%k==0]
 for j,m,R in data:
  if j==1:assert set(R)=={x for x in range(1,p) if pow(x,o,p)==1 and all(pow(x,k,p)!=1 for k in ds)}
  else:assert set(x%(m//p) for x in R)==last
  assert m==p**j and len(R)==len(set(R))==phi;assert all(pow(x,o,m)==1 for x in R);last=set(R)
 return data

def cop(f,g,p):
 def trim(a):
  while a and a[-1]==0:a.pop()
  return a
 a,b=(trim([z%p for z in h]) for h in (f,g))
 while b:
  while len(a)>=len(b):
   s=a[-1]*pow(b[-1],-1,p)%p;at=len(a)-len(b);a[at:]=[(v-s*w)%p for v,w in zip(a[at:],b)];trim(a)
  a,b=b,a
 return len(a)==1
ct=0

def witness(D,c,M,r,l,u,w):
 global ct;ct+=1;first=l+(r-l)%M;last=u-(u-r)%M
 if last<=first:assert w is None and (last<first or D%first**c);return
 center=first+((last-first)//M//2)*M;bound=max(last-center,center-first)//M;a=center*pow(M,-1,D)%D;k,(f,g)=w
 for h in [f,g]:
  total=0
  for coeff in reversed(h):total=total*bound+abs(coeff)
  assert total<first**(c*k)
  # Horner shift h(x-a), keeping each coefficient in Z/D^k to bound intermediate sizes.
  arr=[];mod=D**k
  for coeff in reversed(h):
   arr=[(coeff-(arr[0]*a if arr else 0))%mod]+[(arr[i-1]-a*arr[i])%mod for i in range(1,len(arr))]+([arr[-1]] if arr else [])
  assert all(x%D**max(0,k-i//c)==0 for i,x in enumerate(arr))
 # Common integer roots survive reduction modulo every prime; use coprimality first, then either disjoint finite-field zeros or original exact Euclidean fallback.
 if any(cop(f,g,z) for z in (65537,1009,1031)):return
 for z in (2,3,5,7,11,13,17,19,23):
  if all(any(sum(v*pow(j,i,z) for i,v in enumerate(h))%z for h in (f,g)) for j in range(z)):return
 assert T.Powers.noint(f,g,bound)
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);T.root_levels=levels;T.Powers.verify=witness;p=1093;f=11
 for d in (f,2*f):
  for o in (k for k in range(2,p) if (p-1)%k==0 and k%4):assert 5**((o*(p-1)-(4 if o==2 else 0))*(d-1))>=p**(2*d)
 T.check(f,'verify');assert ct==711;vv,_=T.price2(T.rows,p);assert vv**11*T.D*5**10>T.B**11;print('independently checked root sets and 711 polynomial witnesses; alpha=1 also excludes j=0')
