"""Additional read-only factor hints for Phi3,5,7 of activated candidate roots. Handles failures conservatively."""
from pathlib import Path
import sys,json,time,requests
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *
from ECGraph import ecgraph

def run():
 target=HERE/'EmitHints.json';db=json.loads(target.read_bytes()) if target.exists() else {};ses=requests.Session();vs,_,ck=ecgraph(True);freq=defaultdict(int)
 for n in json.loads((H/'Result.json').read_bytes())['left']:
  rows,T=state_rows()[n];st=C.State(rows)
  for z in vs:
   if st.D%z==0:freq[z]+=1
 todo=sorted(((z,d) for z in freq for d in [3,5,7] if z.bit_length()*(d-1)<5000),key=lambda x:(-freq[x[0]],x[1],x[0]));print('root-target',len(freq),len(todo),flush=True)
 for z,d in todo:
  k=f'{z}:{d}'
  if k in db:continue
  v=dict(blocks(z,d-1))[d]
  try:
   resp=ses.get('https://factordb.com/api',params={'query':str(v)},timeout=18);resp.raise_for_status();r=resp.json();factors=[[int(a),int(h)] for a,h in r['factors']];assert all(a>1 and h>0 for a,h in factors) and prod(a**h for a,h in factors)==v;db[k]={'status':r['status'],'id':r['id'],'factors':factors};target.write_text(json.dumps(db));print(len(db),k,[len(str(a)) for a,h in factors],flush=True) if len(db)%25==0 else None
  except (requests.RequestException,ValueError,KeyError,AssertionError) as e:print(k,type(e).__name__,flush=True)
  time.sleep(.3)
if __name__=='__main__':run()
