"""Replay accepted local grafts with Compose's frozen exact-integer forest, not its discovery code. Each selected case has its own reachable donor re-rooting and single-parent edge map."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));from Boost2 import *
from collections import defaultdict
@cache
def context():
 b=json.loads((H/'ThirdPrimes.json').read_bytes());u,_,chk=universe();ps=set(P)|extra()|set(b['primes']);small=primefile('ThirdPrimes.json');return u|small,chk,small

def start(pk,r):
 tree=next(x['tree'] for x in A.old['records'] if x['f']==52);adj=defaultdict(list)
 for q,p in tree['owners']:adj[p].append(q)
 seen=set(r);queue=list(r);ed={}
 for p in queue:
  for q in adj[p]:
   if q not in seen and q not in dict(pk) and q!=19:seen.add(q);queue.append(q);ed[q]=p
 return ed

@cache
def historical_prime(p):return context()[1](p)

def check(key,rec,ec,known,extra=None):
 pk=prefix(key);s0=A.C.State(pk);u,chk,small=context();r=rec['roots'];assert list(sorted(set(r)))==r and all(p not in s0.rows and s0.D%p==0 for p in r);known=set(known);ck=lambda p:p in known or p in small or historical_prime(p);assert all(ck(p) for p in r)
 rr={p:val(s0.D,p) for p in r};plain=prod(aff(p,k) for p,k in pk)*prod(aff(p,v+v%2) for p,v in rr.items());lo=min([plain]+[plain/aff(p,v+v%2)*aff(p,v+(1-v)%4) for p,v in rr.items() if not s0.fixed_euler and p%4==1]);bad=rec['bad'];assert bad[0]==19 and all(p not in rr and p not in s0.rows and ck(p) and lo*aff(p,1)>2 for p in bad[1:]);s=A.C.State(pk,absent=bad[1:]);adj=start(pk,r);adj.update(dict(rec['change']));ed=[(q,p) for q,p in adj.items() if q not in s.bad and p not in s.bad];kids=defaultdict(list)
 for q,p in ed:kids[p].append(q)
 queue=r.copy();seen=set(r);ed=[]
 for p in queue:
  for q in kids[p]:
   assert q not in seen;seen.add(q);queue.append(q);ed.append((q,p))
 A.C.validate_forest(s,r,ed,rec['head'],ck);a=A.C.Forest(s,r,ed,rec['head']).lower()[0];assert a>B,(key,len(str(a))-1);return len(str(a))-1
if __name__=='__main__':
 assert __debug__;b=json.loads((H/'Boost2.json').read_bytes());seen=set(b['batch']['excluded'])
 for name in b['locals']:
  pack=json.loads((H/name).read_bytes());ec=A.Recheck(pack['ecpp'],{});known=pack['primes'];assert all(ec.prime(p) for p in known) and not seen.intersection(pack['rows']);seen.update(pack['rows'])
  for key,rec in pack['rows'].items():print(key,check(key,rec,ec,known),flush=True)
