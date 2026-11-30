"""Discover missing factors exactly on minimizing forests of surviving cells, not merely top-frequency BFS edges. Numeric output only selects query labels."""
from pathlib import Path
import sys,json
from collections import Counter
from math import prod,gcd
sys.path.insert(0,str(Path(__file__).resolve().parent));from EmitGraph import *
from EulerResidue import minq

def trace(n,level=True,plain=False,head=24):
 st=C.State(state_rows()[n][0]);T=state_rows()[n][1];vs,edges,ck=emitgraph(level);rs,ed=graph(st,vs,edges,T);kids=defaultdict(list);pool=prod(st.rows)*prod(set(rs)|{a for a,b in ed});
 for a,b in ed:kids[b].append(a)
 h0={z:V(st.D,z) for z in rs};c=486-V(st.S,p);d=st.rows[t]-V(st.S,t);Q=B**8 if plain else 2*T-1;fs={}
 @cache
 def node(z,h):
  f=h+h%2;best=B+1;choice=[]
  for _ in range(head):
   if z**f>=best:break
   y=sig(z,f);a,b,ok=vm(z,f)
   if ok and a<=c and b<=d:
    sub=[(x,V(y,x)) for x in kids[z] if y%x==0];bb=[(i,v,strip_block(v,pool)) for i,v in blocks(z,f)];score=z**f*prod(Y for i,v,Y in bb if Y<Q)*prod(node(x,g) for x,g in sub)
    if score<best:best=score;choice=[z,f,[(i,len(str(Y))) for i,v,Y in bb if Y>1],sub]
   f+=2
  if z**f<best:choice=[];best=z**f
  fs[z,h]=choice;return best
 def walk(z,h):
  row=fs[z,h]
  if not row:return
  zz,f,blocks_,sub=row
  for i,dig in blocks_:yield zz,i,dig
  for a,k in sub:yield from walk(a,k)
 for z in rs:node(z,h0[z])
 return [v for z in rs for v in walk(z,h0[z])]

def query_list():
 old={k for f in ('NextHints.json','EmitHints.json','PublicHints.json') for k in json.loads((HERE/f).read_bytes())};cells=[n for n,row in json.loads((HERE/'EmitPlusGrid.json').read_bytes()).items() if row[0]=='open'];rank=Counter()
 for n in cells:
  for z,j,dig in trace(n):
   if f'{z}:{j}' not in old and dig>=3 and z.bit_length()*j<=4500:rank[z,j]+=min(dig,250)
 return sorted(rank,key=lambda k:(-rank[k],k))
if __name__=='__main__':
 import requests,time
 archive=HERE/'TraceDB.json';db=json.loads(archive.read_bytes()) if archive.exists() else {};ses=requests.Session();ql=query_list();print('trace queries',len(ql),flush=True)
 for z,d in ql[:600]:
  k=f'{z}:{d}'
  if k in db:continue
  v=dict(blocks(z,d-1))[d]
  try:
   r=ses.get('https://factordb.com/api',params={'query':str(v)},timeout=15);r.raise_for_status();a=r.json();fs=[[int(q),int(h)] for q,h in a['factors']];assert all(q>1 and h>0 for q,h in fs) and prod(q**h for q,h in fs)==v;db[k]={'id':a['id'],'status':a['status'],'factors':fs};archive.write_text(json.dumps(db));print('hints',len(db),flush=True) if len(db)%25==0 else None
  except (requests.RequestException,ValueError,KeyError,AssertionError) as err:print(k,type(err).__name__,flush=True)
  time.sleep(.3)
