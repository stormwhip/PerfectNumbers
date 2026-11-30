"""Finite integer proof. Baseline E3 assumptions and frozen R,Rp are named in Proof.md."""
from pathlib import Path
from collections import Counter
from itertools import accumulate
from math import gcd,isqrt
import sys,json,gzip
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'JointFrontier2400/Agents/V'))
from VerifyFixed import prime64
from AuditE3 import sieve,check_window
X=3**856;W=3*X;A=(W-1)//2; B=10**2400; R=17140000000002; Rp=514200000000002; bad=7*11*13*19*31

def price(L):
 K=L*L; inc=Counter();out=Counter();seen=set()
 for p,t,w in json.load(gzip.open(HERE/f'Network{L}.json.gz')):
  assert (p,t) not in seen and type(w) is int and w>0
  seen.add((p,t)); assert (p*p+p+1)%t==0 and gcd(p*p+p+1,bad)==1
  inc[p]+=w;out[t]+=w
 ps=sieve(L); small=set(ps)
 for p in inc.keys()|out.keys():
  assert p%3==1 and p<2**63 and (p in small if p<=L else prime64(p)) and A%p and bad%p
  # For a nonsupplier the first even exponent 2 is impossible (all named p == 1 mod 3).
  f=4
  while f<14 and ((f+1)%3==0 or gcd((p**(f+1)-1)//(p-1),bad)!=1):f+=2
  assert 1<<out[p]<=p**(f*32)
  if p>L and gcd(p*p+p+1,bad)==1:assert (K**32<<out[p])<=(p**64<<inc[p])
 units=[K]*856
 for p in ps:
  if p%3!=1 or bad%p==0:continue
  j=1;prev=0
  while True:
   exp=3**j-1;z=p**(exp-prev)
   if z>=K or gcd((p**(exp+1)-1)//(p-1),bad)!=1:break
   if j==1:
    z=(z**32<<inc[p])>>out[p]
    for _ in range(5):z=isqrt(z)
   assert z>0;units.append(min(K,z));prev=exp;j+=1
 return [1,*accumulate(sorted(units)[:856],int.__mul__)],out

def horizon(s,M):
 y=3**s;k=856-s; J=[Rp**(2*i) for i in range(k+1)]
 def ok(m):
  q=2*y*m-1
  return any((u:=X*q*M[k-i])*max(A*R,v)<=B and 2*u*q*v<=3*B and u*q*y*max(A,v)<=B*max(W,q)*(W//y+4) for i,v in enumerate(J))
 lo=0;hi=1
 while ok(hi):lo,hi=hi,2*hi
 while lo+1<hi:
  mid=(lo+hi)//2
  if ok(mid):lo=mid
  else:hi=mid
 return lo

def full_domain():
 assert pow(3,3**9-1)>B and 3**(856+5*(856-8))>B and 43**2>3**5 and A%857
 assert all(p%3!=1 or bad%p==0 or gcd(p*p+p+1,bad)>1 for p in sieve(42))
 assert len([x for x in sieve(857) if x==857])==1

if __name__=='__main__':
 assert __debug__; full_domain();L=int(sys.argv[1]) if len(sys.argv)>1 else 5000003
 M,out=price(L);print('debit bits',(max(out.values())+31)//32,flush=True)
 for s in range(759,857):
  H=horizon(s,M);print('s,H',s,H,flush=True)
  if H>1000000:break
  if H:check_window(s,H,M)
 print('PASS internal 759..',s-1 if H>1000000 else s)

