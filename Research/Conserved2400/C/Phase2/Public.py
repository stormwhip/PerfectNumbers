"""Offline checker and integration of new primality and factor hints. Works without factor discovery, internet or SymPy."""
from pathlib import Path
import sys,json
from math import gcd,prod
from functools import cache
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent));from Batch import inputs
from Plus import powpair
@cache
def public():
 vs,es,old=inputs('plus');pack=json.loads((HERE/'Public.json').read_bytes());book=pack['certs'];roots=pack['roots'];edges=list(map(tuple,pack['edges']));labels=set(vs)|set(roots)|{a for a,b in edges};
 @cache
 def ck(n):
  if n==2:return True
  if str(n) not in book:return old(n)
  sign,d,ls=book[str(n)];assert sign in (-1,1) and n%2==1 and gcd(n,2*d)==1;k=n+sign;F=1;seen=set()
  for l,h,w in ls:
   assert 2<=l<n and l not in seen and type(h)==int and h>0 and ck(l);seen.add(l);F*=l**h
   if sign==-1:assert pow(w,k,n)==1 and gcd(pow(w,k//l,n)-1,n)==1
   else:
    di=pow(w*w-d,-1,n);v=((w*w+d)*di%n,2*w*di%n);assert (v[0]**2-d*v[1]**2)%n==1 and powpair(v,k,d,n)==(1,0);x,y=powpair(v,k//l,d,n);assert gcd(gcd(x-1,y),n)==1
  assert k%F==0 and (F-1)**2>n;return True
 for n in roots:assert ck(n)
 for z,d,a,h in pack['sources']:
  from Grid import blocks
  assert dict(blocks(z,d-1))[d]%(a**h)==0 and a in roots and h>0
 return sorted(labels),sorted(set(es)|set(edges)),ck
