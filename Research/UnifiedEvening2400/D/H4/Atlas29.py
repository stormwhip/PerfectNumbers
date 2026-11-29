"""Discover additional certified forbidden paths for a branch containing 29 and 5^2. GP/SymPy not needed for replay."""
import json,sys
from pathlib import Path
from collections import deque,defaultdict
from sympy import primerange,isprime,factorint,primitive_root
P=Path(__file__).resolve().parent;old={};RV=defaultdict(set);edge={};F={7,11,19};H={3,5,29,31,3229};F|={13,17,23,37,41,43,47,53,59,61,67,71,73,79,83,89} # all overabundant even for Euler29 with exp1, check in replay.
for ff in [P.parent/'Expanded.json',P/'More.json']:
 for x,ys in json.loads(ff.read_text()).items():old.setdefault(int(x),set()).update(ys)
for x,ys in old.items():
 if x in H:continue
 for y in ys:RV[y].add(x)
b=set(F)
def flood(xs):
 Q=deque(xs)
 while Q:
  y=Q.popleft()
  for x in RV[y]:
   if x not in b:b.add(x);Q.append(x)
flood(b)
T=330000;pr=list(map(int,primerange(3,T+1)));visited=set();tier=[x for x in pr if x not in b|H]; print('seeds',len(tier),flush=True)
# by increasing depth. As soon as one child is now forbidden, only that edge needed.
for depth in range(10):
 more=set(); ncheck=0
 for x in tier:
  if x in visited or x in b or x in H:continue
  visited.add(x);ncheck+=1
  if x.bit_length()>64:continue
  n=x*x+x+1
  # Use pre-indexed most common small forbidden residues already reachable.
  for y in (7,13,19,37,43,61,67,73,79,97,103,109,127,139,151,157,163,181,193,199,211,223,229,241,271,277,283,307,313,331,337,349,367,373,379,397,421,433,439,457,463,487,499):
   if y in b and n%y==0:ds={y};break
  else:
   ds={int(y) for y in factorint(n,limit=10000 if x<10**10 else 1100,use_pm1=False,use_rho=x<10**14) if y<2**64 and isprime(y)}-H
  edge[x]=sorted(ds)
  for y in ds:RV[y].add(x)
  dead=ds&b
  if dead:flood(dead)
  else:more.update(ds)
 tier=sorted(more-b-H); print(depth,ncheck,'next',len(tier),'seed survivors',sum(x not in b|H for x in pr),flush=True)
 if not tier:break
# Preserve only new edges that are needed to justify banned initial seeds. Greedy distance BFS selects one shortest path.
parent={f:None for f in F};queue=deque(F)
while queue:
 y=queue.popleft()
 for x in sorted(RV[y]):
  if x not in parent and x not in H:parent[x]=y;queue.append(x)
keep={}
for x in pr:
 while x in parent and parent[x] and x not in keep:
  keep[x]=parent[x];x=parent[x]
new={x:y for x,y in keep.items() if y not in old.get(x,())};nodes=set(new)|set(new.values()); prior=set(map(int,json.loads((P.parent/'PrimeProof.json').read_text())))|set(map(int,json.loads((P/'MorePrimes.json').read_text())))|set(pr);C={}
while nodes:
 x=nodes.pop()
 if x<=T or x in prior or x in C:continue
 ds=sorted(map(int,factorint(x-1)));C[x]=[int(primitive_root(x)),ds];nodes.update(ds)
(P/'Atlas29.json').write_text(json.dumps({'T':T,'edges':new,'primes':C},separators=(',',':'))+'\n');print('saved',len(new),len(C))
