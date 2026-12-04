"""Independent ordinary-support case grid (none / low exact / full high tail).
No producer imports. Does not assume an unspecified prime is present, or that a
high-tail cell has the outgoing sigma of its first exponent.
"""
from functools import cache
from itertools import product
from math import gcd,prod

SMALL=tuple(p for p in range(3,100,2) if all(p%d for d in range(3,p,2)))
@cache
def power_sigma(p,e):
 x=p**e;return x,(p*x-1)//(p-1)

def excludes(fixed,required,absent,extra=(),head=6):
 """True iff EVERY scenario of our finite relaxation is contradictory."""
 fixed=dict(fixed); absent=set(absent);must={p:max(2,2*((k+1)//2)) for p,k in required.items()}
 for p in extra:must[p]=max(2,must.get(p,0))
 assert type(head) is int and head>=2 and head%2==0
 def axis(p):
  if p in fixed:return [('=',fixed[p])]
  lo=must.get(p,2)
  if p in absent:return [('absent',0)]
  o=[] if p in must else [('absent',0)]
  return o+[('=',j) for j in range(lo,head+1,2)]+[('>=',max(lo,head+2))]
 def dead(choices):
  fx=dict(fixed);req=must.copy();ban=absent.copy()
  for p,(mode,e) in zip((3,13),choices):
   if mode=='absent':ban.add(p)
   elif mode=='=':fx[p]=e
   else:req[p]=max(req.get(p,0),e)
  if ban&(fx.keys()|req.keys()):return True
  # All exact sigma contributions are joint. Gcd detects banned divisors;
  # small output supports from any exact row may force further ordinary primes.
  sf=prod(power_sigma(p,e)[1] for p,e in fx.items());xf=prod(p**e for p,e in fx.items())
  if gcd(sf,prod(ban))!=1 or any(sf%p**(e+1)==0 for p,e in fx.items()):return True
  for p in SMALL:
   if sf%p==0:req[p]=max(2,req.get(p,0))
  if ban&req.keys() or any(req.get(p,0)>e for p,e in fx.items()):return True
  # Never use sigma of a tail pivot to infer divisibility. Its abundancy is
  # monotone, so the first exponent provides an exact rational lower bound.
  n,d=sf,xf
  for p,e in req.items():
   if p not in fx:
    a,b=power_sigma(p,e);d*=a;n*=b
  return n>2*d
 return all(dead(c) for c in product(axis(3),axis(13)))

def verify_deductions(fixed,required,old_bans,new_bans,head=6):
 old=set(old_bans);more=set(new_bans);assert old<=more
 for p in sorted(more-old):
  assert p in SMALL and p not in fixed and p not in required
  assert excludes(fixed,required,old,(p,),head),('invalid support exclusion',p)
  old.add(p)
 return old
