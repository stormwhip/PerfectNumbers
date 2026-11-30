"""Local exact small-support feasibility. Give each true compelled base a minimal admissible exponent, respecting frozen target capacities, bans and individual source abundancy. No multiplicative transfer of hypothetical input powers."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent));from Single42 import *
from functools import cache
@cache
def const(j):return sig(7,12)*sig(Q,42)*sig(173,j)
def cut(j,h):
 P=[(7,12),(Q,42),(173,j),(3,h)];D=const(j)*sig(3,h);fixed=dict(P);I=Fraction(D,prod(p**e for p,e in P));K={p for p in small if p not in fixed and not D%p};v={p:0 for p in K};caps={z:0 for z in fixed}
 for p in K:
  while not D%p**(v[p]+1):v[p]+=1
 for p,e in P:
  while not D%p**(caps[p]+1):caps[p]+=1
  if caps[p]>e:return 'capacity'
 if not D%19:return 'banned'
 a={p:v[p]+v[p]%2 for p in K};b={p:v[p]+(1-v[p])%4 for p in K if p%4==1};ban={19}
 def rat(p,e):return Fraction(sig(p,e),p**e)
 def price():
  val=I*prod(rat(p,e) for p,e in a.items());return val*min([Fraction(1)]+[rat(p,e)/rat(p,a[p]) for p,e in b.items()])
 for _ in range(3):
  for p in K:
   opts=[(a,2)]+([(b,4)] if p in b else [])
   for opt,d in opts:
    for i in range(50):
     n=sig(p,opt[p]);
     if all(n%z for z in ban) and all(n%z**(e-caps[z]+1) for z,e in P):break
     opt[p]+=d
  if price()>2:return 'abundance'
  for p in small[:25]:
   if p in K|set(fixed)|ban:continue
   a[p]=2
   if p%4==1:b[p]=1
   if price()>2:ban.add(p)
   del a[p];b.pop(p,None)
 return None
if __name__=='__main__':
 assert __debug__
 for j,lo,hi in [(2,2,828),(6,8,170),(10,2,698)]:
  res=[]
  for h in range(lo,hi+1,2):
   if h in old[j]:continue
   P=[(7,12),(Q,42),(173,j),(3,h)];
   if certificate(P):continue
   if cut(j,h):res.append(h)
  print('EXTRA',j,res,flush=True)
