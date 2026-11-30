"""Check concrete local forests. The sole acceptance kernel is the frozen Compose integer recurrence."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).parent));from Boost import *
from collections import defaultdict,deque
DIR=H/'Second';HIST=H.parents[1]/'Conserved2400/C/Phase2';base=json.loads((H/'Rows.json').read_bytes());old=json.loads((H/'BoostRows.json').read_bytes())
def prefix(key):
 f,k,j=map(int,key.split(','));tag=f'{f},{k}';assert j in old[tag]['remain'];return [(7,34),(T,f),(A.Q[f],k),(int(base[tag]['pivot']),j)]
@cache
def universe():
 tree=next(x['tree'] for x in A.old['records'] if x['f']==52);edges=list(map(tuple,tree['owners']));ec={};certs=A.old['ecpp'].copy();histdir=H.parents[1]/'Conserved2400/E'
 for pth in sorted(histdir.glob('Growth*.json'))+sorted((histdir/'Aug').glob('*.json')):
  b=json.loads(pth.read_bytes());edges+=list(map(tuple,b.get('extra',[])));ec.update(b.get('ecpp',{}))
 for pth in list(sorted(HIST.glob('LoopEC*.json')))+[HIST/(n+'.json') for n in ['V3','EmitCerts','BraceEC','M230EC','MaskEC','TraceEC']]:
  b=json.loads(pth.read_bytes());edges+=list(map(tuple,b['edges']));ec.update(b['ec'])
 ps=set(P)|extra();ec.update(json.loads((H/'Primes.json').read_bytes())['ecpp']);ec.update(json.loads((H/'More.json').read_bytes())['ecpp']);ec.update(json.loads((H/'Branch.json').read_bytes())['ecpp']);ec.update(json.loads((histdir/'NextChains.json').read_bytes()));adj=defaultdict(list)
 for q,p in edges:
  adj[p].append(q)
 for p,qs in adj.items():adj[p]=list(dict.fromkeys(qs))
 ck=A.cache(A.Recheck(certs|ec,A.old['pocklington']).prime);ps|={q for q,p in edges}|{p for q,p in edges};return ps,adj,ck
@cache
def confirmed(pk,ps):return frozenset(p for p in ps if p not in dict(pk) and prod(S(q,e) for q,e in pk)%p==0)
def setup(pk,xs,extraPr=(),extraEdges=(),mode=0,prec=100,support=(3,5,11,13)):
 ps,adj,ck=universe();s=A.C.State(pk);r={p for p in ps|set(extraPr) if p not in s.rows and s.D%p==0};pool=[p for p in support if p not in r|s.rows.keys()];pos={p for p in pool if p in xs};neg=set(pool)-pos if mode else set();r|=pos;rr={p:max(1,val(s.D,p)) for p in r};plain=prod(aff(p,e) for p,e in pk)*prod(aff(p,v+v%2) for p,v in rr.items());lo=min([plain]+[plain/aff(p,v+v%2)*aff(p,v+(1-v)%4) for p,v in rr.items() if not s.fixed_euler and p%4==1]);
 if lo>2:return None
 neg|={p for p in (3,5,11,13,17,23,29,31,37,41,43,47) if p not in set(rr)|s.rows.keys() and lo*aff(p,1)>2};s=A.C.State(pk,present=pos,absent=sorted(neg));assert not s.conflict;bad=s.rows.keys()|set(s.bad);seen=set(r);queue=deque(sorted(r,reverse=True));ed=[];ax=defaultdict(list)
 for q,p in extraEdges:ax[p].append(q)
 while queue:
  p=queue.popleft()
  for q in ax[p]+adj[p]:
   if q not in seen and q not in bad:seen.add(q);queue.append(q);ed.append((q,p))
 return s,sorted(r),ed,prec

def check_record(key,rec):
 pk=prefix(key);ec=A.Recheck(rec.get('ecpp',{}),{});ps=rec.get('primes',[]);assert all(ec.prime(p) for p in ps);ps0,_,ck=universe();c=lambda q:q in ps or ck(q);ee=rec.get('edges',[]);mode=rec['split'];pool=(3,5,11,13) if mode else ();mins=[]
 for mask in range(1<<len(pool)):
  xs={p for i,p in enumerate(pool) if mask>>i&1};spec=setup(pk,xs,ps,ee,mode,rec['head']);
  if spec is None:continue
  s,r,e,h=spec;A.C.validate_forest(s,r,e,h,c);a=A.C.Forest(s,r,e,h).lower()[0];assert a>B,(key,mask,len(str(a))-1);mins.append(len(str(a))-1)
 return min(mins,default=2401)
if __name__=='__main__':
 assert __debug__;index=json.loads((H/'Boost2.json').read_bytes());
 for key,path in index['local'].items():print('PASS',key,check_record(key,json.loads((H/path).read_bytes())),flush=True)
