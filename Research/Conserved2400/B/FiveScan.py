"""Positive 5 endpoint: direct size, support from sigma(5^d), order-5 demand, independent no-three-supply child forest. Exact integer mode."""
from pathlib import Path
from functools import cache
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from PlusFive import *

SMALL=sieve(1000);assert 41**5<1000**3

def fivebase(d,mode):
 # d ordinary units via ordinary rows + Euler + at most 4 emitter units using baseline simple-order facts; choose Euler all credited to avoid any unjustified extra.
 z=10**10000
 rr=[R**(4*i) for i in range(d+1)];p41=[41**(4*i) for i in range(d+1)]
 for u in range(d+1):
  q=(2*X-1)*5**u;k=max(0,d-u-(0 if u else 4))
  # internal 5 supply may be on A; enumerate every i, internal costs Rp5>=R.
  for i in range(k+1):
   J=max(A*R,rr[i]);H=max(J,2*q*rr[i]//3,q*X*max(A,rr[i])//(max(W,q)*7)) if mode else 2*q*J//3
   cur=X*q*p41[k-i]*H;z=min(z,cur)
   if rr[i]>=A*R and cur>z:break
 return z

def forest(d,mode):
 U=(5**(d+1)-1)//4;name=f'next970/forests/{d}-{mode}.json';o={};roots=[5];
 if name in Z.NameToInfo:o=dict(json.loads(Z.read(name))['owners'])
 for t in fact5(d):o[t]=5
 for nm in sorted(n for n in Z.namelist() if n.startswith('next970/nforests/') and n.endswith('.json')):
  for t,p in json.loads(Z.read(nm))['ow']:o.setdefault(t,p)
 child=defaultdict(list);s=set(roots);todo=roots[:];e=defaultdict(list)
 for t,p in o.items():
  if t!=5:child[p].append(t)
 def ok(t):return prime(t) and A%t and t<Q and (mode or nosource(t))
 assert ok(5)
 while todo:
  p=todo.pop()
  for t in child[p]:
   if not ok(t):continue
   assert t not in s;s.add(t);todo.append(t);e[p].append(t)
 P=prod(s)*A;cap=10**900
 @cache
 def net(p,k):
  best=cap;h=max(2,k+k%2)
  if p==5:h=d
  z=p**h
  while z//41**16<best:
   y=(p*z-1)//(p-1)
   if gcd(y,3*bad)==1:
    b=0;tmp=y
    while tmp%5==0:b+=1;tmp//=5
    assert b<=4 or p**h>B
    # Input minus the already purchased 5 supply units. Every positive supplier is >=41 (Euler handled separately).
    v=z//41**(4*b);assert v>=1
    while (g:=gcd(tmp,P))>1:tmp//=g
    # On unowned residues, normalized coefficient ln t - ln41 for possible 5-suppliers t==1 mod5,
    # else full raw log. Strip small t and avoid all shared emitter mass.
    if tmp<Q:
     for t in SMALL:
      while tmp%t==0:
       tmp//=t
       if mode or nosource(t):v*=max(1,t//(41 if t%5==1 else 1))
     if mode and tmp>1:
      # t>=1000 implies 41^5<1000^3 so surplus factor >= tmp^(2/5).
      lower=tmp*tmp;lo0=1;hi0=1<<((lower.bit_length()+4)//5)
      while lo0+1<hi0:
       mm=(lo0+hi0)//2
       if mm**5<=lower:lo0=mm
       else:hi0=mm
      v*=lo0
    for t in e[p]:
     if v>=best:break
     if y%t==0:
      w=y;n=0
      while w%t==0:n+=1;w//=t
      v*=net(t,n)
    best=min(v,best)
   if p==5:break
   h+=2;z*=p*p
  return best
 return net(5,1),len(s)
if __name__=='__main__':
 for d in map(int,sys.argv[1:]):
  if gcd((5**(d+1)-1)//4,3*bad)>1:continue
  for m in [1,0]:
   f,n=forest(d,m);print(d,m,n,len(str(fivebase(d,m)*f))-1,flush=True)
