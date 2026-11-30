"""Six first fibers; transfer a bounded donor tree into each directly live exact child.
Requires only the leading (lowest) 32 eligible children of each source down to depth 2.
All other donor edges are intentionally discarded, not treated as proof of absence.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Leaf import prime,T,ROOT,FACT,sig
from Scan import C,B,child_domain,tr,old,Recheck,cache,exact_absence_bound
from collections import defaultdict
from math import prod
kids=defaultdict(list)
for q,z in tr['owners']:kids[z].append(q)
vertices=set(kids)|{q for q,z in tr['owners']}|set(tr['roots'])
for z in kids:kids[z].sort(reverse=True)

def build(s,f):
 free=(vertices|set(FACT[f])|set(ROOT))-set(s.rows)-set(s.bad)
 roots=sorted(z for z in free if s.D%z==0);used=set(roots);edges=[];fr=roots
 for depth in range(2):
  nx=[]
  for z in fr:
   for q in [c for c in kids.get(z,()) if c in free and c not in used][:32]:
    edges.append((q,z));used.add(q);nx.append(q)
  fr=nx
 return roots,edges

def run(f,second=None,q_override=None):
 q=q_override or max(FACT[f]+ROOT[:-1]);assert prime(q);P=[(7,34),(T,f)]; assert prod(ROOT)==sig(7,34) and all(prime(p) for p in set(ROOT+FACT[f]+[7]))
 opts,tail=child_domain(P,(19,),q);pr=cache(Recheck(old['ecpp'],old['pocklington']).prime)
 def test(p):return prime(p) if p in FACT[f] or p in ROOT else pr(p)
 closed=[]
 for k,pk in opts.items():
  if second is not None and int(k)!=second:continue
  s=C.State(pk);assert not s.conflict and s.bad==(19,);r,e=build(s,f);h=16
  C.validate_forest(s,r,e,h,test); a=C.Forest(s,r,e,h).lower()[0];b=exact_absence_bound(pk,r,e,h,(19,),B)
  if min(a,b)>B:closed.append(int(k));print('LEAF',f,k,len(r),len(e),len(str(a))-1,len(str(b))-1,flush=True)
 print('ROW',f, 'q',q,'tail',tail,'direct',len(opts),'closed',closed,'remainder',sorted(set(map(int,opts))-set(closed)),flush=True)
if __name__=='__main__':
 assert __debug__
 for f in list(map(int,sys.argv[1:])) or FACT:run(f)
