"""Discovery-only bounded bidirectional expansion. Produce prime-certified edges in separate file."""
from pathlib import Path
import sys,json
from collections import deque
from sympy import factorint,isprime,primitive_root
P=Path(__file__).resolve().parent; ROOT=P.parent;D={int(k):v for k,v in json.loads((ROOT/'Expanded.json').read_text()).items()}; old=set(D);visited={};M=2**64;H={3,31,3229};F={7,11,19}
rev={}
for x,ns in D.items():
 for y in ns:rev.setdefault(y,[]).append(x)
def ban(r):
 q=deque(F);b=set(F)
 while q:
  for x in rev.get(q.popleft(),[]):
   if x!=r and x not in b:b.add(x);q.append(x)
 return b
fixed=[13,17,23,29,37,41,43,47,53,59,61,67,71,97,181,307,631,1723,1801,3169,3541,5113,990151,2212009,3348577,8715961,3737657091169]
seeds=set().union(*[{x for x in range(5,30000) if isprime(x) and x not in banx} for banx in map(ban,fixed)])-H-F
Q=deque((x,0) for x in sorted(seeds));E={}
while Q:
 x,d=Q.popleft()
 if d>8 or x in visited or x in H|F:continue
 visited[x]=d
 n=x*x+x+1
 # Trial division identifies new factors cheaply; bounded rho for small p^2.
 ds={int(y) for y in factorint(n,limit=25000 if x<10**10 else 2500,use_pm1=False) if y<M and isprime(y)}-H
 if ds: E[x]=sorted(ds);Q.extend((y,d+1) for y in ds)
need=set(E)|{y for v in E.values() for y in v};C={}
while need:
 x=need.pop()
 if x<=30000 or x in C:continue
 ds=sorted(map(int,factorint(x-1)));C[x]=[int(primitive_root(x)),ds];need.update(ds)
(P/'More.json').write_text(json.dumps(E,separators=(',',':'))+'\n');(P/'MorePrimes.json').write_text(json.dumps(C,separators=(',',':'))+'\n');print(len(seeds),len(E),len(C))
