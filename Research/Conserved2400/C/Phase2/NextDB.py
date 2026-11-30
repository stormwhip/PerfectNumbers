"""Bounded high-impact V3 divisor hints; only the raw source IDs/conditional factors are archived. Offline checker ignores discovery claims."""
from pathlib import Path
import sys,json,time,requests
sys.path.insert(0,str(Path(__file__).resolve().parent));from EmitGraph import *

def choose():
 dom=json.loads((HERE/'Delta1.json').read_bytes())['left'];vs,es,ck=emitgraph();freq=defaultdict(int)
 for n in dom:
  rr,T=state_rows()[n];st=C.State(rr);roots={z for z in vs if st.D%z==0};
  for z in roots:freq[z]+=1
 rel=defaultdict(int);old=json.loads((HERE/'EmitHints.json').read_bytes());
 for k,re in old.items():
  z,d=map(int,k.split(':'))
  if z not in freq:continue
  for a,h in re['factors']:
   if a in vs and a not in (p,s,t,19):rel[a]+=freq[z]*(3 if d==3 else 2 if d==5 else 1)
 cand=[]
 for z in sorted(rel,key=lambda z:-rel[z]):
  for d in (3,5,7):
   if z.bit_length()*(d-1)>2200 or f'{z}:{d}' in old:continue
   cand.append((rel[z]*({3:3,5:2,7:1}[d]),z,d))
 for z in freq:
  for d in (9,11,13,15):
   if z.bit_length()*(d-1)<=2200:cand.append((freq[z]*2,z,d))
 return [(z,d) for w,z,d in sorted(cand,reverse=True)[:750]]
if __name__=='__main__':
 t=HERE/'NextHints.json';db=json.loads(t.read_bytes()) if t.exists() else {};ses=requests.Session();todo=choose();print('queries',len(todo),flush=True)
 for z,d in todo:
  k=f'{z}:{d}'
  if k in db:continue
  v=dict(blocks(z,d-1))[d]
  try:
   r=ses.get('https://factordb.com/api',params={'query':str(v)},timeout=15);r.raise_for_status();a=r.json();fs=[[int(q),int(h)] for q,h in a['factors']];assert all(q>1 and h>0 for q,h in fs) and prod(q**h for q,h in fs)==v;db[k]={'id':a['id'],'status':a['status'],'factors':fs};t.write_text(json.dumps(db));print('hints',len(db),flush=True) if len(db)%100==0 else None
  except (requests.RequestException,ValueError,KeyError,AssertionError) as err:print(k,type(err).__name__,flush=True)
  time.sleep(.3)
