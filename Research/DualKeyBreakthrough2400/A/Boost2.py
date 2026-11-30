"""Layer 3: same validated forest kernel, named true factors for remaining third-axis emissions, four valuation-capacity masks."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));from Local import *

def primefile(name):
 pack=json.loads((H/name).read_bytes());ck=A.Recheck(pack['ecpp'],{});assert all(ck.prime(p) for p in pack['primes']);return set(pack['primes'])

def batch(certs):
 ps=set(P)|extra()
 for name in certs:ps|=primefile(name)
 F.P=sorted(ps);rec={tag+','+str(j):prefix(tag+','+str(j)) for tag,r in old.items() for j in r['remain']};d=Donor(rec,head=72);win=[]
 for key in rec:
  if d.lower(key)>B or d.split(key):win.append(key)
 return win
if __name__=='__main__':
 assert __debug__;index=json.loads((H/'Boost2.json').read_bytes());b=index['batch'];got=batch(b['certs']);print('batch',len(got),flush=True)
 if '--save' in sys.argv:b['excluded']=sorted(got);(H/'Boost2.json').write_text(json.dumps(index,indent=1)+'\n')
 else:assert sorted(got)==b['excluded']
