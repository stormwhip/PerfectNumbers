"""Complete one original 7:34 first fiber v_T=24; archived 19-cell scope is a prerequisite, not a new key. Two equivalent validations ('--all' replays the 385 grid)."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).parent));import Union as U
from Reroot import A,M,S,configure,run,H

def verify(cold=False):
 assert __debug__;pre=U.scope(cold);assert not set(k for k,v in pre.items() if v)-{1,4,6};ps=configure();p=A.Q[4];r=A.Q[24];assert A.prime(p) and A.prime(r);parent=[(7,34),(A.T,24)];rows,tail=A.child_domain(parent,(19,),p);assert len(rows)==20 and tail==63
 for h in (4,6):
  w=A.calc(24,h,rows[str(h)]);assert w is not None;print('WHOLE',h,w,flush=True)
 for k in pre[1]:
  w=run(1,k)
  if w is None:assert run(1,k,True)
  print('CELL',1,k,w or 'support',flush=True)
 print('PASS whole v_T=24, initial 20 Q rows and last 19 grid cells all covered',flush=True)
if __name__=='__main__':verify('--all' in sys.argv)
