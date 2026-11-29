"""Mandatory 5-square, lower-bound bans, and exact upper abundancy on the single-generic boundaries."""
from pathlib import Path
import sys
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parents[1]));from Verify import *
from functools import lru_cache
from collections import Counter
from math import prod
U=set(graph)|sm;J=lambda p:Q(p*p+p+1,p*p); F0=Q(121,81)*Q(993,961)*Q(3230,3229) # 3^4 minimum
EUL=[17,29,53,61,2212009,3348577]; HIGH=[13,17,23,29,37,41,43,47,53,59,61,67,71,97,181,307,631,1723,1801,3169,3541,5113,990151,2212009,3348577,8715961,3737657091169]
@lru_cache(None)
def ban_from(x,forb):
 b=set(forb);todo=deque(b)
 while todo:
  for t in rev[todo.popleft()]:
   if t!=x and t not in b:b.add(t);todo.append(t)
 return b
qmax=Q(T+1,T)
def run():
 out=[]
 for role,L in [('q',EUL),('r',HIGH)]:
  for x in L:
   b=ban(x)
   assert upper(x,b|{5})[0]*qmax<2
   # 5^2 mandatory, giving 31. x mandatory too. Other small bases would be exact squares; lower-bound forbidden or force a forbidden small-square output.
   lower=F0*J(5)*(Q(x+1,x) if role=='q' else J(x))
   forbidden2=forbidden|{p for p in sm-fixed-{5,x} if lower*J(p)>2}
   b=ban_from(x,frozenset(forbidden2));u=upper(x,b)[0]*qmax
   if x in b or 5 in b or u<2 or lower>2:continue
   if role=='q' and any((x+1)%p==0 for p in b):continue
   out.append((role,x,b));print(role,x,float(u),len(forbidden2-forbidden))
 return out
if __name__=='__main__': run()
