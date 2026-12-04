"""Exact branch forest with precomputed records. No probabilistic tests here."""
from pathlib import Path
from functools import cache
from collections import defaultdict
from math import prod,gcd
import json,sys
H=Path(__file__).resolve().parent;R=H.parents[1];high=H.parent/'HighNext';P=4534166740403;B=10**2400;X=7**18*P**30;D=419*((P**31-1)//(P-1));roots0=(419,17878280079193);Q0=2*P**20-1
@cache
def sig(z,e):return (z**(e+1)-1)//(z-1)
def load(p):return json.loads(p.read_bytes())
def split(n,z):
 v=0
 while n%z==0:n//=z;v+=1
 return v,n
@cache
def noEuler(s,i):
 V=P**i;Q=2*V-1
 if s<Q:return True
 k=-s%V or V
 if k>s//Q:return True
 if k+V>s//Q:return s%k!=0 or (s//k)%4!=1
 return False

@cache
def exterior_floor(n,i):
 V=P**i;Q=2*V-1;k=(-n)%V;k+=V*((n-k)*pow(V,-1,4)%4);k=k or 4*V
 if k>n//Q:return n
 if k+4*V>n//Q and n%k:return n
 return k

def run(book,sp,i,ex=(),want=False,bans=(),pres=()):
 bad,added={'3':(95,[3]),'5':(57,[5]),'0':(285,[])}[sp];bad*=prod(bans);added=added+list(pres)
 fixed=dict([(7,18),(P,30),*ex]);xf=prod(p**k for p,k in fixed.items());S=D*P*prod(sig(p,k) for p,k in ex);Dnew=S
 if S>2*xf or gcd(S,bad)>1:return B+1,[]
 for p,k in fixed.items():
  v,Dnew=split(Dnew,p)
  if v>k:return B+1,[]
 roots=set(roots0).union(added)-set(fixed);edges=book['edges'];lab=set(book.get('extra',[]))|{c for c,z in edges}|set(roots0)|set(added)
 if ex:
  roots|={z for z in lab if z not in fixed and Dnew%z==0}
 nodes=set(roots);flo={};out=Dnew;ch=defaultdict(list)
 for p in roots:
  v,out=split(out,p);flo[p]=max(2,v+v%2)
 for c,z in edges:
  if c not in nodes and c not in fixed and bad%c and z in nodes:
   nodes.add(c);ch[z].append(c);assert out%c!=0
 U=2*prod(nodes)*prod(fixed)*out;moduli=[(p,p**(k+1-split(S,p)[0])) for p,k in fixed.items()];Q=2*P**i-1
 # q cannot occur in D; it can occur only in added exact sigma. If none, pay q independently.
 mult=Q*out if all(noEuler(sig(p,k),i) for p,k in ex) else max(out,Q)
 @cache
 def cost(z,lb):
  best=10**780;arg=None;e=max(lb+lb%2,flo.get(z,2));v=z**e
  while v<best:
   s=sig(z,e)
   if gcd(s,bad)==1 and all(s%pp for p,pp in moduli):
    kids=[(c,split(s,c)[0]) for c in ch[z] if s%c==0]; val=v*prod(cost(c,f)[0] for c,f in kids)
    if val<best:
     ext=s
     while (a:=gcd(ext,U))!=1:ext//=a
     val*=exterior_floor(ext,i)
     if val<best:best=val;arg=(e,kids)
   e+=2;v*=z*z
  return best,arg
 if want=='axes':
  assert not ex;axes={}
  for z in roots0:
   other=xf*mult*prod(cost(w,flo[w])[0] for w in roots if w!=z);poss={};e=2
   while other*z**e<=B:
    v=z**e;s=sig(z,e)
    if gcd(s,bad)==1 and all(s%pp for p,pp in moduli):
     kids=[(c,split(s,c)[0]) for c in ch[z] if s%c==0];f=v*prod(cost(c,l)[0] for c,l in kids);ext=s
     while (a:=gcd(ext,U))!=1:ext//=a
     f*=exterior_floor(ext,i)
     if other*f<=B:poss[e]=f
    e+=2
   axes[z]=poss
  return xf*mult*prod(cost(w,flo[w])[0] for w in roots if w not in roots0),axes
 result=xf*mult*prod(cost(z,flo[z])[0] for z in roots);chosen=[]
 if want:
  def go(z,l):
   a=cost(z,l)[1]
   if a:
    e,ks=a;chosen.append((z,e));
    for c,f in ks:go(c,f)
  for z in roots:go(z,flo[z])
 return result,chosen
