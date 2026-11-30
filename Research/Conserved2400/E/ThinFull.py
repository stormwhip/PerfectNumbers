"""Short from-scratch arithmetic verification of 7:34/v_T=24: no old grid receipt or intermediate .txt is a proof input. Freshly recalculate all Q/R children. No internet, factoring or local tools."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent));from Reroot import *
if __name__=='__main__':
 assert __debug__;configure();q=A.Q[4];r=A.Q[24];P=[(7,34),(A.T,24)];assert all(A.check(z) for z in (7,A.T,q,r));assert A.sig(7,34)%A.T==A.sig(7,34)%r==A.sig(A.T,24)%q==0;oo,t=A.child_domain(P,(19,),q);assert len(oo)==20 and t==63
 for h,pk in oo.items():
  w=A.calc(24,int(h),pk);print('Q',h,w,flush=True)
  if w is not None:continue
  vv,t=A.child_domain(pk,(19,),r)
  for j,parts in vv.items():
   a=A.calc(24,int(j),parts)
   if a is None:assert S.run(24,int(j),(3,5,11,13),rows=parts)
   print('R',h,j,a or 'support',flush=True)
 print('PASS all Q occurrences, all R children on weak Q rows, all Euler choices',flush=True)
