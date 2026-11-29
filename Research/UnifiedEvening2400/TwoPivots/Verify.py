"""Stock-Python replay of cells forced ordinary by the frozen Euler identity."""
from pathlib import Path
from math import gcd,prod
from functools import cache
import sys,json,gzip
H=Path(__file__).resolve().parent;R=H.parents[1];sys.path[:0]=[str(R/'FinalNight2400/Triple')];import CellForests as old
from Discrete import p,e,s,t,G,B
C=old.C

def rec(rows,roots,owners,head):
 X=prod(q**k for q,k in rows);raw=prod(G(q,k) for q,k in rows);D=raw//gcd(raw,X);pool=X*D*prod(q for q,z in owners);kids={q:[] for q in [*roots,*(q for q,z in owners)]}
 for q,z in owners:kids[z].append(q)
 def vp(n,q):
  h=0
  while n%q==0:n//=q;h+=1
  return h
 @cache
 def node(z,h):
  a=h+h%2;v=B+1
  for _ in range(head):
   n=z**a
   if n>=v:break
   y=(z*n-1)//(z-1);c=y
   while (g:=gcd(c,pool))>1:c//=g
   v=min(v,n*c*prod(node(u,vp(y,u)) for u in kids[z] if not y%u));a+=2
  return min(v,z**a)
 return X*(D//prod(z**vp(D,z) for z in roots))*prod(node(z,vp(D,z)) for z in roots)

def loadbook(pack):
 seen=set()
 @cache
 def prime(q):
  assert type(q)==int and q>2;z=q
  if z>=2**64:
   for row in pack['ecpp'][str(z)]:assert row[0]==z;z=C.pc.level(*row)
   seen.add(str(q))
  assert C.pc.prime64(z);return True
 return seen,prime

def verify(rem=None):
 assert __debug__;rem=set(old.verify() if rem is None else rem); pack=json.load(gzip.open(H/'Plain.json.gz'));seen,prime=loadbook(pack);done=set()
 for key,d in pack['cases'].items():
  i,j=map(int,key.split(','));assert (i,j) in rem and (i,j) not in done; rows=[(p,e),(s,i),(t,j)];st=C.State(rows); assert not st.conflict and st.base<=B and not st.bad and not st.fixed_euler and st.S%t==0 and st.S%(t*t)!=0
  rr,ed,h=d['roots'],d['owners'],d['head']; C.validate_forest(st,rr,ed,h,prime); V=set(rr)|{c for c,z in ed};assert all(z%4!=1 or (z+1)%t**(j-1) for z in V);st.fixed_euler=True # no Euler coupon within V (outside is free)
  a=C.Forest(st,rr,ed,h).lower()[0];b=rec(rows,rr,ed,h);assert a==b and a>B;done.add((i,j))
 assert seen==set(pack['ecpp']); print('verified plain',len(done),'ECPP',len(seen),'remaining',len(rem-done),flush=True);return rem-done
if __name__=='__main__':verify()
