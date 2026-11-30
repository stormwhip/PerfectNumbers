"""The f=24 Q=1 branch fixes the Euler row itself. Optional exact prime exponent split, direct second proofs."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));from Reroot import *
if __name__=='__main__':
 assert __debug__;configure();q=A.Q[4];r=A.Q[24];head=A.child_domain([(7,34),(A.T,24)],(19,),q)[0]['1'];o,tail=A.child_domain(head,(19,),r);print('PREFIX',len(o),tail,flush=True)
 for k in map(int,sys.argv[1:]):
  w=run(1,k);print('RESULT',k,'direct',w,flush=True)
  if w is None:print('RESULT',k,'support',run(1,k,True),flush=True)
