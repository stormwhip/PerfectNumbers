"""Compute exact surviving first/secondary table at the E release, following Whole24, Whole46, Shortlist and CertifiedRest plus AugCheck."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));from Shortlist import D,Q,T,prime,known,child_domain

def replay():
 a=json.loads((D/'Axis.json').read_bytes());b=json.loads((D/'Additional.json').read_bytes());c=json.loads((D/'CertifiedRest.json').read_bytes());n=0;out={}
 for f in (1,16,22):
  q=Q[f];d,t=child_domain([(7,34),(T,f)],(19,),q);s=set(map(int,d));packs=[set(known[f]),set(map(int,a[str(f)])),set(map(int,b[str(f)])),set(c[str(f)])]+([{1,4,8}] if f==22 else []);used=set()
  for rows in packs:assert rows<=s and not used&rows;used|=rows
  out[f]=sorted(s-used);n+=len(out[f]);print(f,q,out[f],flush=True)
 print('Remaining',n,'exact secondary rows from original 321, not N or shards.',flush=True);return out
if __name__=='__main__':assert __debug__;replay()
