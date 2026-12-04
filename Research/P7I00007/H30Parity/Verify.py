"""h30/3-present whole fiber cut, P^20 congruence valid uniformly through i=29."""
from pathlib import Path
import json,sys
from math import gcd,prod,isqrt
from functools import cache
sys.set_int_max_str_digits(0)
H=Path(__file__).resolve().parent;R=H.parents[1];sys.path.insert(0,str(R/'ProofTreeV22'));from BigPrime import prime64,certify_ecpp
P,A,Y,Z=4534166740403,17878280079193,419,147772953578403671119561
V=P**20;Q=2*V-1;B=10**2400;X=7**18*P**30;D=419*((P**31-1)//(P-1));C=D//(A*Y)
@cache
def sig(z,e):return (z**(e+1)-1)//(z-1)

def split(n,p):
 e=0
 while n%p==0:n//=p;e+=1
 return e,n

@cache
def book():
 j=json.loads((H/'Forest.json').read_bytes());pr=json.loads((H.parent/'HighNext/Prime.json').read_bytes());ecpp=pr['ecpp']|j['ecpp'];pock=pr['pock']|j['pock']
 @cache
 def prime(z):
  if z<2**64:return prime64(z)
  if str(z) in ecpp:return certify_ecpp(z,ecpp[str(z)])
  rows=pock[str(z)];fac={p:e for p,e,a in rows};f=prod(p**e for p,e in fac.items());return len(fac)==len(rows) and all(1<p<z and e>0 and prime(p) and pow(a,z-1,z)==1 and gcd(z,pow(a,(z-1)//p,z)-1)==1 for p,e,a in rows) and (z-1)%f==0 and f*f>z
 labels={A,Y,3}|set(j.get('extra',[]))|{c for c,z in j['edges']};assert all(prime(z) and 2<z<Q and z not in (7,19,P) for z in labels)
 assert Z in labels and prime(P) and (7**19-1)//6==419*P and D==A*Y*C and gcd(C,prod(labels)*X)==1 and isqrt(C)**2!=C and C%31
 # If a prime c|C then ord_c(P)=31, hence c=1 mod 62. Scan every such candidate, including composites.
 assert all(C%(62*k+1) for k in range(1,(10**6-1)//62+1));return j,labels

def priced(E=(),axis=False):
 j,labels=book();fx={7:18,P:30}|dict(E);x=prod(z**e for z,e in fx.items());S=prod(sig(z,e) for z,e in fx.items());assert S%2==1
 if S>2*x or gcd(S,95)>1 or any(S%z**(e+1)==0 for z,e in fx.items()):return B+1
 d=S//gcd(S,x);assert gcd(d,x)==1
 roots=({A,Y,3}|({z for z in labels if d%z==0} if E else set()))-set(fx);used=set(roots);kids={};floor={};out=d
 for z in roots:v,out=split(out,z);floor[z]=max(2,v+v%2)
 for c,z in j['edges']:
  if z in used and c not in used and c not in fx and 95%c:
   assert out%c;used.add(c);kids.setdefault(z,[]).append(c)
 U=x*out*prod(used)*2
 @cache
 def extfloor(n):
  k=-n%V;k+=V*((n-k)*pow(V,-1,4)%4);k=k or 4*V
  if k>n//Q or (k+4*V>n//Q and n%k):return n
  return k
 def neq(n):
  # q may divide n only if there is a local candidate quotient.
  if n<Q:return True
  k=-n%V or V
  return k>n//Q or (k+V>n//Q and (n%k or (n//k)%4!=1))
 @cache
 def cell(z,e):
  s=sig(z,e)
  if gcd(s,95)>1 or any(S*s%p**(v+1)==0 for p,v in fx.items()):return B+1
  n=s
  while (g:=gcd(n,U))>1:n//=g
  mult=z**e*extfloor(n)
  for c in kids.get(z,[]):
   if s%c==0:mult*=price(c,split(s,c)[0])
  return mult
 @cache
 def price(z,k):
  b=10**780;e=max(floor.get(z,2),k+k%2)
  while z**e<b:b=min(b,cell(z,e));e+=2
  return b
 ext=Q*out if all(neq(sig(z,e)) for z,e in E) else max(out,Q)
 # Additional ordinary prime mass from *opaque* nonsquare C, never charged as a node, fixed row or stripped output.
 bonus=10**6 if out%C==0 and gcd(C,out//C)==1 else 1
 assert gcd(C,prod(used)*x)==1
 pre=x*ext
 if axis:
  costs={z:price(z,floor[z]) for z in roots};assert roots=={3,A,Y};ls={}
  for z in (A,Y):
   other=pre*prod(c for y,c in costs.items() if y!=z);e=2;lst=[]
   while other*z**e<=B:
    if other*cell(z,e)<=B:lst.append((e,cell(z,e)))
    e+=2
   ls[z]=lst
  # Deliberately omit bonus here, recovering all baseline axes.
  return [(a,l) for a,v in ls[A] for l,w in ls[Y] if pre*costs[3]*v*w<=B]
 return pre*prod(price(z,floor[z]) for z in roots)*bonus

def run():
 assert __debug__ and sig(A,2)%Z==0
 pairs=priced(axis=True);rows=[];splits=[]
 for a,l in pairs:
  E=((A,a),(Y,l));v=priced(E)
  if v>B:rows.append([a,l,'direct',len(str(v))-1]);continue
  # Charge only fixed debt to determine exact Z tail. All these rows have small sigma and cannot emit q.
  assert a==2 and sig(A,a)<Q and sig(Y,l)<Q
  x=X*A**a*Y**l;S=D*P*sig(A,a)*sig(Y,l);d=S//gcd(S,x);assert gcd(d,x)==1;e,out=split(d,Z);assert e>=1
  g=max(2,e+e%2);vals=[]
  while x*Q*out*Z**g<=B:
   w=priced(E+((Z,g),));assert w>B,(a,l,g);vals.append([g,len(str(w))-1]);g+=2
  rows.append([a,l,'Z',g,vals]);splits.append(l)
 assert set(splits)=={2,6,40} and len(pairs)==10;return rows
if __name__=='__main__':
 d=run();p=H/'Ledger.json';print('All 3-present h30 cases closed:',[(a,l,k,z) for a,l,k,z,*etc in d]);
 if sys.argv[1:]==['--write']:p.write_text(json.dumps(d,separators=(',',':'))+'\n')
 else:assert not sys.argv[1:] and json.loads(p.read_bytes())==d
