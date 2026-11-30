"""Verify a full partition of actual prime presence, with separately rooted/disjoint forests per support state."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).parent));from Selected import *
@cache
def oldtree():
 adj=defaultdict(list)
 for q,p in next(x['tree'] for x in A.old['records'] if x['f']==52)['owners']:adj[p].append(q)
 return adj

def graph(pk,r,bad,changes):
 seen=set(r);queue=list(r);ed={};fixed=dict(pk);adj=oldtree()
 for p in queue:
  for q in adj[p]:
   if q not in seen and q not in fixed and q not in bad:seen.add(q);ed[q]=p;queue.append(q)
 ed.update(dict(changes));kids=defaultdict(list)
 for q,p in ed.items():kids[p].append(q)
 qu=list(r);se=set(r);out=[]
 for p in qu:
  for q in kids[p]:
   assert q not in se;se.add(q);qu.append(q);out.append((q,p))
 return out

def lower(pk,roots,extra=()):
 s=A.C.State(pk);r=set(roots)|set(extra);rr={p:max(1,val(s.D,p)) for p in r};plain=prod(aff(p,e) for p,e in pk)*prod(aff(p,v+v%2) for p,v in rr.items());return min([plain]+[plain/aff(p,v+v%2)*aff(p,v+(1-v)%4) for p,v in rr.items() if not s.fixed_euler and p%4==1])

def one(pk,declared,case,positive,neg,ck):
 s0=A.C.State(pk);fixed=s0.rows;assert all(ck(p) and p not in fixed and s0.D%p==0 for p in declared);lo=lower(pk,declared,positive)
 if case.get('abundant'):assert lo>2;return 2401
 roots=case['roots'];assert set(roots)==set(declared)|set(positive);bad=set(case['bad']);assert {19}|set(neg)<=bad and all(ck(p) and p not in roots and p not in fixed and lo*aff(p,1)>2 for p in bad-{19}-set(neg));s=A.C.State(pk,present=positive,absent=sorted(bad-{19}));assert not s.conflict
 ed=graph(pk,roots,bad,case['change']);hd=case['head'];A.C.validate_forest(s,roots,ed,hd,ck);a=A.C.Forest(s,roots,ed,hd).lower()[0];assert a>B;return len(str(a))-1

def check_split(key,rec,ck):
 pk=prefix(key);pool=rec['pool'];assert len(pool)==len(set(pool)) and all(ck(p) and p not in dict(pk) and p!=19 for p in pool);assert set(rec['cases'])=={str(i) for i in range(1<<len(pool))};ans=[]
 for ms,case in rec['cases'].items():
  i=int(ms);pos={p for j,p in enumerate(pool) if i>>j&1};ans.append(one(pk,rec['forced'],case,pos,set(pool)-pos,ck))
 return min(ans)

def replay(name,keys=None):
 pack=json.loads((H/name).read_bytes());ec=A.Recheck(pack['ecpp'],{});ps=set(pack['primes']);assert all(ec.prime(p) for p in ps);small=context()[2];ck=lambda p:p in ps or p in small or historical_prime(p)
 for key,rec in pack['rows'].items():
  if keys is None or key in keys:print('SPLIT PASS',key,check_split(key,rec,ck),flush=True)
if __name__=='__main__':
 assert __debug__;ix=json.loads((H/'Boost2.json').read_bytes())
 for name in ix['splits']:replay(name)
