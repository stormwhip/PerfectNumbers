"""Targeted full-output weak paths for each real support in the last cell (2,30), with conditional assignments from surviving top-tree branches."""
from pathlib import Path
import sys,json,requests,time
sys.path.insert(0,str(Path(__file__).resolve().parent));from WeakMask import trace,Counter,blocks,prod,HERE
if __name__=='__main__':
 archive=HERE/'M230Hints.json';db=json.loads(archive.read_bytes()) if archive.exists() else {};old=set(k for f in [*HERE.glob('LoopDB*.json'),*(HERE/n for n in ('PublicHints.json','EmitHints.json','NextHints.json','TraceDB.json','MaskHints.json'))] for k in json.loads(f.read_bytes()));cnt=Counter();ss=[(),*(( (57649,f),) for f in range(2,32,2)),*(( (3,f),) for f in (2,4,6,8,10,12,14,16,18,24,30,36))];
 for a in (0,1,2,4,5,6,8,9,10,12,14):
  for path in ss:
   if path and path[0][0]==3 and not a&1:continue
   for z,d,h in trace('2,30',18,a,path):
    if f'{z}:{d}' not in old and 5<h<4000:cnt[z,d]+=h
 ses=requests.Session();print('extra targeted labels',len(cnt),flush=True)
 for z,d in sorted(cnt,key=lambda k:(-cnt[k],k))[:450]:
  k=f'{z}:{d}'
  if k in db:continue
  v=dict(blocks(z,d-1))[d]
  try:
   r=ses.get('https://factordb.com/api',params={'query':str(v)},timeout=12);r.raise_for_status();a=r.json();fs=[[int(q),int(h)] for q,h in a['factors']];assert all(q>1 and h>0 for q,h in fs) and prod(q**h for q,h in fs)==v;db[k]={'id':a['id'],'factors':fs};archive.write_text(json.dumps(db));print('hints',len(db),flush=True) if len(db)%50==0 else None
  except (ValueError,KeyError,requests.RequestException,AssertionError):pass
  time.sleep(.25)
