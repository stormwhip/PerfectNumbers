"""Ablate then greedily restore terminal-round edges starting at the round-12 prefix."""
from pathlib import Path
import sys,json
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from Scout import *
if not __debug__:raise SystemExit('requires assertions')
new=json.loads((H/'Seventh.json').read_bytes());pr=new['proof'];old=pr['owners'][:313];pool=pr['owners'][313:];rows=ROWS;st=C.State(rows);roots=pr['roots'];ck=V.Verify(new['pocklington'],new['ecpp']);
def floor(ed):return len(str(C.Forest(st,roots,ed,48).lower()[0]))-1
print('frozen 313-edge baseline',floor(old));print('singleton gains',[(q,z,floor(old+[[q,z]])) for q,z in pool]);
keep=pool.copy()
for edge in reversed(pool):
 trial=[x for x in keep if x!=edge];c=C.Forest(st,roots,old+trial,48).lower()[0]
 if c>V.B:keep=trial
cert=dict(pr,owners=old+keep,floor=floor(old+keep));print('subset minimal in this removal order',keep,'cold',ck.verify(rows,(),(),cert),flush=True)
