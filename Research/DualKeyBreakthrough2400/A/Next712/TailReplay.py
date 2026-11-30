"""Re-root genuine 7:12 historical donors at current exact rows; no historical numerical price is imported."""
from pathlib import Path
import sys,json,gzip
NB=Path(__file__).resolve().parent;sys.path[:0]=[str(NB),str(NB.parent)];from Check import *
from collections import defaultdict
from functools import cache
@cache
def edges(name):
 assert name in ('Tail7-2.json.gz','Tail7-6.json.gz','Tail7-10.json.gz','Seven-12-2-88.json.gz','Seven-12-2-106.json.gz');d=json.loads(gzip.decompress((H.parents[1]/'UnifiedEvening2400/B'/name).read_bytes()));return d['edges']

def graph_tail(pk,r,bad,rec):
 adj=defaultdict(list)
 for q,p in edges(rec['donor']):adj[p].append(q)
 seen=set(r);qu=list(r);ed={}
 for p in qu:
  for q in adj[p]:
   if q not in seen and q not in dict(pk) and q not in bad:seen.add(q);qu.append(q);ed[q]=p
 ed.update(dict(rec['change']));adj=defaultdict(list)
 for q,p in ed.items():adj[p].append(q)
 qu=list(r);se=set(r);out=[]
 for p in qu:
  for q in adj[p]:
   assert q not in se;se.add(q);qu.append(q);out.append((q,p))
 return out

def checktail(name,key):
 d,ck=packet(name);pk=states()[key];rec=d['rows'][key];verify_case(pk,key,rec,ck);print('TAIL PASS',key,flush=True)

def verify_case(pk,key,rec,ck):
 pp=rec['pool'];forced=rec['forced'];s=A.C.State(pk);assert all(ck(p) and p not in s.rows and s.D%p==0 for p in forced);assert len(pp)==len(set(pp)) and all(ck(p) and p!=19 and p not in forced and p not in s.rows for p in pp);U={str(i) for i in range(1<<len(pp)) if key!='42,2,0' or all(p!=3 or not(i>>j&1) for j,p in enumerate(pp))};assert set(rec['cases'])==U
 for ms,c in rec['cases'].items():
  pos={p for j,p in enumerate(pp) if int(ms)>>j&1};neg=set(pp)-pos;lo=lower(pk,forced,pos)
  if c.get('abundant'):assert lo>2;continue
  roots=c['roots'];assert set(roots)==set(forced)|pos;bad=set(c['bad']);assert {19}|neg<=bad;assert all(p not in roots and p not in s.rows and ck(p) and lo*aff(p,1)>2 for p in bad-{19}-neg);st=A.C.State(pk,present=pos,absent=sorted(bad-{19}));assert not st.conflict;ed=graph_tail(pk,roots,bad,c);hd=c['head'];A.C.validate_forest(st,roots,ed,hd,ck);assert A.C.Forest(st,roots,ed,hd).lower()[0]>B

def verify_fiber(name,key,j):
 d,ck=packet(name);pk=states()[key];v=d['rows'][key];z=v['pivot'];assert ck(z);bad=(19,3) if key=='42,2,0' else (19,);opts,t=A.child_domain(pk,bad,z);assert t==v['tail'] and set(opts)==set(map(str,v['direct'])) and set(v['closed'])<=set(opts);verify_case(opts[str(j)],key,v['closed'][str(j)],ck);print('TRANSFER',key,j,flush=True)
if __name__=='__main__':
 assert __debug__;from multiprocessing import Pool
 name=sys.argv[1];d,_=packet(name);jobs=int(sys.argv[2]) if len(sys.argv)>2 else 1
 with Pool(jobs) as p:
  if name.startswith('Transfer'):p.starmap(verify_fiber,[(name,k,j) for k,r in d['rows'].items() for j in r['closed']])
  else:p.starmap(checktail,[(name,k) for k in d['rows']])
