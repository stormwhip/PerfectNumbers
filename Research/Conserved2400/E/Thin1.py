"""Direct complete Q=1's 48 R cells afresh; the final accepted f24 proof need not rely on historical secondary-grid receipts."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent));from Reroot import *
if __name__=='__main__':
 assert __debug__;configure();q=A.Q[4];r=A.Q[24];o=A.child_domain([(7,34),(A.T,24)],(19,),q)[0]['1'];rs,t=A.child_domain(o,(19,),r);assert len(rs)==48 and t==195
 for k,pk in rs.items():
  w=A.calc(24,int(k),pk);print('R',k,w,flush=True)
  if w is None:assert S.run(24,int(k),(3,5,11,13),rows=pk)
 print('PASS rederived 48 R children including tail 195',flush=True)
