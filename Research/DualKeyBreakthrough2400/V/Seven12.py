"""Reuse independent dual-state forest for the named 7:12 packets. Does not import the frozen price of 7:34."""
from pathlib import Path
import json,sys
from multiprocessing import Pool
v=Path(__file__).resolve().parent;sys.path.insert(0,str(v));from Grafts import Cross
h=v.parent/'A/Next712';sys.path.insert(0,str(h));import Check as C

def task(z):
 C.A.C.Forest=Cross
 if z[0].startswith('Transfer'):
  import TailReplay;TailReplay.verify_fiber(*z)
 elif len(z)==3:
  import Fiber;Fiber.runfiber(*z)
 elif z[0].startswith('Donors'):
  import TailReplay;TailReplay.checktail(*z)
 else:C.run(*z)
 return 1
if __name__=='__main__':
 packs=[n for n in sys.argv[1:] if n.endswith('.json')];jobs=[];seen=set()
 for p in packs:
  rows=json.loads((h/p).read_bytes())['rows'];assert not seen&set(rows) and set(rows)<=set(C.states());seen.update(rows)
  for k,o in rows.items():
   if 'closed' in o:
    assert set(map(int,o['closed']))<=set(o['direct']);jobs.extend((p,k,j) for j in o['closed'])
   else:jobs.append((p,k))
 with Pool(7) as p:res=list(p.imap_unordered(task,jobs))
 print('7:12 authenticated full per support proof trees',sum(res),'starting',len(C.states()))
