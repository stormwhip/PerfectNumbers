"""Certificate tree for selected unresolved outer s856 cell-four cofactor scopes. Discovery emits candidate cuts; replay reconstructs both children/forced closure."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from RobustEnd import *
AUX=[47,53,71,67,89,79,61,59,43,73,83,97,101,103,107,109,113,127,131,137,139,149,151,157,163,167,173,179,181,191,193,197,199]
cand=lambda i:i

def prove(G,P,F,js,lev=0):
 # For every scope allowed along the path, same present/absent assumptions hold; independent max with prior bound allowed.
 c=Model(4,8000,'bank',200,require=P,extra=F)
 vs={j:c.solve(scope=G[j])[0] for j in js};bad=[j for j in js if vs[j]<=2400]
 print('leaf',P,F,len(bad),min(vs.values(),default=9999),flush=True);Model.nodeopts.cache_clear()
 if not bad:return None
 if lev>=14:return {'open':bad}
 p=AUX[lev]
 return [p,prove(G,P+[p],F,bad,lev+1),prove(G,P,F+[p],bad,lev+1)]
if __name__=='__main__':
 G=json.loads((HERE/'Outer4.json').read_bytes());g0=Model(4,8000,'bank',200);print('complement',g0.solve(free=prod(G))[0],flush=True);tree=prove(G,[],[],list(range(len(G))));(HERE/'Branch4.json').write_text(json.dumps(tree,separators=(',',':')))
