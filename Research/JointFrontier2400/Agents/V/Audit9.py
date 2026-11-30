"""Direct prime sieve on [1,10^8), gcd product-tree factoring, independent bounds."""
from VerifyFixed import sg,v,prime64
from math import isqrt,gcd,prod
from fractions import Fraction as F
from functools import cache
import json,gzip
from pathlib import Path
A=sg(7,906);C=10**55;cert=json.load(gzip.open(Path(__file__).resolve().parents[2]/'Seven9.json.gz'))
@cache
def prime(p):
 if p==2:return True
 if p<2**64:return prime64(p)
 ds=cert['pc'][str(p)];N=prod(int(f)**h for f,h in ds.items());assert N*N>p and (p-1)%N==0
 return all(int(f)<p and h>0 and prime(int(f)) and any(pow(b,p-1,p)==1 and gcd(pow(b,(p-1)//int(f),p)-1,p)==1 for b in range(2,256)) for f,h in ds.items())
@cache
def cheap(p):return F(p*p,49**(v(p*p+p+1,7) if p%7 in (2,4) else 0))

def replay(q,fs,exact,base,node):
 # Every exact entry includes both the actual exponent and already-charged cost.
 assert not fs.intersection(exact) and q not in fs|set(exact)
 optimistic=base*prod(map(cheap,fs))
 if node is True:assert optimistic>1;return
 p=node['split'];stop=node['stop'];assert p in fs and stop>=2 and stop%2==0 and optimistic*p**(stop-2)>(stop+1)**2
 for h in range(2,stop,2):
  branch=node['rows'][str(h)];S=sg(p,h);spent=base*F(p**h,49**v(S,7));left=fs-{p};taken={**exact,p:h}
  if branch is True:assert spent*prod(map(cheap,left))>1;continue
  ch=set(branch['factors']);assert all(b not in (2,7) and prime(b) and S%b==0 and A%b for b in ch)
  if branch.get('direct'):assert 19 in ch or {3,5}<=(ch|fs|set(exact)|{q});continue
  replay(q,(ch|left)-set(taken)-{q},taken,spent,branch['tree'])

def main():
 Q=10**8;s=bytearray([1])*(Q//2);s[0]=0 # s[i] for 2i+1
 for p in range(3,isqrt(Q)+1,2):
  if s[p//2]:start=p*p//2;s[start::p]=bytes((len(s)-1-start)//p+1)
 small=[p for p in range(3,300001,2) if s[p//2] and p!=7 and A%p];tr=[small]
 while len(tr[-1])>1:
  g=tr[-1];tr.append([g[i]*(g[i+1] if i+1<len(g) else 1) for i in range(0,len(g),2)])
 def factors(d,j,i):
  if j==0:yield d;return
  l=gcd(d,tr[j-1][2*i]);r=d//l
  if l>1:yield from factors(l,j-1,2*i)
  if r>1:yield from factors(r,j-1,2*i+1)
 counts=[0]*3;ts=[]
 for q in range(5,Q,4):
  if not s[q//2]:continue
  u=v(q+1,7);b=q**9;c=C*49**u
  if b>c:continue
  S=sg(q,9);assert v(S,7)==u
  if S%19==0 or (S*q)%15==0:continue
  counts[0]+=1;d=gcd(S,tr[-1][0]);fs=set(factors(d,len(tr)-1,0)) if d>1 else set()
  assert prod(fs)==d;price=prod(max(1,cheap(p)) for p in fs)
  if b*price>c:continue
  counts[1]+=1
  for p in cert['hints'].get(str(q),[]):
   assert p not in (2,7,q) and prime(p) and S%p==0 and A%p
   if p not in fs:price*=max(1,cheap(p));fs.add(p)
  if b*price>c:continue
  hit=cert['tree'][str(q)];fs=set(hit['factors']);assert all(p not in (2,7,q) and prime(p) and S%p==0 and A%p for p in fs)
  replay(q,fs,{},F(b,c),hit['tree']);counts[2]+=1;ts.append(q)
 print('direct sieve',counts,'trees',ts);assert counts[0]==38831
if __name__=='__main__':main()
