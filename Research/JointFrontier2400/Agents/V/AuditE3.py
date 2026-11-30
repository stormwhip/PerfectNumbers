"""Read integer dual hints, certify balances, reconstruct marginal prices and depths."""
from pathlib import Path
from collections import Counter, defaultdict
from math import gcd,isqrt,prod
from functools import cache
from itertools import accumulate
import json,gzip,sys
from VerifyFixed import prime64
B=10**2400;X=3**856;W=3*X;A=(W-1)//2;R=17140000000002;Rp=514200000000002
bad=7*11*13*19*31

def sieve(n):
 a=bytearray([1])*(n+1);a[:2]=bytes(2)
 for i in range(2,isqrt(n)+1):
  if a[i]:a[i*i::i]=bytes((n-i*i)//i+1)
 return [j for j in range(n+1) if a[j]]

def price(L):
 K=L**2;edges=json.load(gzip.open(Path(__file__).parent.parent/'C'/f'Dual{L}.json.gz'));debit=Counter();credit=Counter();parents=defaultdict(list);weights={}
 for p,t,w in edges:
  assert (p,t) not in weights and 0<w<10000 and (p*p+p+1)%t==0 and gcd(p*p+p+1,bad)==1
  debit[t]+=w;credit[p]+=w;parents[t].append(p);weights[p,t]=w
 for z in debit.keys()|credit.keys():assert z%3==1 and prime64(z) and z<min(R,2*3**680-1) and A%z and bad%z
 for _ in range(len(weights)+1):
  changed=False
  for z in debit:
   banned=gcd(z*z+z+1,bad)>1;cap=(z**(128 if banned else 64)).bit_length()-1
   if z>L and not banned:cap=min(cap,credit[z]+(z**64//K**32).bit_length()-1)
   assert cap>=0
   for p in parents[z]:
    d=min(weights[p,z],max(0,debit[z]-cap));weights[p,z]-=d;debit[z]-=d;credit[p]-=d;changed|=bool(d)
  if not changed:break
 else:raise ValueError('repair did not converge')
 for t,ow in debit.items():
  banned=gcd(t*t+t+1,bad)>1;assert 2**ow<=t**(128 if banned else 64)
  if not banned and t>L:assert K**32*2**ow<=t**64*2**credit[t]
 units=[K]*856
 for z in sieve(L):
  if z%3!=1 or bad%z==0:continue
  k=1;prev=0
  while True:
   exponent=3**k-1;n=z**(exponent-prev)
   if n>=K:break
   if gcd((z**(exponent+1)-1)//(z-1),bad)>1:break
   if k==1:
    cost32=(n**32<<credit[z])//2**debit[z]; lo=0;hi=K+1
    while lo+1<hi:
     mid=(lo+hi)//2
     if mid**32<=cost32:lo=mid
     else:hi=mid
    n=lo
   assert n;units.append(n);prev=exponent;k+=1
 return [1,*accumulate(sorted(units)[:856],int.__mul__)],2**((max(debit.values())+31)//32)

def check_window(s,H,M):
 ps=sieve(250000); y=3**s;room=B//(X*M[856-s]);post=0
 live=bytearray([1])*(H+1)
 for p in ps:
  if p in (2,3):continue
  a=pow(2*y,-1,p)
  if a<=H:live[a::p]=bytes((H-a)//p+1)
 for m in range(1,H+1,2):
  q=2*y*m-1
  if gcd(m,bad*3)>1 or not live[m]:continue
  assert q*R**500>room
  if not any((q-1)%o==0 and o%3 and q*R**(o-1)<=room for o in range(5,501,2)):continue
  assert q*R**500>room
  if pow(2,q-1,q)!=1:continue
  o=5
  while R**(o-1)*q<=room:
   if (q-1)%o==0 and o%3:
    assert q**o>room
    for b in range(2,500):
     u=pow(b,(q-1)//o,q)
     if pow(u,o,q)==1 and all(pow(u,n,q)!=1 for n in range(1,o)):break
    else:raise AssertionError('generator not found')
    for n in range(1,o):
     r=pow(u,n,q)
     if gcd(n,o)==1 and R<=r and r**(o-1)*q<=room:assert A%r!=0
    post+=1
   o+=2
 print('full conditional order tables',post)

def main():
 L=int(sys.argv[1]) if len(sys.argv)>1 else 260000;M,F=price(L);print('dual',L,'refund',F,flush=True)
 ps=sieve(600);start=724;end=int(sys.argv[2]) if len(sys.argv)>2 else 756
 for s in range(start,end+1):
  k=856-s;y=3**s;m=1
  while gcd(m,3*bad)!=1 or any((2*m*y-1)%p==0 for p in ps):m+=2
  q=2*y*m-1; V=[Rp**(2*i) for i in range(k+1)]
  assert all(2*X*q*q*M[k-i]*max(A*R,w)>3*B*F for i,w in enumerate(V)),('exterior',s)
  def ok(m):
   q=2*y*m-1
   for i,w in enumerate(V):
    u=X*q*M[k-i]
    if u*max(A*R,w)<=B and 2*u*q*w<=3*B and u*q*y*max(A,w)<=B*max(W,q)*(W//y+4):return True
   return False
  if ok(1):
   h=1
   while ok(h*2):h*=2
   lo=h;hi=2*h
   while lo+1<hi:
    mid=(lo+hi)//2
    if ok(mid):lo=mid
    else:hi=mid
   print('interior',s,'m <=',lo,flush=True);check_window(s,lo,M)
 print('PASS full E3',start,end)
if __name__=='__main__':main()
