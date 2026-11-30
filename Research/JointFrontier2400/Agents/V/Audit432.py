"""Evaluate all nine optional-Euler paths using separate DP; three fixed via VerifyFixed.
Read frozen patch and archived graph as untrusted hints, replay prime certificates.
"""
import json,sys
from pathlib import Path
from math import prod,gcd
from collections import defaultdict
from functools import cache
from VerifyFixed import v,sg
P=Path(__file__).resolve().parent;HIST=P.parents[2]/'UnifiedEvening2400';sys.path.insert(0,str(HIST.parent/'Nov25/Compose'));import Compose as primelib
import gzip
pack=json.load(gzip.open(HIST/'A/PackedEven432.json.gz'));patch=json.loads((P.parent/'A/Patch.json').read_bytes());patches={tuple(map(tuple,case['prefix'])):case for case in patch}
@cache
def prime(n):
 if n<2**64:return primelib.pc.prime64(n)
 if n==4337178181540035151741:
  fs=[2,2,3,5,7,571,54011,334841784287];return prod(fs)==n-1 and all(prime(z) for z in fs) and all(any(pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//z,n)-1,n)==1 for a in range(2,100)) for z in fs)
 for st in pack['certs'][str(n)]:assert st[0]==n;n=primelib.pc.level(*st)
 return primelib.pc.prime64(n)
def graph(path):
 node=pack['nodes'][str(path[1][1])]
 for z,a in path[2:]:assert node['p']==z;node=node['cases'][str(a)]
 data=pack['trees'][node['tree']];case=patches[tuple(path)];r=data['roots']+case['roots'];es=set(map(tuple,data['edges']));assert set(map(tuple,case['removed']))<=es
 return r, list(es-set(map(tuple,case['removed']))|set(map(tuple,case['added']))),data['head']
B=10**2400;Q=10**283

def strip(y,z):
 while (d:=gcd(y,z))>1:y//=d
 return y

def main():
 H=P.parents[2]/'UnifiedEvening2400';accepted=json.loads((H/'A/Accepted.json').read_bytes());t=11842464881317660217
 cells=json.loads((H/'Pivots/dual432-16.json').read_bytes());assert len(cells)==461 and all(k==2 and 2*19**i*t**j-1>Q for i,j,k in cells)
 for f,tails in accepted['even'].items():
  for tail in tails:
   path=[(19,432),(t,int(f)),*map(tuple,tail)];reserved=int(f)==16
   if reserved and any(h%2 for p,h in path):assert all(p<Q for p,h in path if h%2);continue
   assert all(h%2==0 for p,h in path)
   r,es,hd=graph(path);hs=dict(path);X=prod(z**h for z,h in path);S=prod(sg(z,h) for z,h in path);D=strip(S,prod(hs));vs=set(r)|set(q for q,z in es);par=dict(es);kids=defaultdict(list)
   assert len(r)==len(set(r)) and len(par)==len(es) and not set(par).intersection(r) and not vs.intersection(hs)
   assert all(prime(q) and (D%q==0)==(q in r) for q in vs)
   for q,z in es:assert z in vs;kids[z].append(q)
   order=r[:];seen=set(r)
   for z in order:
    for q in kids[z]:assert q not in seen;seen.add(q);order.append(q)
   assert seen==vs
   if reserved:assert max(vs)<Q and all(sg(z,h)<Q for z,h in tail)
   # Use entire non-support from distinct actual output rows as product,
   # not lcm; no need to strip D since its origin is disjoint from new rows.
   support=prod(vs)*prod(hs);bare=X*strip(D,prod(r));pool={z:prod(kids[z]) for z in vs}
   @cache
   def price(z,h,E):
    best=B+1
    for odd in ([0,1] if E and z%4==1 else [0]):
     step=4 if odd else 2;a=h+(1-h)%4 if odd else h+h%2
     for _ in range(hd):
      n=z**a
      if n>=best:break
      y=sg(z,a)//(2 if odd else 1);c=n*(strip(y,support) if not reserved or y<Q else 1);ac=gcd(pool[z],y);opts=[]
      if ac>1:
       for b in kids[z]:
        if ac%b:continue
        lb=v(y,b);w=price(b,lb,False);c*=w
        if E and not odd:opts.append((w,price(b,lb,True)))
      best=min(best,c,*[c//u*w for u,w in opts]);a+=step
     best=min(best,z**a)
    return best
   pp=[price(z,v(D,z),False) for z in r];ans=bare*prod(pp)
   if not reserved:ans=min([ans]+[ans//n*price(z,v(D,z),True) for z,n in zip(r,pp)])
   else:ans*=Q
   print(f,tail[-1],'floor',len(str(ans))-1,'PASS',ans>B,flush=True);assert ans>B
if __name__=='__main__':main()
