"""Additional strongest route: 16 independent true supports, exact unreserved emission fully paid in all masks, one optimized named dual column. Separately optional splitting on that support's forced large root."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *

def testmask(n,mask,rnd,ws):
 pres=[z for j,z in enumerate(SM) if mask>>j&1];absent=[z for z in SM if z not in pres];return supported(n,pres,absent,mode='loop'+str(rnd),refine=True,plain=True,weights=ws)

def one(n,rnd):
 r={}
 for a in range(16):
  best=None
  for ww in [(),(3,),(13,31),(3,13,31)]:
   cell=testmask(n,a,rnd,ww);score=cell[1] if cell[1] is not None else 2400
   if best is None or score>best[1] or cell[0]!='open':best=[cell[0],score,cell[2],ww]
   if cell[0]!='open':break
  r[str(a)]=best
 return r
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);rnd=int(sys.argv[1]);ns=sys.argv[2:] or [n for n,row in json.loads((HERE/f'LoopGrid{rnd}.json').read_bytes()).items() if row[0]=='open'];out={};dest=HERE/f'Ray{rnd}.json'
 for n in ns:
  r=one(n,rnd);out[n]=r;dest.write_text(json.dumps(out));print(n,'left',[a for a,x in r.items() if x[0]=='open'],flush=True)
