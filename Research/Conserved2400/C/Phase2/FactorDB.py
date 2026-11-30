"""Optional read-only FactorDB discovery. Archive raw hints; never an assertion of primality. No factor-report endpoint."""
from pathlib import Path
import sys,json,time,requests
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *

def main():
 target=HERE/'PublicHints.json';db=json.loads(target.read_bytes()) if target.exists() else {};ses=requests.Session();rows=state_rows();todo=sorted({(z,d,v) for n,(rr,T) in rows.items() for z,f in rr for d,v in blocks(z,f)},key=lambda x:len(str(x[-1])))
 for z,d,v in todo:
  k=f'{z}:{d}'
  if k in db:continue
  try:
   resp=ses.get('https://factordb.com/api',params={'query':str(v)},timeout=25);resp.raise_for_status();r=resp.json();factors=[[int(a),int(h)] for a,h in r['factors']];assert all(a>1 and h>0 for a,h in factors) and prod(a**h for a,h in factors)==v;db[k]={'status':r['status'],'id':r['id'],'factors':factors};target.write_text(json.dumps(db));print(k,str(r['status']),[len(str(a)) for a,h in factors],flush=True)
  except (requests.RequestException,ValueError,KeyError,AssertionError) as e:print(k,type(e).__name__,flush=True)
  time.sleep(.5)
if __name__=='__main__':main()
