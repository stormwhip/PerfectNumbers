"""Conditional forest ownership optimized by expected marginal benefit. Only parent selection is heuristic; validation and bounds use exact integers."""
from pathlib import Path
import sys,json
from math import log
sys.path.insert(0,str(Path(__file__).resolve().parent));from EmitGraph import *

def assign(roots,edges,ban,mode='profit'):
 # Owner must have an actual candidate path from some compelled root; earlier levels break cycles. Prefer high-order unconditional-like child activation across several cheap permissible f.
 seen=set(roots);dist={z:0 for z in roots};q=list(roots);parents=defaultdict(list);owned=[];adj=defaultdict(list)
 for a,b in edges:
  if a not in ban and b not in ban:adj[b].append(a)
 for b in q:
  for a in adj[b]:
   if a not in seen:seen.add(a);dist[a]=dist[b]+1;q.append(a)
   if dist[a]==dist[b]+1:parents[a].append(b)
 @cache
 def active(z,a):
  # No strong assumptions here: this value is used solely to select a valid hint owner.
  fopt=[f for f in (2,4,6,8,10,12,14) if cheap_ok(z,f,tuple(sorted(ban)))];return sum((32//(i+1)) for i,f in enumerate(fopt) if sig(z,f)%a==0)
 @cache
 def weight(z):
  if z in roots:return 1000000
  return max((weight(b)*active(b,z)//32 for b in parents[z]),default=1)
 for a in q:
  if a not in roots:
   b=max(parents[a],key=lambda z:(weight(z)*active(z,a),z));owned.append((a,b))
 return owned
@cache
def cheap_ok(z,f,ban):return all(sig(z,f)%a for a in ban if a in (3,5,11,13,19,s))
