"""Exhaust all inexpensive exponents on several actual roots, grouping the remaining possible choices under a monotone high-power tail. Recursively branch only on actual minimal-cost ordinary components."""
from pathlib import Path
import sys,json
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parent));from Indiv import *

def trimmed(n,mode,extra=(),head=24):
 # Use plain strongest default, plus small present support masks when necessary. This is for actual branch signatures only.
 return supported(n,[],[],mode=mode,refine=True,plain=True,extra=extra,head=head)

def choose(n,mode,extra):
 rows,T=state_rows()[n];st=C.State(rows+list(extra));vs,edges,ck=graphmode(mode);roots,ee=graph(st,vs,edges,T);children=defaultdict(list)
 for a,b in ee:children[b].append(a)
 # Heuristic non-proof: prefer roots where the cheapest row emits several NEW large real factors across multiple f and yields few raw exponent choices. Compute using strict true graph but no sufficiency depends on the score.
 def sc(z):
  ys=[sig(z,2*k) for k in range(1,8)];return (z.bit_length(),sum(a.bit_length() for a in children[z] if any(y%a==0 for y in ys)))
 return max(roots,key=sc)

def sparse(n,mode,depth=2,limit=120,extra=(),cnt=None):
 if cnt is None:cnt=[0]
 if cnt[0]>=limit:return None
 z=choose(n,mode,extra);tr=sample(n,z,mode,extra);cnt[0]+=1;op=[int(f) for f,r in tr['leaf'].items() if r[0]=='open']
 if op and depth>1:
  for f in op:
   kid=sparse(n,mode,depth-1,limit,(*extra,(z,f)),cnt)
   if kid is None:break
   tr['child'][str(f)]=kid
 return tr
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);mode=sys.argv[1];depth=int(sys.argv[2]);limit=int(sys.argv[3]);ns=sys.argv[4:];db={};fn=HERE/f'Indiv_{mode}_{depth}_{ns[0].replace(",","x")}.json'
 for n in ns:
  tree=sparse(n,mode,depth,limit);op=open_count(tree);db[n]={'win':not op,'floor':2400 if not op else 0,'tree':tree,'mode':mode};fn.write_text(json.dumps(db));print(n,op,flush=True)
