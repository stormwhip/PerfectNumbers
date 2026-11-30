"""Discovery for the stubborn external cell; discharge true supports by conditional absence/presence and propagate forced statuses."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from Branch4 import *

def go():
 G=json.loads((HERE/'Outer4.json').read_bytes());P=[47];F=[53,71];n=0;J=[0,24,33,37,40,46,50,51,52,53,54,55,56,57,58,59]
 for cycle in range(4):
  for p in AUX:
   if p in P+F:continue
   for state in [0,1]:
    c=Model(4,8000,'bank',200,require=P+([p] if state else []),extra=F+([] if state else [p]));lb=min(c.solve(scope=G[j])[0] for j in J);Model.nodeopts.cache_clear()
    if lb>2400:
     print('force',1-state,p,lb,flush=True);(F if state else P).append(p);break
  c=Model(4,8000,'bank',200,require=P,extra=F);lb=min(c.solve(scope=G[j])[0] for j in J);print('joint',cycle,P,F,lb,flush=True)
  if lb>2400:return
if __name__=='__main__':go()
