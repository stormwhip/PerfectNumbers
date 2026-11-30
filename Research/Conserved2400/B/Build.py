"""Discovery only (SciPy/SymPy): three graph levels with progressively priced sinks.
Use an unused cutoff L for an exploratory run. Earlier tuning packets are not overwritten.
"""
from pathlib import Path
import math, sys, gzip,json,time
from collections import defaultdict
from sympy import factorint,primerange,isprime
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import maximum_flow
HERE=Path(__file__).resolve().parent
L=int(sys.argv[1]) if len(sys.argv)>1 else 5000003
outfile=HERE/f'Network{L}.json.gz'
if outfile.exists(): raise SystemExit('Discovery will not overwrite a frozen packet; use a fresh scratch cutoff.')
K=L*L; scale=32; D=7*11*13*19*31; A=(3**857-1)//2
phi=lambda p:p*p+p+1
def banned(t,f):return math.gcd((t**(f+1)-1)//(t-1),D)!=1
def minexp(t):
 for f in range(4,14,2):
  if (f+1)%3 and not banned(t,f):return f
 return 14
P=[p for p in primerange(7,L+1) if p%3==1 and D%p and not banned(p,2)]
S=set(P); children={}; edges=[];seen=set(); tick=time.monotonic()
for dep in range(3):
 nexts=set()
 for p in S:
  if p in seen:continue
  seen.add(p)
  fac=factorint(phi(p)//3,limit=(100000 if p>10**9 else None))
  for t in fac:
   t=int(t)
   if t>=2**63 or not isprime(t) or A%t==0 or D%t==0:continue
   edges.append((p,t));
   if L<t<max(10*L,10**12 if p<500000 else 0) and not banned(t,2):nexts.add(t)
 S=nexts;print('level',dep,len(edges),len(S),time.monotonic()-tick,flush=True)
V=set(p for p,t in edges)|set(t for p,t in edges)|set(P); idx={p:2*i+2 for i,p in enumerate(sorted(V))}; arcs={}; T=1
def arc(a,b,c):
 if c>0:arcs[a,b]=c
for p in V:
 i=idx[p];ne=minexp(p); outcap=(p**(ne*32)).bit_length()-1
 arc(i,i+1,outcap)
 if banned(p,2):arc(0,i,outcap)
 else:
  if p*p>=K:arc(0,i,(p**64//K**32).bit_length()-1)
  else:arc(i,T,((K**32-1)//p**64).bit_length())
for p,t in edges:arc(idx[t]+1,idx[p],9000)
rr,cc=zip(*arcs);G=coo_matrix((list(arcs.values()),(rr,cc)),shape=(2+2*len(V),)*2,dtype='int32').tocsr();print('graph',len(V),len(arcs),flush=True)
# Priority for cheap source deficits: retain occupied sink arcs between stages.
from scipy.sparse import csr_matrix
net=csr_matrix(G.shape,dtype='int32');sink=[(idx[p],arcs[idx[p],T]) for p in P if (idx[p],T) in arcs];old=0
for gap in list(range(800,0,-32))+[0]:
 sidx,vals=zip(*[(i,min(gap,v)) for i,v in sink]); adjust=coo_matrix((vals,(sidx,[T]*len(vals))),shape=G.shape,dtype='int32').tocsr();remain=(G-net-adjust).tocsr();remain.eliminate_zeros();res=maximum_flow(remain,0,T);net+=res.flow;old+=res.flow_value
flows=net.todok();rows=[(p,t,int(w)) for p,t in edges if (w:=flows.get((idx[t]+1,idx[p]),0))>0];print('flow',old,'edges',len(rows),flush=True)
with gzip.open(HERE/f'Network{L}.json.gz','wt') as f:json.dump(sorted(rows),f,separators=(',',':'))
