"""For the 273-digit blocker cell, collect all odd cyclotomic indices up to a modest threshold of the three *certain* ordinary roots and selected truly forced children. Expand exact source row enumeration, not the raw tree alone."""
import sys,json,requests,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from EmitGraph import *
if __name__=='__main__':
 old={k for f in [*HERE.glob('LoopDB*.json'),*(HERE/n for n in ('PublicHints.json','EmitHints.json','NextHints.json','TraceDB.json','MaskHints.json','M230Hints.json'))] for k in json.loads(f.read_bytes())};base=[367,5779,57649,3,5,11,13,409,3889,15643,3463,67,151,65551,11278213,102913,73459,503520251634863227];todo=[(z,d) for d in range(3,70,2) for z in base if f'{z}:{d}' not in old and z.bit_length()*d<4100];ar=HERE/'BranchHints.json';db=json.loads(ar.read_bytes()) if ar.exists() else {};print('planned',len(todo),flush=True);ses=requests.Session()
 for z,d in todo:
  k=f'{z}:{d}'
  if k in db:continue
  v=dict(blocks(z,d-1))[d]
  try:
   r=ses.get('https://factordb.com/api',params={'query':str(v)},timeout=12);r.raise_for_status();a=r.json();fs=[[int(q),int(h)] for q,h in a['factors']];assert all(q>1 and h>0 for q,h in fs) and prod(q**h for q,h in fs)==v;db[k]={'id':a['id'],'factors':fs};ar.write_text(json.dumps(db));print('hints',len(db),flush=True) if len(db)%50==0 else None
  except (ValueError,KeyError,requests.RequestException,AssertionError):pass
  time.sleep(.25)
