from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *
@cache
def ecgraph(extended=False):
 if extended:
  from Public import public
  vs,es,old=public()
 else:vs,es,old=inputs('plus')
 ec=json.loads((HERE/'EC.json').read_bytes());db=json.loads((HERE/'PublicHints.json').read_bytes());names=set(vs);new=set()
 @cache
 def ck(n):
  if str(n) in ec:
   z=n
   for row in ec[str(n)]:assert row[0]==z;z=C.pc.level(*row)
   assert C.pc.prime64(z);return True
  return old(n)
 for k,v in db.items():
  z,d=map(int,k.split(':'));block=dict(blocks(z,d-1))[d];assert prod(a**h for a,h in v['factors'])==block
  for a,h in v['factors']:
   if a in names or a in (p,t,s,19):continue
   if (a<2**64 and C.pc.prime64(a)) or str(a) in ec:
    assert ck(a);new.add(a)
 return sorted(names|new),es,ck
