"""f=4 after prior pure and support-axis claims: choose actual R for each live Q index."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).parent));from Reroot import *
if __name__=='__main__':
 assert __debug__;configure();q=A.Q[4];r=A.Q[24];op,tail=A.child_domain([(7,34),(A.T,4)],(19,),q)
 for h in map(int,sys.argv[1:]):
  parent=op[str(h)];w=A.calc(4,h,parent);print('WHOLE',h,w,flush=True)
  if w is not None:continue
  rows,t=A.child_domain(parent,(19,),r);print('PART',h,len(rows),list(rows),t,flush=True)
  for k in sorted(map(int,rows),reverse=True):print('CELL',h,k,A.calc(4,k,rows[str(k)]),flush=True)
