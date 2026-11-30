"""Split remaining (6,16) subrow on forced 405179025475635209, retaining all tails."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));from Probe import *
Z=405179025475635209
if __name__=='__main__':
 assert __debug__ and prime(Z)
 for k in list(map(int,sys.argv[1:])) or [16]:
  P3=child_domain([(7,34),(T,6)],(19,),Q[6])[0][str(k)];s=C.State(P3);assert s.D%Z==0
  opts,tail=child_domain(P3,s.bad,Z);print('PART',k,list(opts),tail,flush=True);un=[]
  for h,rows in opts.items():
   if not run(6,[k,int(h)],rows):un.append(int(h))
  print('REMAINDER',k,un,flush=True)
