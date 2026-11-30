"""ECM-assisted second forest. All arithmetic/replay offline and independent of discovery, intersect with earlier forest only."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));import Forest as F
from Forest import *
def extra():
 ps=set()
 for name in ['More.json','Branch.json']:
  b=json.loads((H/name).read_bytes());ck=A.Recheck(b['ecpp'],{});assert all(ck.prime(p) for p in b['primes']);ps.update(b['primes'])
 return ps
def go():
 F.P=sorted(set(P)|extra());a=load();rows=json.loads((H/'ForestRows.json').read_bytes());rec={};base=json.loads((H/'Rows.json').read_bytes());
 for tag,row in rows.items():
  rec[tag]=a[tag]
  for j in row['remain']:rec[tag+','+str(j)]=a[tag+','+str(j)]
 d=Donor(rec,head=64);out={}
 for tag,row in rows.items():
  survive=[];whole=d.lower(tag)>B or d.split(tag)
  if not whole:
   for j in row['remain']:
    key=tag+','+str(j)
    if d.lower(key)<=B and not d.split(key):survive.append(j)
  out[tag]={'whole_direct':whole,'remain':survive};print(tag,len(row['remain']),survive,flush=True)
 if '--save' in sys.argv:(H/'BoostRows.json').write_text(json.dumps(out,indent=1)+'\n')
 else:assert out==json.loads((H/'BoostRows.json').read_bytes())
if __name__=='__main__':assert __debug__;go()
