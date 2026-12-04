"""h42 branch price: force exact input rows, then certify disjoint mixed forest + parity."""
from functools import cache
from pathlib import Path
from math import gcd,prod,isqrt
import json,sys,gzip,hashlib
H=Path(__file__).resolve().parent;R=H.parents[1];hi=H.parent/'HighNext';sys.path.insert(0,str(R/'ProofTreeV22'));from BigPrime import prime64,certify_ecpp
P,T=4534166740403,864044859804315043;X=7**18*P**42;B=10**2400;D=419*((P**43-1)//(P-1));Q0=2*P**32-1
@cache
def sig(z,e):return (z**(e+1)-1)//(z-1)
@cache
def snapshot():
 d=json.loads((H/'Packet.json').read_bytes());j={'edges':d['edges']};reg=d['ecpp'];pock=d['pock']
 @cache
 def prime(n):
  if n<2**64:return prime64(n)
  if str(n) in reg:return certify_ecpp(n,reg[str(n)])
  assert str(n) in pock
  rows=pock[str(n)];qs=set();F=1
  for q,e,a in rows:
   assert e>0 and 1<q<n and q not in qs and prime(q);qs.add(q);F*=q**e;assert pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//q,n)-1,n)==1
  return F*F>n and (n-1)%F==0
 hs={};allp={419,T,3,5}
 for key,vals in d['memo'].items():
  z,e=map(int,key.split());assert all(prime(x) and x not in (7,19,2,P) and x<Q0 for x in vals);allp.update(vals);hs.setdefault(z,set()).update(vals)
 for c,z in j['edges']:
  assert prime(c) and c<Q0;allp.add(c);hs.setdefault(z,set()).add(c)
 assert all(prime(z) for z in (419,T)) and D%T==0 and D%419==0 and (7**19-1)//6==419*P
 j['valid']=set(allp)
 return hs,sorted(allp),j

def setup(exact,ban,extra=(),variant=0):
 hs,pr,j=snapshot();Xf=X*prod(z**e for z,e in exact);fixed=dict([(7,18),(P,42),*exact]);S=prod(sig(z,e) for z,e in exact);orig=D*S;out=orig
 if gcd(orig,ban)>1:return
 for z,e in fixed.items():
  if (z in [p for p,k in exact] and (z in (2,7,P,19) or z>=Q0)) or e%2:return
  for _ in range(e):
   if out%z:break
   out//=z
  if out%z==0:return
 roots={c for c in pr if c not in fixed and out%c==0};roots.update(z for z in extra if z not in fixed);nodes=set(roots);ch={};floor={}
 for z in roots:
  v=0
  while out%z==0:out//=z;v+=1
  floor[z]=max(2,v+v%2)
 def add(z,c):
  if z in nodes and c not in nodes and c not in fixed and ban%c and out%c:nodes.add(c);ch.setdefault(z,[]).append(c);return True
 for c,z in j['edges']:add(z,c)
 queue=sorted(nodes,reverse=True) if variant==0 else list(nodes)
 while queue:
  z=queue.pop()
  for c in sorted(hs.get(z,())):
   if add(z,c):queue.append(c)
 U=2*7*P*out*prod(fixed)*prod(nodes)
 @cache
 def strip(s):
  while (g:=gcd(s,U))>1:s//=g
  return s
 return Xf,S,out,roots,ch,floor,strip,orig,fixed

def price(st,ban,i,pure=False):
 if not st:return B+1,None
 Xf,S,out,roots,ch,floor,strip,orig,fixed=st;V=P**i;Q=2*V-1
 def exterior(s):
  if s<Q:return True
  k=(-s)%V or V
  if Q*k>s:return True
  if s<Q*V:return s%k!=0 or (s//k)%4!=1
  return False
 mult=(Q*out if exterior(S) else max(Q,out)) if not pure else Q
 @cache
 def mp(z):
  best=B+1;e=floor.get(z,2);arg=None
  while (v:=z**e)<best:
   s=sig(z,e)
   if gcd(s,ban)==1 and all((orig*s)%p**(k+1)!=0 for p,k in fixed.items()):
    cs=[c for c in ch.get(z,[]) if s%c==0];k=v*prod(mp(c)[0] for c in cs)
    if not pure:
     raw=strip(s)
     if exterior(raw):k*=raw
    if k<best:best,arg=k,(e,cs)
   e+=2
  return best,arg
 return Xf*mult*prod(mp(z)[0] for z in roots),(mp,roots)
if __name__=='__main__':
 import math
 for e in (2,4,6,10,12):
  for bn in (57,95):
   m,st=price(setup(((T,e),),bn),bn,35);print(e,bn,round(math.log10(m),1),flush=True)
